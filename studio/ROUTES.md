# Upload routes for Brain Warp Lab (keep every video on exactly ONE route per platform)
Checked 2026-11-29 15:30 UTC: no video sits on two YouTube routes or two Instagram routes; the channel has 29 uploads,
no duplicate titles.

YouTube
- Zapier (connection 02f2f75f, 5 uploads/24 h): studio/bwl_queue.json 'todo' items, daily task 17:25 UTC,
  slots 12:00 / 17:00 / 22:00 Istanbul. Items marked "scheduled via Metricool" are skipped.
- Metricool brand 6995923 (Brain Warp Lab YouTube + Instagram): Nov 29–30 + Dec 1–17 at 15:00 Istanbul, long 50-level video.
- vidIQ (3 YouTube uploads/day): studio/vidiq_queue.json (micro odd-one-out modd/xmodd only), daily task 08:35 UTC,
  slots 10:00 / 19:00 Istanbul, same post also goes to Instagram.
- Metricool brand 8337181 (YouTube): Ep.3 Dec 1 20:00, Ep.4 Dec 4 20:00.
- Old Metricool #2 brand 8317957: last post was Nov 29 (diff Short, live) — nothing more scheduled there.

Instagram
- Metricool 8337181: odd-026, math-021, odd-027, math-022, txt-013, odd-028 (Dec 1–3), xodd-001, xmath-001, xodd-002, xmath-002 (Dec 4–7).
- Metricool 6995923: the micro math / Christmas posts listed in UPLOADS.md (not the ones above).
- vidIQ: modd/xmodd micro odd-one-out.

Rule: a video key may appear in only one YouTube route and one Instagram route. Before adding a video anywhere, search all
three queue/log files (bwl_queue.json, vidiq_queue.json, UPLOADS.md) for its key.
- 2026-11-29 19:35 Istanbul (user: "bugün biraz fazla yükleyelim"): odd-029 20:45 and mmath-010 22:15 moved from the Zapier
  queue to Metricool 6995923 (YouTube + Instagram). Both checked: on no other route before.
- 2026-11-29 19:36 Istanbul (user: "şimdi at, uzun videoları da yükle"): levels-xmas-40 long video → Metricool 6995923 YouTube
  11-29 20:00 (id 446574831; removed from the Zapier one-off task); xodd-006 → Metricool 6995923 YouTube + Instagram 20:10
  (id 446574896; removed from the Zapier queue). Zapier one-off task at 17:14 UTC now uploads Ep.5 (public 12-08 20:00)
  and Ep.6 (public 12-11 20:00) instead — episode order kept after Ep.3 (12-01) and Ep.4 (12-04).
- 2026-11-29 19:48 Istanbul: levels-odd-50-p2 (new render, QA PASS) → Metricool 6995923 YouTube 11-29 21:30 (id 446585823).

## 2026-11-29 20:25 Istanbul — YouTube channel upload limit hit
YouTube refused uploads with "The user has exceeded the number of videos they may upload": the channel allows only about
8–10 uploads per rolling 24 h across ALL routes. Failed on YouTube: mmath-001 (17:30), xodd-001 (19:30), levels-xmas-40 (20:00).
Fixes: levels-xmas-40 → Metricool 6995923 12-02 20:00; xodd-001 → 12-06 21:30; levels-odd-50-p2 → 12-03 20:00;
odd-026 → 12-05 21:30 (all YouTube only). odd-029 (20:45) and mmath-010 (22:15) kept on Instagram only tonight; their YouTube
part plus mmath-001 went back to the top of the Zapier queue. Ep.5 (on_muncNw6Y, 12-08) and Ep.6 (oFbw3FyMans, 12-11) uploaded
via Zapier; new distinct thumbnails applied.
NEW DAILY BUDGET (max ~6 YouTube uploads/day): Zapier 2 + vidIQ 2 + Metricool 1 (+ a long video on some days).
Every task first counts the channel's uploads in the last 24 h and skips if there are already 7.

