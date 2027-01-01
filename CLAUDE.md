# Cavaier Speed Ads Creator

Eli (Cavaier) makes Meta static and video ads on a canvas and drives the work with comments. This file is the working rulebook for any Claude session on this repo. The canvas Brief note carries the same rules for the team.

## Where things live
- **Canvas:** "Cavaier Static Ads Lab", https://claude.ai/artifact/PWhEp18Jbd4yd9WMA2kZto (Design canvas). Files: `project/canvas.json` plus one `project/*.dc.html` per artboard. Keep the `<script src="./support.js"></script>` line. Assets are uploaded to the artifact and referenced as `/_blob/<id>`. Re-read `canvas.json` before editing, because Eli edits it too.
- **Local ads canvas (from Dec 31, 2026):** "Cavaier Local Ads", https://claude.ai/artifact/18CTUsLSWHhNh7fANqw85L, backup in `bfcm26/canvas-local/`. The Static Ads Lab canvas is full (1 GB of assets), so new local batches go here. **Order (Eli): canvas for approval first, then Frame.io, then ads.**
- **Repo:** `Cavaier/Claude`, branch `claude/focused-davinci-41clp5`. `bfcm26/canvas/` holds the canvas backup, `bfcm26/tools/` the scripts, `bfcm26/video/` the Seedance inputs, prompts, drafts, finals, ads and `tasks.json`, and `bfcm26/frame/<Batch>/{EN,no text}/` the files that went to Frame.io. Back up the canvas and push after every change.
- **Language:** everything is in English: canvas, replies, ClickUp, deliverables.

## Canvas layout
- **Two sections:** BLACK FRIDAY on the left (x 0–18300) and EVERGREEN on the right (starts at x 19400).
- **Lanes:** each section has four: MEN statics (+0), MEN video ad sets (+4820), WOMEN statics (+9400) and WOMEN video ad sets (+14220).
- **Rows:** one batch per row, rows 2400 px apart. Columns inside a statics lane:

  | Column | x offset |
  |---|---|
  | IM8 refs | +0 (width 420) |
  | C1 | +500 |
  | C2 | +1660 |
  | C3 | +2820 |
  | Copy note | +3980 (width 600) |
  | Video C1 | +4820 |
  | Video C2 | +5980 |
  | Video C3 | +7140 |
  | Video copy note | +8300 |

- **Notes:** Brief (x -720), red COMMANDS note (x -720, y 1300), Evergreen rules (x 18680, y 0) and the blue ACTIVITY & QUEUE note (x 18680, y -1700).

## Choose the method first (every new batch)
Before making any new batch, always ask Eli which method to use, with one short question:

| Method | What it is | Rules |
|---|---|---|
| **Imitation** (current default) | C1–C3 each closely copy their own IM8 Health ad, using real Cavaier photos from Figma. | **Statics** below. ClickUp Creative Origin: Imitation. |
| **Ideation** | Our own concepts with our own generated images (OpenAI image model, real product photo + look reference). | **Ideation images** below. Creative Origin: Ideation. |
| **Frame Method** | Video ads cut from the real RAW footage on Frame.io, in the Vacier-style macro look: graded (skin sun-kissed / tanned, never pale), slow motion, white Figtree lockups, ElevenLabs music. | `bfcm26/video-ad/FRAME_METHOD.md` (full rules) and the tools in `bfcm26/video-ad/`. Creative Origin: Ideation. |

- **Ask the angle too, batch by batch.** Black Friday is one angle, not the default. Each new batch gets its angle and offer from Eli (Black Friday 30% off, Evergreen with no offer, or another angle). The copy, labels, red accent and ClickUp Style/Angle/Offer follow that answer. The Black Friday examples in FRAME_METHOD.md apply only when the batch is Black Friday.
- A comment on an existing ad (redo, video, 1080p, push…) never needs this question. Only new batches do.
- Whatever the method, the batch still goes through our system:
  - Canvas slot, ACTIVITY & QUEUE, IN PROGRESS box and status tags.
  - `M/W Batch ###` naming, copy note and ROAS/safe-zone check.
  - Backup and push.
  - Delivery via "push to clickup and frame".
- Frame Method, stills from video, video text and RAW session rules: read `bfcm26/docs/frame-method.md` before that kind of work.

