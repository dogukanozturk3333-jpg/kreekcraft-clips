"""Run from the repository root. External mutations require a durable Git reservation."""
import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
from itertools import chain
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile
from urllib.parse import quote, unquote, urlsplit
from zoneinfo import ZoneInfo

import requests
import yaml

from social_api import ApiError, Instagram, YouTube, json_result, replace_repository_secret, request

CONFIG = Path("channels.yml")
LEDGER = Path("state/posted.json")
REPORT_STATE = Path("state/weekly-views.json")
REPORT = Path("docs/weekly-report.md")
RAW_HOST = "raw.githubusercontent.com"
SECRET_FIELDS = {
    "yt_id": ("youtube", "client_id_secret"),
    "yt_client": ("youtube", "client_secret_secret"),
    "yt_refresh": ("youtube", "refresh_token_secret"),
    "ig_token": ("instagram", "token_secret"),
    "ig_user": ("instagram", "user_id_secret"),
    "ig_writer": ("instagram", "rotation_secret"),
}
SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}")
SAFE_SECRET = re.compile(r"[A-Z][A-Z0-9_]+")
render_initialized = False
PT = ZoneInfo("America/Los_Angeles")


def now():
    return datetime.now(timezone.utc)


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def commit(message, *paths):
    branch = os.environ["PUBLISH_BRANCH"]
    git("add", "--sparse", "--", *(str(path) for path in paths))
    if subprocess.run(["git", "diff", "--cached", "--quiet"], check=False).returncode == 0:
        return git("rev-parse", "HEAD")
    git("-c", "user.name=github-actions[bot]",
        "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
        "commit", "-m", message)
    git("push", "origin", f"HEAD:refs/heads/{branch}")
    return git("rev-parse", "HEAD")


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def settings():
    config = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    users = {"youtube": set(), "instagram": set()}
    refresh_names = set()
    zone = ZoneInfo(config["timezone"])
    for key, channel in config["channels"].items():
        if not SAFE_ID.fullmatch(key):
            raise ValueError("Invalid channel key")
        yt, ig = channel["youtube"], channel["instagram"]
        if not 1 <= yt.get("max_daily_uploads", 3) <= 6:
            raise ValueError(f"{key}: max_daily_uploads must be 1–6")
        if yt.get("mode", "public") not in ("private", "public", "scheduled"):
            raise ValueError(f"{key}: invalid YouTube mode")
        if ig.get("enabled") and ig.get("login") not in ("facebook", "instagram"):
            raise ValueError(f"{key}: invalid Instagram login mode")
        if yt.get("mode") == "scheduled" and not 1 <= yt.get("lead_minutes", 90) <= 1440:
            raise ValueError(f"{key}: lead_minutes must be 1–1440")
        for value in channel.get("times", []):
            if not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", value):
                raise ValueError(f"{key}: invalid slot")
        for platform, identity in ((yt, yt.get("channel_id")), (ig, ig.get("username", "").lower())):
            name = "youtube" if platform is yt else "instagram"
            if (channel["enabled"] and platform["enabled"] and not identity) or (identity and identity in users[name]):
                raise ValueError(f"{key}: missing or duplicate {name} identity")
            if identity:
                users[name].add(identity)
        for platform, field in SECRET_FIELDS.values():
            name = channel[platform].get(field)
            if name and not SAFE_SECRET.fullmatch(name):
                raise ValueError(f"{key}: invalid secret name")
            if name and field in ("refresh_token_secret", "token_secret"):
                if name in refresh_names:
                    raise ValueError(f"{key}: token secret reused")
                refresh_names.add(name)
    return config, zone