## 2026-11-30 Metricool counting
Free plan: 20 publications per calendar month per brand, and a post on YouTube + Instagram counts as 2. Brand 6995923's
December schedule is ~36 publications: only the first ~20 (≈ Dec 1–8) will go out. The connector now points at the Box Pop
account, so it could not be edited. The weekly planner must cover Brain Warp Lab after ~Dec 8 through Zapier/vidIQ.
- 2026-11-30 03:22: extra Brain Warp Lab Instagram-only Reels via vidIQ (IG 29841516242109010): cafe-02 13:00, ebbinghaus-02 16:30,
  odd-030 22:00 (Istanbul). Their YouTube uploads stay in studio/bwl_queue.json (Zapier) — do NOT post them to Instagram again.
  gift-039 12-05 17:00 (448264997), gift-041 12-05 21:00 (448265134). All YT+IG unless IG noted. gift-long-03 rendering → 12-04 20:00 YouTube.
- Brain Warp Lab extra Instagram Reels via vidIQ (21:30 Istanbul): xodd-007 12-01, xmath-005 12-02, col-013 12-03, odd-031 12-04, xodd-008 12-05.
  Their YouTube uploads stay in studio/bwl_queue.json (Zapier) — never post them to Instagram again.
- 2026-12-04 04:05: BWL xmath-005 YouTube public now bDOkxkiz1HQ (Zapier); xmath-006 Instagram via vidIQ 12-04 13:00 (post 78799e79). xmath-006 YouTube still todo.
- 2026-12-04 04:20: NEW BWL FORMAT channel2/brainpower.py ("Your birth month = your 2027 brain power", 12.5 s, @brainwarplab, voice am_michael).
  bp-001 YouTube public now UjQV02sO3Ks (Zapier) + Instagram 04:30 (vidIQ ed45600e); bp-002 Instagram 18:00 (vidIQ 52e580af), YouTube still todo.
  Commit fb2bfae. Make more variants if it performs.
- 2026-12-06 04:30: tasks re-enabled. NEW BWL FORMAT channel2/debate.py ("90% get this wrong" debate math, 8 s, answers channel2/debate/ANSWERS.md).
  db-000 YouTube public r93WOBmo8YM; db-001..005 put at the TOP of studio/bwl_queue.json for the daily Zapier run.
- 2026-12-06 (user): Brain Warp Lab now uploads via vidIQ only (YouTube 3/day + Instagram); Zapier is reserved for Box Pop. The queue studio/bwl_queue.json is consumed by the daily vidIQ task.
- 2026-12-06 05:15: NEW PREMIUM FORMAT channel2/spotdiff_pro.py — AI scene (vidIQ image_generate, gpt_image_2_6; scenes in channel2/scenes/) +
  3 code-made differences (red→green object, mirrored patch, cloned-away patch), 14 s. sdp-001 10:00, sdp-002 14:00, sdp-003 19:00 Istanbul,
  YouTube + Instagram via vidIQ (posts c5a3f1e1, c4434496, a63170ab; YT 67b5P1oz_zc, tVdqYEPMzIA, A0dle1fC4gE verified private+publishAt).
  vidIQ YouTube quota for the day used (3/3). Scene images cost 12 vidIQ credits each. ElevenLabs images can't be downloaded here (host blocked).
- 2026-12-06 05:45: VOICES — ElevenLabs now reachable (host elevenlabsusercontent.com allowed by the user). Lines are made with the ElevenLabs
  connector as ONE take per batch, then cut with tools/el_fetch.py into voices/<name>/<key>.mp3. channel2/bwlkit.el_line() maps
  am_michael -> voices/ethan (Ethan – Energetic YouTube Narrator, uB5dGadiIOtRLnqbQl9M) and am_santa -> voices/santa (Mr. Claus,
  uDsPstFWFBUXjIBimV7s, played at 1.12x). A line that is not cached falls back to Kokoro (log line "[voice] not cached").
  New lines: generate one take (eleven_v4, generations_count 1), poll it, run el_fetch.py with the exact line texts, commit voices/.
  Data 12-06: debate db-000 = 527 views + 11 comments in its first hour (best start ever); odd-one-out 4 s = 2,038 / 1,470.
- 2026-12-06 (user): NEW IMAGES come from ElevenLabs (creative_generate_image, now downloadable), not vidIQ (credits almost gone).
  Only when the stock is running out (fewer than 6 todo items of a format), only now and then, and the cheapest way:
  check estimate_only first, pick the cheapest model that looks good, generations_count 1, reuse every scene/asset for several videos.
  Goal: keep formats fresh (new scenes, new prize sets) rather than making many images.
