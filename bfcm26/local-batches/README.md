> **v1 (benefit copy, Figtree, beat music) was rejected by Eli on Dec 31, 2026.** The redo is TOF, logo only: films in `tof/`, scripts in `src/tof/`. W506 = W_gold, W_black, W_gold2. M551 = M_black, M_silver (C0076), M_sea (C0025). Waiting for approval on the canvas; W507, W508, M552, M553 follow in the same style.

# Localized evergreen batches W506–W508 and M551–M553 (Dec 30, 2026)

18 Frame Method videos (9 s, 1080×1920, real 3.3–4x slow motion), cut only from Women Session 13 and Men Session 3. Evergreen, no offer. Uploaded to Frame.io Dec 31 (108 files). Status: waiting for Eli's approval on Frame.io; nothing is in the ad accounts yet.

| Batch | Product | C1 | C2 | C3 |
|---|---|---|---|---|
| W506 | Gold stack | You'll forget you're wearing it | Gold you can shower in | One less thing to take off at night |
| W507 | Gold stack | Three bracelets. One decision. | Dressed up / dressed down | The one you reach for |
| W508 | Black stack | Not gold. Not silver. Black. | White linen. Black jewelry. | Quiet from afar, detailed up close |
| M551 | Black stack, sea | Go ahead. Get it wet. | Take it off before you swim? | Rain. Gym. Shower. |
| M552 | Silver stack | Silver, without the fuss | One wrist. One wave. (single take) | No watch today? |
| M553 | Black stack | Never worn a bracelet? | Sleeves rolled up. Now what? | Nothing loud. Just black. |

- **Countries:** SE, NO, PL and one Dutch version for NL + BE, plus an English master and No Text. Finland is left out until the new ad account exists.
- **Frame.io:** `Week 1/Eli/Image & Video/<batch>/{EN,SE,NO,PL,NL + BE,No Text}`.
- **Ad copy:** `copy/<lang>.md`, made by `src/adcopy.py`.
- **"Case included"** (W507C3) is not in the Dutch version: the claim was not found on the .nl and .be product pages.
- **Source:** `src/shots.txt` lists clip, start time and zoom for each scene. Build order: `getcut.py`, `copy.py`, `cards.js`, `base.sh <ad> <music>`, `lang.sh <ad>`. `con2.py` checks text contrast through each whole scene, not on one frame only (hands and foam move behind the text).