def plan(config, action, selected, test_source):
    result = []
    for key, channel in config["channels"].items():
        if selected and key != selected:
            continue
        yt, ig = channel["youtube"], channel["instagram"]
        if action == "test":
            eligible = bool(selected and yt.get("channel_id"))
        elif action == "publish":
            eligible = channel["enabled"] and (yt["enabled"] or ig["enabled"])
        else:
            eligible = channel["enabled"] and ig["enabled"]
        if not eligible:
            continue
        row = {"channel": key, "render": action in ("publish", "test") and
               bool(channel.get("generator")) and (action != "test" or test_source == "generator")}
        for column, (platform, field) in SECRET_FIELDS.items():
            use_yt = platform == "youtube" and (action == "test" or action == "publish" and yt["enabled"])
            use_ig = platform == "instagram" and action in ("publish", "rotate") and ig["enabled"]
            if column == "ig_writer":
                use_ig = action == "rotate" and ig["enabled"] and ig.get("login") == "instagram"
            row[column] = channel[platform].get(field, "") if use_yt or use_ig else ""
        result.append(row)
    if action == "test" and len(result) != 1:
        raise SystemExit("Özel test için YouTube ID'si tanımlı tek kanal seçin.")
    return result


class State:
    def __init__(self):
        self.data = json.loads(LEDGER.read_text(encoding="utf-8"))
        if self.data["version"] != 1:
            raise ValueError("Unsupported ledger version")
        self.entries = self.data["entries"]

    def save(self):
        write_json(LEDGER, self.data)
        commit("Update social publishing ledger", LEDGER)

    def hold(self, key, date, error):
        self.data["holds"].append({"channel": key, "day": date, "reason": str(error)})
        self.save()

    def matches(self, channel, platform, key=None, digest=None):
        return [entry for entry in self.entries
                if entry["channel"] == channel and entry["platform"] == platform
                and (key is None or entry["key"] == key or (digest and entry.get("sha256") == digest))]


def valid_media_path(path, channel):
    parts = PurePosixPath(path).parts
    if not parts or path.startswith(("/", "-")) or ".." in parts or "\\" in path:
        raise ValueError("Unsafe media path")
    if not path.startswith(channel["media_prefix"]) or not path.endswith(".mp4"):
        raise ValueError("Media outside channel directory")
    return path


def raw_url(repo, sha, path):
    return f"https://{RAW_HOST}/{repo}/{sha}/{quote(path, safe='/')}"


def download_media(url, output):
    response = request("GET", url, stream=True, timeout=(15, 90), allow_redirects=False)
    if response.status_code != 200:
        raise ApiError(response.status_code, "media_download")
    size = 0
    try:
        with response, output.open("wb") as file:
            for chunk in response.iter_content(1024 * 1024):
                size += len(chunk)
                if size > 95_000_000:
                    raise ValueError("Media exceeds 95 MB")
                file.write(chunk)
    except requests.RequestException:
        raise ApiError(0, "media_download") from None


def render_environment():
    excluded = {"GH_TOKEN", "YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN",
                "IG_TOKEN", "IG_USER_ID", "IG_SECRETS_WRITER", "GITHUB_APP_ID",
                "GITHUB_APP_INSTALLATION_ID", "GITHUB_APP_PRIVATE_KEY"}
    return {key: value for key, value in os.environ.items() if key not in excluded}


def materialize(item, channel, output):
    if "command" in item:
        global render_initialized
        if not render_initialized and os.getenv("GITHUB_ACTIONS") == "true":
            subprocess.run(["bash", "automation/setup_render.sh"], check=True, timeout=600,
                           env=render_environment())
            render_initialized = True
        command = [arg.format(seed=item["seed"], output=output) for arg in item["command"]]
        subprocess.run(command, check=True, timeout=1200, env=render_environment())
        return None
    value = item["video"]
    repo = os.environ["GITHUB_REPOSITORY"]
    if value.startswith("https://"):
        parsed = urlsplit(value)
        prefix = f"/{repo}/"
        if parsed.netloc != RAW_HOST or not parsed.path.startswith(prefix) or parsed.query or parsed.fragment:
            raise ValueError("Unsupported queue video URL")
        ref, path = parsed.path[len(prefix):].split("/", 1)
        if not re.fullmatch(r"[0-9a-fA-F]{7,40}", ref):
            raise ValueError("Queue videos require a Git commit SHA")
        path = valid_media_path(unquote(path), channel)
        if len(ref) < 40:
            ref = json_result(request("GET", f"https://api.github.com/repos/{repo}/commits/{ref}",
                                      token=os.getenv("GH_TOKEN")))["sha"]
    else:
        path = valid_media_path(value, channel)
        ref = git("rev-parse", "HEAD")
    url = raw_url(repo, ref, path)
    download_media(url, output)
    return url