- 2026-12-06 07:45 UTC BWL stats: debate db-000 953 views/14 comments (6 h), odd-one-out sDR6FUU_ITI 2,585, xmas odd 2,048, brainpower 1,328.

- 2026-12-06: deleted BWL duplicate YrIjkV0AXpY (private, 0 views; original bDOkxkiz1HQ kept) at user request, via Zapier youtube_make_api_mutating_request DELETE.

- BACKLOG (12-06, user: "sonra deneyebiliriz"): BWL long-form test, 8-10 min, 30 debate-style equations, rising difficulty, explained answers; Shorts link to it. Reason: education long-form RPM ~10 USD vs Shorts a fraction. Do not start until the user says go.
- 2026-12-06 08:30 UTC (user: "bir tane denesene... yükleyelim arka arkaya", "daha zor bir şey yap ki tartışsınlar"): NEW BWL LONG-FORM
  channel2/mathtest_long.py → channel2/longmath/mt-001.mp4 (8.8 min, 30 order-of-operations questions Easy→Genius, worked steps)
  and channel2/mathviral_long.py → mv-001.mp4 (6.8 min, 20 "split the internet" A/B problems with trap answers). Voice: ElevenLabs
  Ethan (two takes, 2,266 + 2,089 credits), cut with tools/el_align.py (Whisper word times; long takes came back without words).
  Metadata channel2/longmath/META.json. Upload via vidIQ YouTube only: mt-001 12-06 18:40 UTC (send_later trig_01P2JYwW7ncKH2KGeXCcu45U),
  mv-001 12-07 01:58 UTC (send_later). Today's 08:35 BWL Shorts run skipped (24 h count: 5 + Metricool 15:00 mmath-005 + 21:30 xodd-001).
  Old long-form numbers for comparison: Ep.1–4 compilations 5–31 views; 50-level videos 118–150.
  Metricool brand 6995923 is NOT reachable by the connector now (403) — its Dec posts still go out on their own.
- 2026-12-06 09:09Z: user asked to bring mt-001 forward to 13:00 Istanbul (Sunday). Trigger trig_01P2JYwW7ncKH2KGeXCcu45U moved 18:40Z → 10:00Z.
  The user offered to push today's BWL Shorts to tomorrow, but Metricool brand 6995923 still returns 403, so I can't move
  mmath-005 (15:00 Istanbul) or xodd-001 (21:30 Istanbul). With xodd-001 that makes ~8 BWL YT uploads in the rolling 24 h,
  so its YouTube copy may be refused. The user can move it in the Metricool app.
- 2026-12-06 10:05Z: mt-001 draft ready in vidIQ (post 8c14403c-ba5a-4116-9aed-ada5ddee3d8f rev 322f8eab, upload e23b7e7b,
  thumb image 0b8813ac). Publish blocked: YouTube verification (MFA) is needed. Waiting for the user, then
  publish again with the same postId/revision (safe, no double post). BWL 24 h count at 10:00Z = 5.
- 2026-12-06 10:20Z: mt-001 PUBLISHED after the user re-verified YouTube in vidIQ: https://www.youtube.com/watch?v=S6-QMMkQfgA
  (public, Education, thumbnail via draft). vidIQ free plan = 3 YouTube uploads/day; 2 left until 08:00Z 12-07.
  Note: mv-001 trigger at 01:58Z 12-07 counts toward the 12-06 Pacific day (3rd of 3), which is fine.
- 2026-12-06 11:20Z overall check (Zapier, no vidIQ credits). BWL: 43,362 views, 34 subs. Best: odd-one-out sDR6 4,322;
  6÷2 Short 953 with 14 comments (the debate format works). Spot-the-difference Shorts are dead: 0-1 views after 4-9 h, so
  stop that format. mt-001 long: 54 views in 1 h, the best start of any BWL long video. Box Pop YT: 17,481 views,
  13 subs, still suppressed (tests 2-3 views; xs-001 2 views in 2 h). TikTok day 1: 259 views over 5 posts.
