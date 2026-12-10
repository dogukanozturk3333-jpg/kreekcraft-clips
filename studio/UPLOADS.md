# Upload budget and queue (all channels)

Zapier lets the account upload about 5 YouTube videos per rolling 24 hours, shared by every connection.
Each batch starts right after the previous batch's first upload + 24 h; the next batch is scheduled with
send_later at the end of each run. Stop at the first "throttled" answer; what is left moves to the next day.

## Connections
- Zeipan (GTA 6 clips) — 021d0c65-10fe-8b4f-ab96-07df20937cb2 ("YouTube", default)
- Lantern Rain Room (ambience) — 0288fac3-da80-8ed6-8011-d7ad183241cf ("YouTube #3"), category 10
- Brain Warp Lab (puzzles) — 02f2f75f-5c04-8ad7-8a61-84ec8a726a66 ("YouTube #4"), category 24

## Daily mix (5 slots) — Brain Warp Lab is the PRIORITY (user, 2026-11-23); Zeipan paused
1–4. Brain Warp Lab: rotate formats so no two in a row are the same:
     emoji → color → illusion → text → emoji → color → text → …
5. Lantern Rain Room: next long video or Short (one per day)

## Queue (oldest first; take the first unused item per channel)
Lantern Rain Room: ambient/01-cozy-cabin-rain-fireplace-1h.mp4, ambient/03-christmas-fireplace-1h.mkv (Christmas
  season: Christmas videos go first from now on), ambient/shorts/s01-rain-outside-fire-inside.mp4,
  ambient/02-snowy-night-window-45m.mkv, ambient/04-christmas-village-snowfall-1h.mkv (when rendered), ambient/shorts/s02-snowfall.mp4