def candidates(channel, test_source=None, platform="youtube"):
    seen_keys = set()
    legacy_paths = set()
    legacy_log = Path("tools/uploaded.tsv")
    if legacy_log.exists():
        legacy_paths.update(line.split("\t", 1)[0] for line in
                            legacy_log.read_text(encoding="utf-8").splitlines() if not line.startswith("#"))
    queues = []
    for path in channel.get("queues", []):
        queues.extend(json.loads(Path(path).read_text(encoding="utf-8"))["items"])
    for item in queues:
        video = item.get("video") or item.get("video_path") or ""
        if item.get("status") != "todo" or item.get("youtube_id") or item.get("vidiq_postId") or item.get("instagram_id"):
            seen_keys.add(item["key"])
            if video:
                legacy_paths.add(unquote(urlsplit(video).path))
    for item in queues:
        if platform == "instagram" and (item.get("ig_done") or item.get("ig_id")):
            seen_keys.add(item["key"])
    if test_source != "generator":
        yielded = set()
        for item in queues:
            key = item["key"]
            video = item.get("video") or item.get("video_path")
            if not SAFE_ID.fullmatch(key) or key in seen_keys or key in yielded or not video:
                continue
            path = unquote(urlsplit(video).path)
            if any(path == prior or path.endswith("/" + prior.lstrip("/")) or
                   prior.endswith("/" + path.lstrip("/")) for prior in legacy_paths):
                continue
            yielded.add(key)
            yield {**item, "video": video}
    generator = channel.get("generator")
    if generator and test_source != "queue":
        command_id = hashlib.sha256(json.dumps(generator["command"]).encode()).hexdigest()[:10]
        start, end = generator["seed_range"]
        if not any("{seed}" in argument for argument in generator["command"]):
            end = start
        for seed in range(start, end + 1):
            yield {**generator, "key": f"gen-{command_id}-{seed}", "seed": seed,
                   "title": generator["title"].format(seed=seed),
                   "description": generator["description"].format(seed=seed)}


def metadata_for(item, channel):
    templates = channel.get("templates", {})
    values = {"title": item.get("title") or item["key"],
              "description": item.get("description") or item.get("text") or "",
              "channel": channel["name"], "key": item["key"], "seed": item.get("seed", "")}
    values["title"] = templates.get("title", "{title}").format_map(values)[:100]
    values["description"] = templates.get("description", "{description}").format_map(values)[:5000]
    tag_templates = templates.get("tags", ["{tags}"])
    tags = []
    for tag in tag_templates:
        tags.extend(item.get("tags") or [] if tag == "{tags}" else [tag.format_map(values)])
    return {"title": values["title"], "description": values["description"],
            "tags": list(dict.fromkeys(tags)),
            "caption": templates.get("caption", "{title}\n\n{description}").format_map(values)}


def due_slots(channel, local, platform, window, test):
    if test:
        return [(f"test/{local.date()}", local)]
    scheduled = platform == "youtube" and channel["youtube"]["mode"] == "scheduled"
    lead = channel["youtube"].get("lead_minutes", 90)
    if scheduled:
        regions = (local, local + timedelta(days=1))
    else:
        regions = (local,)
    dates = []
    for region in regions:
        for time in set(channel["times"]):
            hour, minute = map(int, time.split(":"))
            slot = region.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if scheduled:
                due = timedelta(minutes=5) <= slot - local <= timedelta(minutes=lead)
            else:
                due = timedelta(0) <= local - slot < timedelta(minutes=window)
            if due:
                dates.append((slot.isoformat(timespec="minutes"), slot))
    return sorted(dates, key=lambda item: item[1], reverse=not scheduled)


def reconcile(state, key, platform, api):
    for entry in state.matches(key, platform):
        if entry["status"] != "pending":
            continue
        match = api.lookup(entry["marker"])
        if match:
            entry.update(status="posted", video_id=match, confirmed_at=now().isoformat())
            state.save()
        elif entry.get("container_id") and isinstance(api, Instagram):
            status = api.get(entry["container_id"], fields="status_code").get("status_code")
            if status == "PUBLISHED":
                print(f"{key}/{platform}: container published, waiting for media ID ({entry['key']}).")