- 2026-12-06 user: "Önemli olan videoların çokluğu değil. En sonki kalitede yaptığımız videolar." QUALITY OVER QUANTITY.
  Priority from now on: new videos at the quality of the latest work (mt-001/mv-001 long-form, the 6÷2 debate Short,
  odd-one-out sDR6-style, harder questions that start debates). From the old backlog, use only the formats that work
  (db-* debate, odd-*); leave txt/col/illusion/spot-the-difference unless there is a gap. Fewer, better uploads are fine.
- 2026-12-06 13:30Z SEO PASS (user asked): 9 old BWL long videos got new titles, descriptions, tags and pro thumbnails
  (channel2/thumbs_pro.py, files in channel2/thumbs_pro/, metadata in channel2/thumbs_pro/SEO_2026-12-06.json). Done via Zapier BWL
  connection 02f2f75f (videos PUT snippet + update thumbnail), no vidIQ credits. Old titles had "Ep. N"/"Part 2"/brand; new = format +
  number + difficulty + hook. Ep5/Ep6 (on_muncNw6Y 12-08 17:00Z, oFbw3FyMans 12-11 17:00Z) are still scheduled private.
  Shorts titles left as they are (Shorts traffic comes from the feed, not from search). Check views of these 9 in ~1 week.
- 2026-12-07 02:02Z: mv-001 PUBLISHED via vidIQ (post 4e7a0f57): https://www.youtube.com/watch?v=oOuFznR5ljw (public, cat 27, thumb dcc0b185).
  BWL 24 h count incl. this = 7. vidIQ YT uploads left today: 1 (reset 08:00Z). mt-001 S6-QMMkQfgA = 216 views after ~16 h.
- 2026-12-07 04:40Z USER: "uzun videolara ağırlık verelim" (long-form focus; monetization counts only long-form watch hours). BWL watch time last 365 d: Shorts 111 h, long 14 h.
  of-001 Food odd-one-out (60 levels, 11:15, Ethan voice, pro thumb) rendered; upload scheduled by send_later trig_01SbWbmcchXkoWeZdY7EpjzW at 10:00Z, publishAt 12-09 17:00Z.
  thumbs_pro.shadowed() fixed (blur was clipped to a hard box); all 12 pro thumbnails re-rendered and re-uploaded via Zapier. Planning trigger prompt updated for the long-form focus.
- 2026-12-07 08:36Z daily Shorts run: 6 BWL uploads in last 24 h -> no Shorts today. of-001 upload task moved 10:00Z -> 12:40Z (after the 12:00Z Metricool Short leaves the window crowded less).
  Daily Shorts trigger rewritten: max 1 Short/day, winning formats only, long videos get priority for the vidIQ quota.
- 2026-12-07 12:45Z: of-001 uploaded via vidIQ (post 99b258a7): yBtasAc9duE, verified private + publishAt 12-09 17:00Z. vidIQ YT left today: 2.
- 2026-12-07 USER: "Haber vermene gerek yok. Kredi harcamasın." -> no progress messages; reply only when asked or when something fails / needs the user. Keep runs lean.
- 2026-12-08 USER: "Popbox'ı rahat bırakalım. Diğer kanalımıza odaklan." -> Box Pop on hold (daily check trigger trig_01MBhX5uMXKNixYpvcGsps5a disabled). All effort on Brain Warp Lab long-form.
- 2026-12-08 USER GOAL: monetization ASAP ("bir an önce para kazanmayı açalım ki Shorts'tan da para kazanalım").
  YPP needs 1,000 subs + 4,000 long-form public watch hours (12 mo) OR 10M Shorts views (90 d). Now: 38 subs, ~14 long h.
  Subscriber plan (no new channel yet): (1) weekly SERIES "Find the ODD One Out – <Theme> Edition", every Sunday 20:00 Istanbul,
  each outro announces NEXT WEEK's edition (levels_long.py --next="..."), descriptions carry "🔔 NEXT: ..."; (2) comment-your-level
  community prompt; (3) Shorts point to the long series. Series order: Food 12-09 (Wed, already set) → Animals 12-13 → Christmas 12-20
  → then Sports/Flags/Space. Mid-week slot: math long (mathtest_long, 50 questions). Re-evaluate subs after 2-3 weeks.