Brain Warp Lab (uploaded: odd-001, lilac-01, odd-002, spiral-01, odd-003). Next, in this order:
  ZAPIER pool (formats odd / col / txt + illusions): NEW ILLUSIONS FIRST, one a day — checker-01, mib-01,
  cafe-01, ebbinghaus-01 (munker-01 went out via Metricool) (2026-11-24, new watermark, claims verified) — then col-001, afterimage-01, txt-001, odd-004,
  col-002, spiral-02, txt-002, odd-005, col-003, troxler-01, txt-003, odd-006, col-004, afterimage-02,
  txt-004, odd-007, then keep rotating col / txt / odd (lowest number first).
  METRICOOL #2 pool (never via Zapier): emoji math, spot the difference, the new illusions (flag-*,
  hermann-01, lines-01) and the long-form episodes — see the Metricool #2 schedule below.
  Files: channel2/oddone2/odd-NNN.mp4, channel2/text/txt-NNN.mp4, channel2/color/col-NNN.mp4,
  channel2/math/math-NNN.mp4, channel2/spotdiff/diff-NNN.mp4,
  channel2/illusions/*.mp4; titles in channel2/POSTING.md (add #shorts to every title).
Zeipan: NEW CONCEPT APPROVED (user, 2026-11-24): satisfying physics simulations (zeipan/README.md, zeipan/POSTING.md).
  2 Shorts a day from zeipan/shorts/ (lowest number first), spaced ~3 h. Never streamer/game clips again.
Uploaded items are listed in tools/uploaded.tsv; skip anything already there.

## Instagram (@brainwarplab) via Metricool — brand blogId 7879434, timezone Europe/Istanbul
BUDGET: Metricool's free plan publishes at most 20 posts per CALENDAR MONTH (help.metricool.com; counter
resets on the 1st). Count rows in studio/instagram.tsv for the month and never schedule past 20.
November 2026: all 20 used (last ones 11-24 00:15–03:15, US prime time). Next Reels from 2026-12-01.
From December: 20 a month ≈ one Reel a day at 19:30 Istanbul, best formats first (math, color, diff).
If the user connects Instagram in Zapier (Instagram for Business, publish_video), use that for extra Reels.
Raw GitHub URL as media, type REEL, isAiGenerated false; never post a video that is not pushed yet.
Caption: hook line with emojis (the YouTube title idea, no #shorts) / comment prompt / a share or tag prompt
("send this to a friend who…") / "Follow @brainwarplab for a new brain puzzle every day." / 12 hashtags:
format-specific (e.g. #mathpuzzle #emojimath #orderofoperations) + broad (#brainteaser #puzzle #braingames
#iqtest #challenge) + #explore #reels. No invented statistics. Log scheduled Reels in studio/instagram.tsv.
Scheduled so far: odd-001 (2026-11-23 22:00), lilac-01 (11-24 13:00), odd-002 (11-24 19:30),
spiral-01 (11-25 13:00), odd-003 (11-25 19:30).

## Metricool account #2 (YouTube) — brand blogId 8317957, YouTube = Brain Warp Lab (UCBTjlne2r4zjd9zkFuIPQ6g)
Free plan: 20 published posts per calendar month on this account too. Use it for the long-form episodes
(studio/LONGFORM.md) first, then extra Brain Warp Lab Shorts — so Zapier's 5 a day stay for Shorts.
youtubeData: {title, type "short" | "video", privacy public, tags, category ENTERTAINMENT, madeForKids false}.
NOTE (2026-11-23): the Metricool connector here now logs in as account #2, so the Instagram brand 7879434
(account #1) is not visible any more. Its 20 November Reels stay scheduled on Metricool's side. For
December Instagram posting the user shares brand 7879434 with account #2 (or reconnects account #1).
Metricool YouTube log: math-001 published 2026-11-23 22:55 Istanbul as vzQNZnXVZsY (test OK, 1/20 for November).

### Metricool #2 schedule, November 2026 — superseded 11-24 (see below)
math-001 published 11-23 · Ep.1 11-24 20:00 · math-002 11-24 14:00 · diff-001 11-24 23:30 · math-003 11-25 23:30 ·
diff-002 11-26 14:00 · math-004 11-27 14:00 · diff-003 11-28 14:00 · math-005 11-29 14:00 · diff-004 11-30 14:00 ·
Ep.2 11-27 20:00 · Ep.3 11-30 20:00 · illusions (flag-us, hermann-01, lines-01, flag-tr, flag-br, flag-jp, flag-gb,
flag-de) in the free 14:00 / 23:30 slots 11-25 … 11-30 — scheduled once rendered and pushed.

## Selection rule (user, 2026-11-24): fewer, better — "don't break what works"
- Before each daily batch: pull the last 7 days of stats (videos.list statistics for tools/uploaded.tsv IDs:
  views, likes, comments) and rank formats by views per video and comments per 1k views.
- Upload only what passed tools/qa.py AND the visual check, and prefer the formats/variants that are
  winning; mix in at most one new or experimental idea per day, never a near-copy of yesterday's video.
- Don't flood: at most 3 Brain Warp Lab Shorts go public per day, Zapier + Metricool together, spaced 3–4 hours
  apart (day 1: the first two Shorts got ~1000 views each, the burst after them got 0–8; YouTube also refused the
  channel after ~10 uploads in 24 h). Episodes are extra: Tuesday and Friday 20:00 Istanbul.
- Watermark (user, 2026-11-24): no big diagonal handle; only the small faint logo tag at the very bottom.
  Only files committed after 2026-11-24T00:10Z carry it; older renders are re-made before upload.
- Open: thumbnail for math-002 (MfKCdoVFQAo) got 429 on 11-24; retry with studio/thumbs/math-002.jpg.
- Never re-upload or near-duplicate a video; vary flags/scenes/colours/puzzles.

### Metricool #2 schedule (2026-11-24, new watermark; 17:00 and 01:00 Istanbul, Zapier's Short in between ~21:05)
flag-tr 11-24 17:00 · math-003 11-25 01:00 · lines-01 11-25 17:00 · diff-002 11-26 01:00 · flag-br 11-26 17:00 ·
math-004 11-27 01:00 · diff-003 11-27 17:00 · Ep.2 11-27 20:00 (when rendered) · flag-jp 11-28 01:00 ·
math-005 11-28 17:00 · diff-004 11-29 01:00 · diff-001 11-29 17:00. November count: 5 published + 11 + Ep.2 = 17/20.
Ep.2 scheduled 2026-11-27 20:00 Istanbul (Metricool id 439701939, uuid 2246035285246430262, QA PASS, thumb in
channel2/episodes/brainwarplab-ep02.mp4.thumb.jpg). November Metricool count: 5 published + 12 scheduled = 17/20.
Every daily run: for Metricool #2 posts that published since the last run, log them in tools/uploaded.tsv and add
them to their playlist (episodes → PLA0sAqxxCuGA).

## Long-form calendar (one long video per channel per slot; Zapier unless noted)
- Brain Warp Lab episodes: Tue + Fri 20:00 (Metricool #2). Ep.2 Fri 11-27 (scheduled). Ep.3 Tue 12-01: file ready and
  QA PASS (channel2/episodes/brainwarplab-ep03.mp4, audio peak fixed) — schedule on Metricool once December opens.
- Zeipan Color Cup: Saturday 20:00. Ep.1 READY (zeipan/episodes/zeipan-colorcup-ep01.mp4, QA PASS, points verified):
  upload it first in the Saturday 11-28 batch (zeipan/POSTING.md has title/description/tags), thumbnail from
  zeipan/episodes/zeipan-colorcup-ep01.thumb.jpg. Ep.2 is rendered on Thursdays with `zeipan/tournament.py 2 ...`.

munker-01 → Metricool #2, published 2026-11-24 07:12 Istanbul (id 439775736, uuid 2996288497648419354) at the user's
request ("upload what is tested now"). November Metricool count: 18/20. Zapier was still throttled at 04:00 UTC.
So the Zapier illusion order is now: checker-01 (11-24), mib-01, cafe-01, ebbinghaus-01.

## ZAPIER ACCOUNT CHANGE (2026-11-24 04:10 UTC)
The user opened a SECOND Zapier account and connected it here. The Zapier connector in this session now reaches
ONLY the new account: one YouTube connection 02a93cb0-1845-8833-ba71-82e0bac67ed6 = Zeipan (UCyg04V0DLhMYyEoX9TEvqIA).
The old connection ids (Brain Warp Lab 02f2f75f…, Lantern Rain Room 0288fac3…, old Zeipan 021d0c65…) are NOT
reachable any more until the old account is connected again (as its own connector, or by adding those channels to
the new account). Always resolve connections at run time: list_zapier_connections for YouTubeV4CLIAPI, then
find_channel per connection, and match by channel id (Brain Warp Lab UCBTjlne2r4zjd9zkFuIPQ6g, Zeipan
UCyg04V0DLhMYyEoX9TEvqIA, Lantern Rain Room = the remaining one). The new account has its own 5-a-day quota:
used ALL 5 at 04:12–04:14 UTC on 11-24 (zp-004 public, zp-001 07:15Z, zp-003 10:15Z, zp-002 13:15Z, zp-005 16:15Z); free again from 04:15 UTC on 11-25.
Account roles (user, 2026-11-24): NEW Zapier account = Zeipan only (all 5 daily uploads go to Zeipan).
OLD Zapier account = Brain Warp Lab + Lantern Rain Room (the user reconnects it for the evening batches).
Whichever account the Zapier connector currently reaches, upload only to the channels that belong to it.

## 2026-11-24 05:00 UTC decisions (user: "only viral, nothing simple")
- Zeipan pivot to COUNTRY races (data: an Algodoo "100 Countries Marble Race" video has ~11M views; country pride drives
  comments). New Shorts: zeipan/shorts/zp-0NN-country-*.mp4 (sim.py --teams). Upload country ones before colour ones.
- A third Zapier account (also Zeipan) exists: used 2 at 04:45 UTC (zp-020 → 11-25 09:00Z, zp-021 → 11-25 15:00Z).
  Keep Zeipan at ~4-5 public Shorts a day, spaced ≥3 h (YouTube stops a channel at ~10 uploads per 24 h).
- Lantern Rain Room Shorts S01/S02 are on HOLD (plain loops, no hook). Upload only the long videos until better
  Shorts exist (slow camera push-in, Christmas scenes).
- 04:47 UTC: account 3 also reaches Lantern Rain Room (connection 0292b9b8-766d-8b98-9192-b82d140b6c86, channel
  UCXxDecH5F8NWlNe6vd7ENBQ) and Zeipan (02c5920f-65dc-8804-a62c-c5dce286a5ae). Uploaded 03 Christmas Fireplace (public,
  i1c3qCFgjzk) and 04 Christmas Village (fW1OKxDB_nU, publishAt 11-24 22:00Z). A rejected call (default_audio_language
  "zxx" is invalid — leave it out) also counted, so account 3 is throttled until ~04:45 UTC 11-25.
- Lantern Rain Room custom thumbnails are refused: the channel is not phone-verified. Once the user verifies it, set
  studio/thumbs/lrr-03.jpg and lrr-04.jpg on those two videos.
- Zeipan Color Cup Ep.1 upload attempt was throttled; it stays first in the Saturday 11-28 batch.
- 06:10–06:19 UTC: Zeipan Country Cup Ep.1 (zeipan/episodes/zeipan-countrycup-ep01.mp4, QA PASS, Turkey champion 74 pts,
  points recomputed) could NOT be uploaded via account 4: first call rejected (title > 100 characters — keep YouTube
  titles under 100), then 429 Too Many Requests twice and one 60 s timeout (nothing reached the channel; checked with
  search forMine). Zeipan had 7 uploads in the last 24 h, so the channel/app limit is the likely cause. The file was
  sent to the user to upload by hand from the YouTube app; otherwise retry ONCE after 04:15 UTC on 11-25.
- 07:23 UTC: queue run — account 4 answered "throttled without retry" (its failed attempts earlier counted). Nothing
  was created. Next queue runs: 18:00 UTC 11-24 (works if the user has switched the connector to the old account,
  which frees ~17:55 UTC) and 06:20 UTC 11-25 (all accounts free). Queue: studio/upload_queue.json.
## 2026-11-24 15:15 UTC — Lantern Rain Room becomes a QUIZ channel (user decision)
No more ambience uploads there (queue items cancelled). New concept: global geography/trivia quizzes ("Guess the
Flag" Shorts + 8–12 min long quizzes), English, made with quiz/quiz.py. The user renames the channel.

## 2026-11-28 (user: "only Brain Warp Lab + Instagram from now on; upload today if there is quota")
YouTube via Zapier account 1, BWL connection 02f2f75f (5/5 used at 17:10-17:11 UTC, frees ~17:12 UTC 11-29):
munker-01 public now (ZOaGXvI8uMg); checker-01 11-29 10:00Z; math-013 11-29 18:00Z; mib-01 11-30 10:00Z; munker-02 11-30 18:00Z.
Instagram via Metricool brand 8337181 (November 12/20): lilac-01 11-28 22:30, munker-02 11-29 13:00, spiral-01 11-29 23:00,
odd-003 11-30 13:00, math-013 11-30 23:00 (Istanbul), plus the earlier flag-tr 11-29 19:30 and math-003 11-30 19:30.
New stock (QA PASS): odd-016..025, math-013..020, munker-02, Ep.5, Ep.6. Zeipan / Flag Quest: no more work (user).

## 2026-11-28 evening — loop-format plan (user approved: "Onaylıyorum başla")
- 30 loop Shorts rendered (QA PASS, math answers checked): odd-026..035, math-021..030, txt/col-013..016, cafe-02, ebbinghaus-02.
- YouTube: studio/bwl_queue.json, 3 a day at 09:00/14:00/19:00 UTC from Dec 1, uploaded by the daily scheduled task
  trig_01MBhX5uMXKNixYpvcGsps5a (17:25 UTC). Metricool brand 8317957 (old BWL YouTube) is no longer reachable (403).
- Instagram (Metricool 8337181), December so far 6/20: odd-026 12-01 13:00, math-021 12-01 22:00, odd-027 12-02 13:00,
  math-022 12-02 22:00, txt-013 12-03 13:00, odd-028 12-03 22:00 (Istanbul). The other 14 wait for the first loop stats.
- 2026-11-28 22:15 Istanbul: user connected Brain Warp Lab YouTube (UCBTjlne2r4zjd9zkFuIPQ6g) to Metricool brand 8337181
  (replaces Flag Quest). Long episodes go through Metricool: Ep.3 12-01 20:00 (id 445734352), Ep.4 12-04 20:00 (id 445734454).
  Shorts stay on Zapier (studio/bwl_queue.json). December Metricool count: 8/20.
- 2026-11-28 23:00 Istanbul: Christmas pack (channel2/xmas/xodd-001..008, xmath-001..008, QA PASS, answers checked).
  YouTube: interleaved in studio/bwl_queue.json, one Christmas Short a day from Dec 2.
  Instagram: xodd-001 12-04, xmath-001 12-05, xodd-002 12-06, xmath-002 12-07 (13:00 Istanbul). December Metricool: 12/20.

## 2026-11-29 — Metricool brand 6995923 ("baskentup" account, YouTube = Brain Warp Lab, no Instagram)
User connected Brain Warp Lab YouTube to this Metricool account and asked to upload now. Scheduled (Istanbul):
levels-odd-50 long video 16:00 (id 446367200), mmath-001 Short 17:30 (446367288), xodd-001 19:30 (446367367),
odd-026 23:30 (446367435). These are marked done in studio/bwl_queue.json so the Zapier task skips them.
Zapier tonight: levels-xmas-40 (publish 11-30 20:00 Istanbul) at 17:14 UTC + 3 Shorts at 17:25 UTC.
The Metricool connector now points at this account; brand 8337181 (Instagram + Ep.3/Ep.4) keeps its own schedule.
- User: "hakları YouTube'a kullan". Metricool 6995923 → Brain Warp Lab YouTube only: Nov 30 16:00 mmath-002, 18:30 xmath-001,
  23:30 odd-027; Dec 1–17 one Short a day at 15:00 Istanbul (micro + Christmas). December count on 6995923: 17/20.
  Daily mix from Dec 1: Zapier 12:00 / 17:00 / 22:00 + Metricool 15:00 = 4 Shorts a day, plus long videos.
- 2026-11-29 15:52 Istanbul: user connected Instagram @brainwarplab to Metricool 6995923 too. Instagram added (REEL) to 17 of
  the YouTube posts there: mmath-001 (11-29 17:30), mmath-002 (11-30 16:00) and every Dec 1–17 15:00 post except xodd-002 and
  xmath-002 (already on the old brand 8337181's Instagram schedule). Skipped on Instagram on purpose: odd-026, xodd-001,
  odd-027, xmath-001 (also already on the old brand), and the long 16:9 video.
- 2026-11-29: vidIQ connected (Brain Warp Lab YouTube + Instagram). Micro odd-one-out via vidIQ (studio/vidiq_queue.json):
  modd-001 11-30 10:00 (OCXWDzMJRSc), xmodd-001 11-30 19:00 (_mvqfSiduyo), modd-002 12-01 10:00 (xNOh9_L0rDM), each also as
  an Instagram Reel at the same time. 18 more via the daily vidIQ task (3 a day, 08:35 UTC).
