# Evergreen winners + new films for the country campaigns
- `en/` English masters for approval. `src/en.json` holds the on-screen text: copy it per language and rerun `cards.js`, then `build.sh`.
- `film.sh` + `grades.sh`: single takes at 4x slow. Women gold: S13 C0177 from 8.1 s (GW). Men navy shirt: S3 C8779 (120 fps) from 2.95 s (GM2); not 8.6 s, where the chains overlap and look like two pieces. Men cuff: S3 C9993 from 7.6 s (GM3), lint speck removed with `lint.py`.
- W500 C1 and M531 C2 are built on the No Text files from Frame.io (BF26). M388 C2 is the unchanged original; clean file for translation: Frame.io `60b493ac-ea0e-413f-93fb-7af1c7ccfe22`.

## Localized set (Dec 28, 2026)
- Batches `W505` (C1–C6) and `M550` (C1–C6). Frame.io: `2027 / Week 1 / Eli / Image & Video / <batch> / EN, No Text, SE, NO, FI, PL, NL + BE`. C4–C6 only carry the logo, so they are the same video in every country folder.
- `src/mk.py` writes the on-screen text per language, `src/adcopy.py` writes `copy/<lang>.md`. Localized videos are on Frame.io only (rebuild with `cards.js` + `build.sh`); statics are in `local/`.
- Terms follow each local shop's own product page (tål vatten, vanntett, vedenkestävä, wodoodporne, waterdicht).
- Upload: `bfcm26/tools/frameio-broker/upload.py plan.json` (creates folders, skips files already there).
