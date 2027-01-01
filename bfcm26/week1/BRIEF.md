# Week 1 brief for helpers (binding)

Cavaier, minimalist jewelry. Evergreen: no offer, price, deadline or red. English. Repo `/home/user/Claude`.
Read first: `CLAUDE.md` (2027 weekly plan, Local-store and brand films, Statics, Brand, Logo, claims), `bfcm26/week1/plan.md` and the renders already in `bfcm26/week1/*/`.

## Diversity
Eli wants extreme diversity: almost no ad this week may look like another. Look at every finished batch in `bfcm26/week1/` (png, jpg, posters) before choosing scenes, and again before finishing. Don't reuse their photos, clips, layouts, IM8 references or worlds. Other helpers work in sibling folders at the same time.

## Funnel
- **TOF:** mood, product and brand only. No benefits, claims, lists or questions, in the ad or in its copy. Logo, or logo plus a few quiet words.
- **MOF:** product facts from the allowed claims list, light on words.
- **BOF:** decision help. Still no offer or false urgency.

## Product
- 3x stack = exactly three pieces: one flat polished cuff, one box chain, one square chain. 2x duo = exactly two chains (box and square) with bar tags, no cuff. Count them in every image.
- Chains are thin. AI made them too thick, and made the square chain look like a curb, snake or herringbone chain: compare with the real listing photo up close.
- The tag engraving must read CAVAIER. AI wrote "CAVAJER". Show the tag's blank back, turn it away, or retouch the real engraving in.
- No rings in any ad (Eli rejected them).
- Gold is light 14k gold, never brassy. Men's ads use men's photos and skin, women's use women's.

## Look
- Official logo SVG only (`bfcm26/brand/`), never typed, and always SMALL: 110 to 130 px wide on statics, 200 px on films. No big mastheads.
- Airy, light, high-end. Figtree 300/400 on statics, square black buttons, no large dark fields on statics.
- No faces above the nose tip, no confusing body angles, no dull jewelry, no foam or waves over the metal, no fists by the sea. Skin natural and even, not orange, pink or pale.
- Key text within y 270 to 1536. Contrast p10 4.5 or more (3 or more for text of 24 px and up; `bfcm26/tools/roas.js`, `roas.py`).

## Deliver only into your own `bfcm26/week1/<batch>/` folders
- **Statics in HTML:** `<batch>C1.dc.html` to C3, same skeleton as `bfcm26/canvas/M473-C1.dc.html` (support.js line, x-dc, script block), editable text, inline styles, local images as `src="@@<filename>"` (logo too), file names starting with the batch and under 1.5 MB each. Plus `<batch>C1.png`, a 1080x1920 render with Figtree really loaded (npm if Google Fonts is blocked).
- **Finished images:** `<batch>C1.jpg` (1080x1920 with logo) and `-nologo.jpg`.
- **Films:** `<batch>C1.mp4`, 1080x1920, H.264 High yuv420p, faststart, AAC to the end, under 18 MB, and `<batch>C1-poster.jpg`.
- **IM8 batches:** `ref-C1.jpg` to `ref-C3.jpg`.
- **AI batches:** `prompts.json`.
- **copy.md**, in this shape (no tables above Photos):
  `# <batch> · <funnel> · <product>`, then primary text, headline (27 characters max), description (27 max), landing page with EU and US links, either once or per ad; then `## Photos` with every source.

## Limits
- Don't commit, push, publish to an artifact, upload or change anything on Frame.io, or touch ad accounts or files outside your folders. Use your own temp dir for scratch and install packages there, not in the repo.
- Never print tokens or keys. If a key or host fails, report the exact error.
- The machine has 4 cores shared by all helpers: at most 2 threads each, and keep single commands short.
- Look at everything full size (films: start, middle, end) and fix it before finishing. Say honestly what is weak.
- Report in at most 10 lines: files, pass or fail per ad, sources, anything weak or uncertain.

## Necklace duo (M570 to M572)
- **Product:** "Duo Rope Necklace", men's only, handle `duo-rope-necklace-for-him` (EU and US). Black, silver or gold.
- **What it is:** exactly two fine rope chains (round, tightly twisted, about 2 mm, no visible open links), one shorter and plain, one longer with a slim vertical bar pendant engraved CAVAIER, read top to bottom. Look at `necklace-ref/` at full size, and at the single Rope Necklace and Rope Pendant Necklace listings for close-ups. Count both chains and the one pendant in every image.
- **Size:** one size. Never say S/M/L, adjustable or extension chain for it. Allowed facts: waterproof, sweat and heat resistant, recycled 316L stainless steel, black, silver or gold, jewelry case included, free shipping, Trustpilot 4.5 with 3,000+ reviews.
- **Don't** add bracelets or rings. Necks and chests are fine, but no face above the nose tip, and no oiled, flexing or sexualised torso.
- The three listing photos are one shot in three finishes, so use them in at most one ad per batch.