## 2027 weekly plan (Eli, Jan 1, 2027)
- **30 batches every week**, for EU, US, SE, NO, PL and NLB. Extreme diversity: almost no batch may look like another that week. Mix Frame.io footage, AI generations, graphics, IM8 imitations and more, always on brand.
- **No 3D-rendered rings (Eli, Jan 1, 2027):** the M554 signet and minimal ring renders were rejected ("the rings are bad"). Week 1 has no ring batches.
- **Funnel split (Eli):** most TOF, a little MOF, fewest BOF. Week 1: 20 / 7 / 3 batches (`bfcm26/week1/plan.json`). TOF = mood, product or brand only, no benefits, claims or lists.
- **Eli loved (Jan 1, 2027), make more in this spirit:** W514C2 (two silver chains cut out huge and cropped by the edges on flat pale blue, tiny logo, one spaced word "SILVER") and the second scene of M562C3 (C0120: palm moving over the forearm, hard sun and shade, black background, silver shining, one slow-motion take).
- **Week 1 review (Eli, Jan 1, 2027):** M566C3 "very good job" (real studio macro of the gold stack, short headline, black CASE badge). Eli deleted every AI batch reviewed so far (M558, M559, M565, M567, W509, W515, W520 and two of three W511); real footage, real photos, graphics and IM8 layouts mostly stayed. Color grading is what Eli comments on most: check skin (even, warm, never muddy, greenish, pink or blotchy), clean neutral blacks and whites, and shine on the metal. Deleted ads: `bfcm26/week1/deleted.json`; never put them back.
- **One strong scene beats two (Eli, Jan 1, 2027):** on M562C3, W523C1 and W523C3 Eli asked to drop the second scene because it broke the mood. Default to one unbroken slow-motion take; use two scenes only when light, colour and place match.
- **Sound variety (Eli, Jan 1, 2027):** Eli noticed that nearly all week 1 films share the same music and none has a voice-over. Fine for week 1, but plan more variety: several calm tracks in the style of the two approved ones (never beat-driven) and ElevenLabs voice-over on some films (`bfcm26/docs/video-voice.md`).
- AI-generated images and video are allowed as part of this mix (overrides "No generated images unless Eli asks" for these batches).
- All new campaigns, EU and US included: 7-day click + 1-day engaged view, cost cap 500 kr / $50.
- **All 30 go to every country** (Eli). Finland is inactive: ignore it. EU campaign 5,000 kr a day, US $500 a day, both created and paused until the approved ads are in; ids in `bfcm26/docs/meta-local-campaigns.md`.

- **Nothing goes into any ad account, not even paused, until Eli says so (Eli, Jan 1, 2027).** Finish the canvas first.

## Local-store and brand films (Eli, Dec 31, 2026)
- **All TOF:** one calm slow-motion take (or 2–3 scenes), logo only at 200 px. No benefits, claims, questions or product lines ("cheesy MOF BOF angles").
- **Font:** the website uses **Avenir Next**, not Figtree. Any text on a film must be Avenir Next, light. The font file is not in the repo: ask Eli for it, or stay logo only.
- **Music:** only `w-s13-tof` (women) and `m-s3-silver` (men). Never beat-driven tracks (w414-*, m462-*, m463-*, m465-*, m480-*).
- **Colour:** match Vacier's video ads: skin a deep warm brown, metal the brightest thing in frame, whites neutral-cool, no blown walls. Grade: `bfcm26/local-batches/src/tof/vac.py` (women, gamma 1.85) and `vacm.py` (men, 1.5–1.7).
- **No faces (Eli, Dec 31, 2026):** never show more than up to the tip of the nose; crop or pick another take. Avoid confusing body angles (W507C1 v1, W508C3 v1). Men's skin even and natural, not orange or pink (`vacn.py`, `vacw.py`).
- **Rejected files (Eli, Dec 31, 2026):** delete them from Frame.io. Never make "Rejected" or other extra folders there.
- **Scenes:** jewelry must shine; never dull or dark gold (C0158, C0159, C0160, C0396). No foam, waves over the metal, or fists by the sea.

## Workflow
- **ClickUp is no longer used (Eli, Dec 28, 2026):** never create, read or update ClickUp tasks. Batches, naming and approvals happen in Frame.io only. This overrides every ClickUp step elsewhere in this file and in `bfcm26/docs/`.
1. **Commands:** Eli comments on an ad (C key) and sends it to Claude. A comment is the approval, so never ask again. Commands are redo, video, 720p/1080p, reject, mp4, "push to clickup and frame", or free text.
2. **Queue:** every comment goes onto ACTIVITY & QUEUE right away (QUEUED → RUNNING → DONE, with times).
   - Commands on the same ad merge, and the latest wins.
   - Seedance work arriving within ~2 min is sent as one job.
   - Update the note when a job starts and when it ends.
3. **In progress:** a blue IN PROGRESS box goes in the exact slot while it's being worked on.
4. **Status tags:** `bfcm26/tools/tags.py file "TEXT|color" …` puts a tag stack top left.
   - Labels: DRAFT · 480p (yellow), RENDERING (blue), FINAL · 1080p · SOUND (green), CLICKUP ✓ DONE and FRAME ✓ UPLOADED (green; blue while running).
   - The stack carries `data-tag="status"`, and render.js, split.js, strip.js and roas.js strip it from exports.
