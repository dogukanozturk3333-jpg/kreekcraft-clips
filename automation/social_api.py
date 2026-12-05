import base64
import os
import time
from urllib.parse import quote

import requests


class ApiError(Exception):
    def __init__(self, status, reason="api_error", uncertain=False):
        self.status = status
        self.reason = reason
        self.uncertain = uncertain
        super().__init__(f"{status} {reason}")

    @property
    def stop(self):
        return self.status in (403, 429) or self.reason in (
            "uploadLimitExceeded", "quotaExceeded", "rateLimitExceeded", "dailyLimitExceeded"
        )


def request(method, url, *, token=None, timeout=30, mutate=False, **kwargs):
    headers = kwargs.pop("headers", {})
    if token:
        headers["Authorization"] = "Bearer " + token
    try:
        response = requests.request(method, url, headers=headers, timeout=timeout, **kwargs)
    except requests.RequestException:
        raise ApiError(0, "transport", uncertain=mutate) from None
    if not response.ok:
        reason = "api_error"
        try:
            error = response.json().get("error", {})
            reason = error.get("errors", [{}])[0].get("reason", reason)
            if "exceeded the number of videos" in error.get("message", "").lower():
                reason = "uploadLimitExceeded"
        except (ValueError, TypeError, AttributeError, IndexError):
            pass
        allowed = {"api_error", "uploadLimitExceeded", "quotaExceeded", "rateLimitExceeded",
                   "dailyLimitExceeded", "forbidden"}
        raise ApiError(response.status_code, reason if reason in allowed else "api_error",
                       uncertain=mutate and (response.status_code >= 500 or response.status_code in (408, 409)))
    return response


def json_result(response, mutate=False):
    try:
        return response.json()
    except ValueError:
        raise ApiError(0, "invalid_response", uncertain=mutate) from None


def required(name):
    value = os.getenv(name)
    if not value:
        raise ApiError(0, f"missing_{name}")
    return value


def result_id(response):
    value = json_result(response, mutate=True).get("id")
    if not value:
        raise ApiError(0, "missing_remote_id", uncertain=True)
    return value