- 2026-12-08 03:13 (user: "Brain'a farklı bir şey yükleme ve görev oluşturma. Takvimden devam etsin, bozmayalım"): BWL = existing calendar
  only (weekly Odd One Out series + 1 winning-format Short/day). No new concepts, tests, extra uploads or new scheduled tasks for BWL.
- 2026-12-08 04:19 (user: "Hepsini listeler haline mi getirsek"): BWL long-form playlists (Zapier 02f2f75f):
  PLdjcL6tvuTiw "Find the ODD One Out 👀 60 Levels – New Edition Every Week" = yBtasAc9duE, dhKWnzK0IcI, exAAyZTB5P0, c3h2VUOy3Sw (+ each new edition; upload tasks add it);
  PLcCXibqb3W6w "Math Tests 🧮 Can You Pass?" = S6-QMMkQfgA, oOuFznR5ljw;
  PLA0sAqxxCuGA "Brain Warp Lab Episodes" = xvUwadB7Ep4, 74KR2mESnkI, R3K6T2zkNlo, GPozJHY0NLo, on_muncNw6Y, oFbw3FyMans.
  Older Shorts playlists (odd one out / emoji math / illusions / spot the difference) left as they were.
- 2026-12-08 12:45Z: oa-001 Animal Edition uploaded via vidIQ (post 078abf42): JFUTvEXL344, verified private + publishAt 12-13 17:00Z, added to PLdjcL6tvuTiw. vidIQ YT left today: 1.

## Channel 3 (Peekabox Quiz -> Trivizard)
- 2026-12-09: name Trivizard (@Trivizard free on 12-09; backup Knowlympics). YouTube makes the user wait 5 days before renaming. Art in channel3/art, sample channel3/out/gk-001.mp4. Paused until the user says go.
- 2026-12-09 12:53Z: ox-001 Christmas odd-one-out uploaded via vidIQ (post b29d4e13): i2kQV_U4YzI, verified private + publishAt 12-20 17:00Z, added to playlist PLdjcL6tvuTiw. vidIQ YT left today: 1.
- 2026-12-09 13:35Z USER: views felt down; "yükleyebildiğin kadar yükle ... hareketlendirelim". Analysis: 20 s odd-one-out Shorts win (2k-8k), math Shorts plateau ~1k, spot-the-difference dead, days with 7-8 uploads left Shorts at 2-22 views, long videos 4-241 views.
  Actions: os-001 Sports uploaded (post 238de3de) NkWC-G7kwXg private publishAt 12-11 17:00Z + playlist; trig_017euwNaj8wTQm2dWBVvoZVP (os-001 12-10) disabled. ox-001 moved to 12-16 17:00Z, description "More editions" line. Series: Food 12-09, Sports 12-11, Animals 12-13, Christmas 12-16, Faces target 12-20.
  Queue: titles cleaned (no hashtags), 3 hashtags in description, reordered 2 odd-one-out : 1 debate. Daily vidIQ task now up to 2 Shorts (16:00Z, 19:00Z). vidIQ YT quota used up today.
- 2026-12-09 15:58Z planning run: oc-001 Faces edition rendered (11:15, re-encoded 42 MB, pro thumb). Upload set by repurposed trig_017euwNaj8wTQm2dWBVvoZVP at 12-10 12:50Z, publishAt 12-20 17:00Z. ElevenLabs left ~348 credits.

## 2026-12-10 — Zapier moved to a NEW Zapier account
Old connection IDs are gone. YouTube connections now:
- Brain Warp Lab  = 02f2f75f-5c04-8ad7-8a61-84ec8a726a66
- Box Pop Quiz    = 02d871ac-9529-8dc2-9f85-6a6155bff0a1
- Nebulull        = 026223c1-abd2-88e3-a62f-47a15b3d41b6 (UCvVE9YNuwLJi88e-cCrV0iQ, @nebulull)
Flag Quest / Zeipan are NOT connected in this account.
GET = execute_zapier_read_action tool_name youtube_make_api_get_request; POST/PUT = execute_zapier_write_action tool_name youtube_make_api_mutating_request.
- 2026-12-10 12:55Z oc-001 Faces uploaded via vidIQ (post 59aa0f70) → Rnmef_4LPa8, private publishAt 12-20 17:00Z, added to PLdjcL6tvuTiw.