5. **Replies:** reply in the comment thread, resolve it, and keep the chat reply to one short line.

## Statics
- **Batches:**
  - A batch is one ad set: C1, C2 and C3, each copying its own IM8 Health ad closely.
  - Find them with Trendtrack `search_ads` (query "IM8 Health", brand, image, all statuses, sort by reach).
  - Text sits on the photo, never in a box over the product.
- **New batch tasks in ClickUp (Eli):** create the batch task as a subtask of the current parent (e.g. BF26), named only `M Batch` or `W Batch` with no number, and set right away **Editor = Eli** (field `f718a78d`, option `4a2dc5cb`) and **📸 Ad Type** (field `0d443f6d`: IMAGE `5ac86b91`, VIDEO `8683b62f`, IMAGE & VIDEO `69ad1397`, CAROUSEL `6c4a57d6`); without those two the automation does not fire (Eli). The ClickUp automation assigns the next batch number (numeric order of the whole ClickUp) and creates its Frame.io folders about 5 minutes later. Read the number back from ClickUp before naming the canvas boards, then fill the fields and C1–C3 rows.
- **Naming:**
  - **New short names (Eli, Dec 28, 2026), for every new batch:** batch `M550` / `W505`, ads `M550C1`, `M550C2`… (no "Batch", spaces or dashes). Local versions add the country: `M550C1-SE`. This replaces the older `M Batch ### - C#` form below and elsewhere; old batches keep their names. A batch is one ad set and can go past C3. Last used numbers: M554, W508.
  - Men: `M Batch ### - C#`. Women: `W Batch ### - C#`.
  - Black Friday men started at 467 and women at 415. Evergreen men start at 445.
  - Video batches take the next free number.