def blocked(entries, day):
    return any(entry["status"] in ("posted", "pending", "rejected") or entry["day"] == day
               for entry in entries)


def quota_available(config, state, channel, key, utc, local_day):
    yt = channel["youtube"]
    all_attempts = [e for e in state.entries if e["platform"] == "youtube" and e.get("api_attempt")]
    if sum(e["channel"] == key and e["day"] == local_day for e in all_attempts) >= yt.get("max_daily_uploads", 3):
        return False
    limits = config["youtube_quota"]
    pt_day = str(utc.astimezone(PT).date())
    project_count = sum(e["quota_group"] == yt["quota_group"] and e["quota_day"] == pt_day for e in all_attempts)
    return (project_count < limits["upload_daily_limit"] and
            (project_count + 1) * limits["units_per_insert"] <= limits["daily_units"] - limits["reserved_units"])


def publish(config, zone, key, test_source):
    channel = config["channels"][key]
    test = test_source is not None
    if not test and not channel['enabled']:
        raise SystemExit(f'{key}: automatic publishing is disabled')
    state = State()
    utc = now()
    local = utc.astimezone(zone)
    day = str(local.date())
    if any(hold["channel"] == key and hold["day"] == day for hold in state.data["holds"]):
        print(f"{key}: on hold for {day}")
        if test:
            raise SystemExit(f'{key}: private upload test blocked by channel hold')
        return
    platforms = ["youtube"] if test else [p for p in ("youtube", "instagram") if channel[p]["enabled"]]
    failure = None
    for platform in platforms:
        pending = any(e["status"] == "pending" for e in state.matches(key, platform))
        slots = due_slots(channel, local, platform, config["slot_window_minutes"], test)
        occupied = {e["slot"] for e in state.matches(key, platform)
                    if e["status"] in ("posted", "pending", "failed", "rejected")}
        slot = next((s for s in slots if s[0] not in occupied), None)
        if not pending and slot is None:
            continue
        try:
            api = (YouTube(channel[platform]) if platform == "youtube" else
                   Instagram(channel[platform], config["instagram_api_version"]))
            reconcile(state, key, platform, api)
            if slot is None:
                continue
            if platform == "youtube" and not quota_available(config, state, channel, key, now(), day):
                print(f"{key}: YouTube daily limit reached")
                if test:
                    raise SystemExit(f'{key}: private upload test blocked by quota')
                continue
            run_slot(config, zone, state, key, platform, api, slot, test_source)
        except ApiError as error:
            if error.stop:
                state.hold(key, day, error)
                raise
            failure = error
    if failure:
        raise failure
    if test and not any(e['slot'] == f'test/{day}' and e['status'] == 'posted' and e.get('video_id') and e.get('mode') == 'private' for e in state.matches(key, 'youtube')):
        raise SystemExit(f'{key}: no confirmed private upload recorded for this test')


