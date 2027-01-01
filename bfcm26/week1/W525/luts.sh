g(){ python3 grade.py lut/$1.cube "${@:3}"; python3 grade.py $2 lut/$1_m.cube "${@:3}"; }
g d4 gold 1.3 cloth=.30 even=.7 sk=.95 mg=.7
g d5 gold 1.15 even=.7 sk=.95 mg=.8
g b1 black 1.0 cloth=.22 even=.75 cg=3 hl=-30 sk=.92 spec=.22 hue=56
g b2 black .88 sk=.8 even=.6 cloth=.22 spec=.3 mg=.6
g b4 black .8 cloth=.12 even=.65 sk=.92 spec=.3 mg=.5
g g1 gold 1.5 knee=.9 even=.72 sk=.9 mg=.75 hl=-32 lin=8 wn=.5
g g3 gold 1.6 knee=.9 even=.65 sk=.88 mg=.7 lin=12 wn=.5
g g4z gold 1.45 even=.85 sk=.9 mg=.8
g h2 gold 1.75 even=.65 sk=.9 mg=.65 hl=-30 cg=4 wh=61 wb=8 wc=-4 wn=.75
g h3 gold 1.45 even=.75 sk=.95 mg=.75 hl=-32 cg=3
