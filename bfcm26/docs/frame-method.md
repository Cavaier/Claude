# Frame Method & video-still rules

- Frame Method ads go in the video lanes (MEN +4820, WOMEN +14220) as their own row, one video per C slot, with the copy note at +8300. They're finished videos (no Seedance draft/final step).
- **Stills cut from video (Eli, W421):**
  - Keep it simple: grab the still from the graded video, the same look as the Frame Method ad (`grade.py` on the frame), and build the static on it.
  - No extra grading pipeline. Eli rejected the pro_grade / retouch / finish passes on W421; the scripts stay in `bfcm26/video-ad/` but are not the standard.
  - Cropping is free, for variety.
  - No set tricks on screen (Eli, M464): skip any scene where the white foam piece used on set to fit the bracelet is visible (often under or behind the clasp).
  - The layout still follows the IM8 flow (Eli, W424): each C copies its own IM8 Health static from Trendtrack, and an IM8 refs board goes in the row. A plain text-on-photo layout is not enough.
- **No shadows behind video text (Eli, Oct 15):** never put a dark veil, gradient band, radial smudge or box behind on-screen text in videos. Keep text readable by placing it over a calm, darker part of the shot (or choosing a different shot), not by darkening behind it. `cards4.js` no longer draws a veil.
- **Vary the on-screen text (Eli, Oct 15):** every video and every scene gets its own Black Friday line. Don't reuse the same lockup set ("Black Friday / 30% off sitewide", "Waterproof", "Recycled 316L", "No code needed"…) across C1–C3 or across batches. Before building, compare the new lines against the last batches' lockups (`bfcm26/video-ad/specs/*/lockups.json`, `ovl-*.json`) and rewrite any repeat. The offer stays true (30% off sitewide, prices already reduced), only the wording changes.
- **Rotate the RAW sessions (Eli, Oct 15):** don't lock into the same sessions. Women have Sessions 5–11 plus iPhone shots, men Sessions 1–2. Before each new video batch, check which sessions the last batches used (copy notes, `specs/*/*-shots.txt`) and pick a session that hasn't been used recently. Index new sessions with `browse.js` + `walk.js` and keep the walks in `specs/`. Used so far: W Sessions 10, 11 and 6 (W new Frame Method), M Sessions 1 and 2.
- For the delivery upload, use the Frame.io API flow under **Delivery**. The RAW footage is read through the public share in a headless browser (FRAME_METHOD.md §4).

## Single-take style (Eli, Dec 7: "that's how you should be doing the video ads")
Reference: Vacier (Meta page 106321194484973, e.g. ad 1434993722012175). Use this as the default for Frame Method video ads.
- **One unbroken take**, 5.5–9 s, no cuts and no scene headlines. Only a small white logo, top centre (y 300, 150 px wide), off the jewellery, rendered sharp from the official SVG with `video-ad/logo_card.js` (Eli: the downscaled PNG looked unsharp; middle left was tried and rejected).
- **Heavily slowed, dreamy**: real slow motion (100 fps footage at 4x to 25 fps), with one small natural movement (water pulling back, sand falling, a hand turning).
- **Extreme macro on the metal** so the craftsmanship (links, edges, reflections) is the subject; punch in from the 4K frame.
- **Colour (Eli's reference photo, black duo macro on a wrist):** soft, natural, matte and low contrast; natural beige-pink skin (not orange, not olive, not heavily tanned), neutral white balance, low saturation, razor-sharp detail. Use it whenever it looks good on the footage. Keep the grade light and never grey or heavily desaturated; pick clean skin and a clean scene (Eli rejected a sand-covered wrist with a grey grade). Starting grade: `video-ad/specs/s3-silver-single-take/grade.txt`.

**Export check (every video):** must be H.264 High, `yuv420p`, level 4.1. `yuv444p` / "High 4:4:4" does not play on phones, in browsers or in Claude (happened on the W S13 film). Verify with `ffprobe -show_entries stream=profile,pix_fmt` before sending.

**Rejected looks (Eli, Dec 24):** W S13 v2 (near-raw, burnt-out sunlit walls) read as unpolished; v3 (three cuts, heavy brown/bronze LUT) was rejected outright. Do not use `video-ad/look.py` or `build_campaign.sh` as a default. Go back to the approved recipe: one slow take, close on the jewellery, soft light, light natural grade.

**Approved (Eli, Dec 24, "amazing love it"):** `W-S13-Black-TOF-Single-Take.mp4`: one slow take, soft light, natural colour, cream linen, logo only. Use it as the women's reference. Logo: black only on linen or plain backgrounds; over skin use white with a soft shadow (black on skin looks like a tattoo).
Logo size (Eli, Dec 24): minimal, airy, luxury. 200 px wide on 1080 for logo-only films (300 px was "too big", 150 px "slightly too small").

**On-screen video text follows the brand type (Eli, Dec 28):** Figtree capitals, weight 300 with 400 for emphasis (400 when white on skin), letter spacing 0.04em, headline about 58 px; small label 22 px, weight 500, 0.1em. Never 500/600 headlines (W500 C1 was rejected as off brand).