def run_slot(config, zone, state, key, platform, api, slot, test_source):
    channel = config["channels"][key]
    day = str(now().astimezone(zone).date())
    slot_id, slot_time = slot
    # When both platforms share a slot, use the other platform's item first.
    selected = next((entry["key"] for entry in state.entries if entry["channel"] == key
                     and entry["slot"] == slot_id and entry["status"] in ("posted", "pending")), None)
    items = list(candidates(channel, test_source, platform))
    if selected:
        items = chain((item for item in items if item["key"] == selected),
                      (item for item in items if item["key"] != selected))
    private_tests = {e["key"] for e in state.matches(key, "youtube")
                     if e["slot"].startswith("test/") and e["status"] in ("posted", "pending")}
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "video.mp4"
        for item in items:
            item_key = item["key"]
            if item_key in private_tests or blocked(state.matches(key, platform, item_key), day):
                continue
            entry = {"channel": key, "platform": platform, "key": item_key, "day": day,
                     "slot": slot_id, "time": now().isoformat(), "status": "rejected", "video_id": None}
            try:
                url = materialize(item, channel, path)
                with path.open("rb") as file:
                    digest = hashlib.file_digest(file, "sha256").hexdigest()
                if blocked(state.matches(key, platform, item_key, digest), day):
                    continue
                entry["sha256"] = digest
                kind = item.get("qa_kind", "micro" if (item_key.startswith(("mmath-", "modd-", "xmmath-", "xmodd-"))
                                                       or "--micro" in item.get("command", [])) else "short")
                if kind not in ("short", "micro"):
                    raise ValueError("Invalid Short QA kind")
                subprocess.run(["python", "-I", "tools/qa.py", str(path), "--kind", kind],
                               check=True, timeout=240, env=render_environment())
            except (ApiError, OSError, ValueError, subprocess.SubprocessError) as error:
                entry["status"] = "rejected" if isinstance(error, subprocess.CalledProcessError) and "tools/qa.py" in error.cmd else "failed"
                entry["reason"] = type(error).__name__
                state.entries.append(entry)
                state.save()
                if isinstance(error, ApiError) and error.stop:
                    raise
                # A failed render or download spends this slot. The next slot can use the next item.
                return
            metadata = metadata_for(item, channel)
            marker_id = hashlib.sha256(f"{key}/{platform}/{item_key}/{digest}".encode()).hexdigest()[:16]
            marker = f"studio-upload-{marker_id}" if platform == "youtube" else f"#studiopost{marker_id}"
            match = api.lookup(marker, None if "command" in item else metadata)
            entry["marker"] = marker
            if match:
                entry.update(status="posted", video_id=match, confirmed_at=now().isoformat())
                state.entries.append(entry)
                state.save()
                return
            mode = "private" if test_source else channel["youtube"]["mode"]
            if platform == "youtube":
                if mode == "scheduled" and slot_time <= now().astimezone(zone) + timedelta(minutes=2):
                    print(f"{key}: scheduled slot too close after QA")
                    return
                if not quota_available(config, state, channel, key, now(), day):
                    return
                entry.update(api_attempt=True, quota_day=str(now().astimezone(PT).date()),
                             quota_group=channel["youtube"]["quota_group"], mode=mode)
            elif not url:
                generated = Path(channel["media_prefix"]) / "actions-media" / f"{item_key}-{digest[:12]}.mp4"
                generated.parent.mkdir(parents=True, exist_ok=True)
                generated.write_bytes(path.read_bytes())
                sha = commit("Stage generated Reel for Meta", generated)
                url = raw_url(os.environ["GITHUB_REPOSITORY"], sha, str(generated))
            entry["status"] = "pending"
            state.entries.append(entry)
            state.save()

            def persist_container(container):
                entry["container_id"] = container
                state.save()

            try:
                if platform == "youtube":
                    video_id = api.upload(path, metadata, marker, mode, slot_time)
                else:
                    video_id = api.upload(url, metadata, marker, persist_container)
            except ApiError as error:
                entry.update(status="pending" if error.uncertain else "failed", reason=str(error))
                state.save()
                if error.uncertain:
                    try:
                        reconcile(state, key, platform, api)
                    except ApiError as recovery_error:
                        if recovery_error.stop:
                            raise recovery_error from None
                raise
            entry.update(status="posted", video_id=video_id, confirmed_at=now().isoformat())
            state.save()
            print(f"{key}/{platform}: {video_id}")
            return
    print(f"{key}/{platform}: no eligible video")


