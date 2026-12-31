# M554: Signet Ring + Minimal Ring, 3D stills (for approval)
- Real 3D models (Blender via `pip install bpy`), built from the store photos. No AI generation, no cost.
- `src/ring.py`: the models and metals (silver, gold, black, matte). `src/s1.py`: the scene. `src/comp.js`: adds the logo.
- Render: `python s1.py -- pc=100 spp=72 ef=1.25 sf=<signet finish> mf=<minimal finish> out=F1.png` (about 2 min each).
- Grade: `convert -level 5%,93%,1.04`, gold also `-modulate 100,118`.
- C1 silver signet + black minimal, C2 both gold, C3 black signet + silver minimal.

## Film, M554C1 (Eli: rings smaller in frame, no block)
- `film/M554C1.mp4`: 8.8 s, 1080x1920, 25 fps, logo only, music `m-s3-silver`. Same models, seamless white surface.
- Render: `python film.py -- dir=fr pc=75 spp=12 ef=1.25 sf=silver mf=black a=0 b=220` (220 frames, about 75 min on 4 cores; rerun to resume), then `sh cut.sh fr M554C1.mp4`.
- The film replaced the C1 still on the canvas; the still is `M554C1.jpg`.