class YouTube:
    base = "https://www.googleapis.com/youtube/v3"

    def __init__(self, settings):
        response = request("POST", "https://oauth2.googleapis.com/token", data={
            "client_id": required("YT_CLIENT_ID"),
            "client_secret": required("YT_CLIENT_SECRET"),
            "refresh_token": required("YT_REFRESH_TOKEN"),
            "grant_type": "refresh_token",
        })
        self.token = json_result(response)["access_token"]
        channels = self.get("channels", part="id,contentDetails", mine="true").get("items", [])
        if len(channels) != 1 or channels[0]["id"] != settings["channel_id"]:
            raise ApiError(0, "youtube_identity_mismatch")
        self.playlist = channels[0]["contentDetails"]["relatedPlaylists"]["uploads"]

    def get(self, route, **params):
        return json_result(request("GET", f"{self.base}/{route}", token=self.token, params=params))

    def videos(self, pages=None):
        page = ""
        count = 0
        while pages is None or count < pages:
            data = self.get("playlistItems", part="contentDetails", playlistId=self.playlist,
                            maxResults=50, pageToken=page)
            ids = [row["contentDetails"]["videoId"] for row in data.get("items", [])]
            if ids:
                yield from self.get("videos", part="snippet,statistics,status",
                                    id=",".join(ids)).get("items", [])
            count += 1
            page = data.get("nextPageToken")
            if not page:
                break

    def lookup(self, marker, metadata=None):
        for item in self.videos(pages=4):
            snippet = item["snippet"]
            if marker in snippet.get("tags", []):
                return item["id"]
            if metadata and (metadata["title"], metadata["description"]) == (
                snippet["title"], snippet["description"]
            ):
                return item["id"]
        return None

    def upload(self, path, metadata, marker, mode, publish_at):
        status = {"privacyStatus": "public" if mode == "public" else "private",
                  "selfDeclaredMadeForKids": False}
        if mode == "scheduled":
            status["publishAt"] = publish_at.isoformat()
        tags = list(metadata["tags"])
        while tags and sum(len(tag) + 3 for tag in [*tags, marker]) > 490:
            tags.pop()
        size = path.stat().st_size
        session = request(
            "POST", "https://www.googleapis.com/upload/youtube/v3/videos", token=self.token,
            params={"uploadType": "resumable", "part": "snippet,status"}, mutate=True,
            headers={"X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
            json={"snippet": {"title": metadata["title"], "description": metadata["description"],
                              "tags": [*tags, marker], "categoryId": "24"}, "status": status},
        ).headers.get("Location")
        if not session or not session.startswith("https://www.googleapis.com/"):
            raise ApiError(0, "invalid_upload_session", uncertain=True)
        with path.open("rb") as video:
            response = request("PUT", session, token=self.token, timeout=(15, 180), mutate=True,
                               data=video, headers={"Content-Type": "video/mp4",
                                                    "Content-Length": str(size)})
        return result_id(response)


class Instagram:
    def __init__(self, settings, api_version, token=None):
        self.login = settings["login"]
        host = "graph.facebook.com" if self.login == "facebook" else "graph.instagram.com"
        self.base = f"https://{host}/{api_version}"
        self.token = token or required("IG_TOKEN")
        self.user_id = required("IG_USER_ID")
        if not self.user_id.isdecimal():
            raise ApiError(0, "invalid_instagram_id")
        user = self.get(self.user_id, fields="id,username")
        if str(user.get("id")) != self.user_id or user.get("username", "").lower() != settings["username"].lower():
            raise ApiError(0, "instagram_identity_mismatch")

    def get(self, route, **params):
        return json_result(request("GET", f"{self.base}/{route}", token=self.token, params=params))

    def lookup(self, marker, metadata=None):
        after = None
        for _ in range(4):
            params = {"fields": "id,caption,media_type,media_product_type", "limit": 50}
            if after:
                params["after"] = after
            page = self.get(f"{self.user_id}/media", **params)
            for item in page.get("data", []):
                caption = item.get("caption") or ""
                if marker in caption.split() or (
                    metadata and item.get("media_product_type") == "REELS" and metadata["caption"] == caption
                ):
                    return item["id"]
            if not page.get("paging", {}).get("next"):
                break
            after = page["paging"]["cursors"]["after"]
        return None

    def upload(self, url, metadata, marker, persist_container):
        container = result_id(request(
            "POST", f"{self.base}/{self.user_id}/media", token=self.token, mutate=True,
            data={"media_type": "REELS", "video_url": url,
                  "caption": f"{metadata['caption'][:2150]}\n\n{marker}", "share_to_feed": "true"},
        ))
        persist_container(container)
        for _ in range(24):
            status = self.get(container, fields="status_code").get("status_code")
            if status == "FINISHED":
                break
            if status in ("ERROR", "EXPIRED"):
                raise ApiError(0, "container_processing_failed")
            time.sleep(10)
        else:
            # Publishing has never been called for this container.
            raise ApiError(0, "container_processing_timeout")
        return result_id(request(
            "POST", f"{self.base}/{self.user_id}/media_publish", token=self.token,
            mutate=True, data={"creation_id": container},
        ))

    def refresh(self):
        if self.login == "facebook":
            # A derived long-lived Page access token has no scheduled refresh endpoint.
            # The constructor has already verified access to the intended IG account.
            print("Facebook Page token verified.")
            return
        response = request("GET", "https://graph.instagram.com/refresh_access_token",
                           params={"grant_type": "ig_refresh_token", "access_token": self.token})
        return json_result(response)["access_token"]


def github_app_installation_token():
    import time
    import jwt

    app_id = required("GITHUB_APP_ID")
    installation_id = required("GITHUB_APP_INSTALLATION_ID")
    private_key = required("GITHUB_APP_PRIVATE_KEY").replace("\\n", "\n")
    now = int(time.time())
    assertion = jwt.encode({"iat": now - 30, "exp": now + 540, "iss": app_id},
                           private_key, algorithm="RS256")
    response = request(
        "POST", f"https://api.github.com/app/installations/{installation_id}/access_tokens",
        token=assertion, headers={"Accept": "application/vnd.github+json",
                                  "X-GitHub-Api-Version": "2022-11-28"},
    )
    return json_result(response)["token"]


def replace_repository_secret(name, value):
    from nacl.public import PublicKey, SealedBox

    repo = os.environ["GITHUB_REPOSITORY"]
    url = f"https://api.github.com/repos/{repo}/actions/secrets"
    token = os.getenv("IG_SECRETS_WRITER") or github_app_installation_token()
    public_key = json_result(request("GET", f"{url}/public-key", token=token))
    box = SealedBox(PublicKey(base64.b64decode(public_key["key"])))
    ciphertext = base64.b64encode(box.encrypt(value.encode())).decode()
    request("PUT", f"{url}/{quote(name, safe='')}", token=token,
            json={"encrypted_value": ciphertext, "key_id": public_key["key_id"]})