def weekly_report(config, zone, key):
    channel = config["channels"][key]
    api = YouTube(channel["youtube"])
    local = now().astimezone(zone)
    monday = str(local.date() - timedelta(days=local.weekday()))
    snapshots = json.loads(REPORT_STATE.read_text()) if REPORT_STATE.exists() else {}
    state = snapshots.setdefault(key, {})
    if state.get("current", {}).get("week") == monday:
        return
    before = state.get("current")
    if before and (datetime.fromisoformat(monday) - datetime.fromisoformat(before["week"])).days != 7:
        before = None
    views = {}
    previous_boundary = (datetime.fromisoformat(before["taken_at"]) if before else
                         local - timedelta(days=7)).astimezone(timezone.utc)
    new = set()
    for item in api.videos():
        if item.get("status", {}).get("privacyStatus") != "public":
            continue
        count = item.get("statistics", {}).get("viewCount")
        if count is not None:
            views[item["id"]] = int(count)
            published = datetime.fromisoformat(item["snippet"]["publishedAt"].replace("Z", "+00:00"))
            if published >= previous_boundary:
                new.add(item["id"])
    current = {"week": monday, "taken_at": local.isoformat(timespec="minutes"), "views": views}
    state["current"] = current
    lines = [f"## {channel['name']}", "", f"Ölçüm — {current['taken_at']}", ""]
    if before:
        old_views = before["views"]
        deltas = {video: count - old_views[video] if video in old_views else count
                  for video, count in views.items() if video in old_views or video in new}
        skipped = len(views.keys() - deltas.keys())
        lines += [f"Önceki ölçüm — {before['taken_at']}", "",
                  f"Ölçülebilen haftalık değişim — **{sum(deltas.values()):,}**",
                  f"Karşılaştırılamayan eski video — {skipped}",
                  f"Artık herkese açık olarak okunamayan video — {len(old_views.keys() - views.keys())}",
                  "", "| Video | Haftalık değişim | Toplam |", "| --- | ---: | ---: |"]
        lines.extend(f"| [{video}](https://youtu.be/{video}) | {delta:,} | {views[video]:,} |"
                     for video, delta in sorted(deltas.items(), key=lambda entry: -entry[1]))
    else:
        lines.append(f"Başlangıç ölçümü alındı. Haftalık fark için iki ardışık ölçüm gerekir ({len(views)} video).")
    state["section"] = "\n".join(lines)
    write_json(REPORT_STATE, snapshots)
    sections = [snapshots[name]["section"] for name in config["channels"] if name in snapshots]
    REPORT.write_text("# Haftalık YouTube izlenmeleri\n\n" + "\n\n".join(sections) + "\n", encoding="utf-8")
    commit("Update weekly YouTube view report", REPORT_STATE, REPORT)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["plan", "publish", "test", "rotate", "report"])
    parser.add_argument("--channel", default="")
    parser.add_argument("--operation", choices=["publish", "test", "rotate", "report"], default="publish")
    parser.add_argument("--test-source", choices=["queue", "generator"], default="generator")
    args = parser.parse_args()
    config, zone = settings()
    if args.action == "plan":
        if args.operation == "report":
            rows = plan(config, "publish", args.channel, args.test_source)
            rows = [{**row, "render": False, "ig_token": "", "ig_user": ""}
                    for row in rows if row["yt_refresh"]]
        else:
            rows = plan(config, args.operation, args.channel, args.test_source)
        if args.operation == "publish":
            local = now().astimezone(zone)
            state = State()
            rows = [row for row in rows
                    if any(entry["channel"] == row["channel"] and entry["status"] == "pending"
                           for entry in state.entries)
                    or any(channel_platform["enabled"] and due_slots(config["channels"][row["channel"]],
                               local, platform, config["slot_window_minutes"], False)
                           for platform, channel_platform in (
                               (p, config["channels"][row["channel"]][p]) for p in ("youtube", "instagram")))]
        with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
            print("matrix=" + json.dumps(rows, separators=(",", ":")), file=output)
            print("has_jobs=" + ("true" if rows else "false"), file=output)
    elif args.action == "report":
        weekly_report(config, zone, args.channel)
    elif args.action == "rotate":
        ig = config["channels"][args.channel]["instagram"]
        api = Instagram(ig, config["instagram_api_version"])
        new_token = api.refresh()
        if new_token:
            Instagram(ig, config["instagram_api_version"], token=new_token)
            replace_repository_secret(ig["token_secret"], new_token)
            print("Instagram token refreshed and verified.")
    else:
        publish(config, zone, args.channel, args.test_source if args.action == "test" else None)


if __name__ == "__main__":
    try:
        main()
    except ApiError as error:
        raise SystemExit(str(error)) from None
    except Exception as error:
        if os.getenv("GITHUB_ACTIONS") != "true":
            raise
        # Requests and OAuth exceptions can include URLs or headers.
        raise SystemExit(f"Publisher error: {type(error).__name__}") from None
