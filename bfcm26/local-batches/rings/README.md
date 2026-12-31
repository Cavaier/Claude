# M554: Signet Ring + Minimal Ring, 3D stills (for approval)
- Real 3D models (Blender via `pip install bpy`), built from the store photos. No AI generation, no cost.
- `src/ring.py`: the models and metals (silver, gold, black, matte). `src/s1.py`: the scene. `src/comp.js`: adds the logo.
- Render: `python s1.py -- pc=100 spp=72 ef=1.25 sf=<signet finish> mf=<minimal finish> out=F1.png` (about 2 min each).
- Grade: `convert -level 5%,93%,1.04`, gold also `-modulate 100,118`.
- C1 silver signet + black minimal, C2 both gold, C3 black signet + silver minimal.