- **Photos:** pull fresh product photos for every new batch from the Cavaier Figma file (https://www.figma.com/design/dEEVzBXoylSdZoRs0gonHn/Cavaier?node-id=17-2, file key `dEEVzBXoylSdZoRs0gonHn`, node `17-2`). Photos already on the canvas may be reused, but never build a batch only from them: each new batch brings in new images that fit its IM8 reference (right product, finish and gender).
- **Products:** 3x Minimal Stack Set and 2x Duo Minimal Set. The 3x stack is three separate pieces: one flat polished cuff bangle, one box chain and one square chain (never call it a snake chain). Count the pieces in every photo before using it (Eli, M490 C1): a stack ad must show all three (cuff + box chain + square chain), a duo ad exactly the two chains with the bar tag and no cuff; a photo with a cuff + one chain is neither, so never use it. A name with a dash ("3x Minimal - Stack Set") is the women's product, without a dash the men's. Men's ads use men's photos only, and men and women never mix.
- **Brand:**
  - Graphite monochrome (black, white, light grey) in Figtree. Headings are uppercase 300/400, labels uppercase with 0.1em letter spacing.
  - Keep it high-end and airy, never chunky (Eli approved M473 C1 as the reference): headline about 50 px, weight 300/400, letter spacing 0.04em; body about 27 px, weight 300, line height 1.6, narrow column (about 720 px); logo small (about 110 px wide); slim button (80 px tall, 22 px label); CTA buttons are square black blocks with no rounded corners, the same on women's and men's ads (no pill buttons); generous white space.
  - Keep backgrounds light. No large black or dark fields dominating the ad: black is for type, buttons and small accents.
  - Red `#A82C24` is only a small accent, only on light monochrome Black Friday layouts. Never red in Evergreen.
- **Logo: official files only (Eli, Oct 20).** Never type "CAVAIER" as text or draw a fake wordmark. Use the official SVGs: black `/_blob/e55fdf6d25b95727d07cd5804811eb0f` (on light backgrounds) and white `/_blob/5881b4d35e334e5648eb69be1ec91006` (on dark photos), as `<img>` about 110 px wide. Repo copies: `bfcm26/brand/cavaier-logo-black.svg`, `bfcm26/brand/cavaier-logo-white.svg` (also the old PNG `/_blob/b5d78a878b48e10609c923597dd1852e` is the black logo). Never `filter: invert()` the black one when the white file exists.
- **Figma "Static Ads 2" women's photos are mostly AI-generated (found Oct 18):** their Figma image-fill names say so ("Gemini_3_Nano_Banana_Pro…", "AI_image_generation…", "slightly_change_pose…", "Change_hand_pose…"). Check the fill name before using any Figma photo; only treat it as real when it is a camera file (DSC…, shoot names) or a Shopify listing image. The only real silver women's 3x stack photo is the Shopify studio shot 12616-41.
- **No generated images unless Eli asks (Eli, Oct 15):** the generated images kept failing, so every ad uses real photos (Figma, Shopify listing, or stills from the RAW footage). If a product or finish has no usable real photos left, tell Eli and offer another finish instead of generating one.
- **Static photo look (Eli, Oct 20 reference: black duo macro on a wrist):** bright, clean and natural. Soft diffuse daylight, white or very pale grey background, neutral to slightly cool white balance, true natural skin (not orange, not tanned, not dark), low contrast and matte, low saturation, macro framing with shallow depth of field, and razor-sharp detail in skin texture, fine hairs and every chain link. The metal shows its true colour (black stays deep black, silver bright, gold light 14k). Avoid dark, moody, heavily warm or high-contrast grades on statics. (Videos keep the Frame Method look in `bfcm26/docs/frame-method.md`.) The reference image is not on disk yet: save it as `bfcm26/ideation/style/static-look.jpg` when Eli shares the file.
- **Gold must read as light 14k gold (Eli, Oct 20):** bright, pale warm yellow, never dull, dark or brassy orange. Check every gold ad; run `bfcm26/tools/goldfix.py in.jpg out.jpg` on every gold photo (approved on W438: soft clean base, warm natural skin, Lightroom-style polish with held highlights, clarity and texture, light 14k gold). Skin must stay warm and natural, never pale, grey or orange. House filter (Eli picked B · Film, Oct 20): goldfix.py ends with `preset.py film` (matte lifted blacks, creamy highlights, gentle warmth, fine grain); use `preset.py <img> <out> film` alone on silver and black photos so every static shares the look (lifts only gold tones, keeps skin and chain links) and use the result.
- **Ideation images:** only when Eli asks; rules in `bfcm26/docs/ideation-images.md`.
- **Format:** 1080×1920. Key text stays out of the top 270 px and the bottom 384 px.
- **True claims only:**
  - Waterproof; sweat and heat resistant.
  - Recycled 316L stainless steel.
  - Adjustable S/M/L.
  - Black, silver or gold.
  - "Case included" (never "free case").
  - Free shipping (both stores, confirmed by Eli).
  - Trustpilot 4.5, 3,000+ reviews.
  - No prices or currencies.
- **Black Friday is winter (Eli, Oct 18):** Black Friday is the end of November: cold, dark, rain or snow, cozy, holiday shopping. Concepts, copy and scene details (weather, plans, packing lists, captions) must fit that season; no sunny beach-day or summer framing in Black Friday concepts. But don't make cold, snow or weather the hook either (Eli rejected the W435 snow weather widget): keep the season neutral and sell the product and the offer.
- **Offers:** Black Friday is 30% off sitewide, no code needed. The prices on the website are already discounted, so NEVER say "taken off at checkout" (Eli: not true). Evergreen has no offer and no deadline.
- **Copy note per batch:** primary text, a headline and a description of 27 characters or less each, plus landing pages: EU `https://cavaier.com/products/<handle>`, US `https://us.cavaier.com/products/<handle>`. Handles: men's duo `2x-duo-minimal-set-for-him`, women's duo `2x-duo-minimal-set-for-her`, men's stack `3x-minimal-stack-set-for-him`, women's stack `3x-minimal-stack-set-for-her`.
- **ROAS check per ad** (roas.js + roas.py):
  - Contrast p10 ≥ 4.5, or ≥ 3 for text of 24 px and up.
  - Text inside y 270–1536.
  - Readable at feed size.

## Video, voice-over, delivery
- Seedance + ElevenLabs rules: `bfcm26/docs/video-voice.md`. ClickUp + Frame.io delivery: `bfcm26/docs/delivery.md`. Read the relevant one before that job.

## Trybe creator videos
- Read `bfcm26/docs/trybe.md` before using any. Only Alannah's 3 videos, English originals to EU and US, `trybe=<id>` in the link and at the end of the ad name, never an ad account that is not connected in Trybe.

## Meta country campaigns
- SE, FI, NO, PL and NLB ad accounts: standard attribution, 7-day click + 1-day engaged view (Eli, Jan 1, 2027; never incremental), same campaign names on rebuilds, and links on the country's own domain. Read `bfcm26/docs/meta-local-campaigns.md` before creating anything there.

## Token discipline (Eli, Oct 20)
- Load the detail docs only when the task needs them: `bfcm26/docs/video-voice.md` (Seedance, ElevenLabs), `bfcm26/docs/delivery.md` (ClickUp + Frame.io ids and steps), `bfcm26/docs/frame-method.md`, `bfcm26/docs/ideation-images.md`.
- Hand multi-step jobs (new batches, redos, delivery) to subagents or helper sessions, and ask them for a report of at most ~10 lines: what changed, file paths, ROAS pass/fail, open questions. No long tables or id dumps.
- Don't Read whole board HTML or big JSON into the chat. Use scripts/grep that print only what is needed. Check renders on one small contact sheet, not one image per ad.
- After every canvas change run `bfcm26/tools/sync.sh "<message>"` (backup + commit + push in one call).
- Chat replies: one or two short lines.
