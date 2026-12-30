GW="huesaturation=saturation=-0.12:colors=r+y,selectivecolor=reds='0.05 -0.06 -0.05 0':yellows='0 0 -0.08 0',curves=all='0/0.01 0.25/0.255 0.5/0.53 0.8/0.815 1/0.98',unsharp=5:5:0.4"
GB="selectivecolor=reds='0.03 -0.07 0.02 0':magentas='0 -0.25 0 0',eq=saturation=0.92,curves=all='0/0 0.2/0.175 0.5/0.505 0.8/0.825 1/1',unsharp=5:5:0.4"
GM="huesaturation=saturation=-0.15:colors=r+y,selectivecolor=reds='0.07 -0.03 -0.08 0':yellows='0 0.02 -0.08 0',curves=all='0/0.012 0.25/0.265 0.5/0.525 0.8/0.785 1/0.96',unsharp=5:5:0.3"
GW2=GM.replace("0.07 -0.03 -0.08 0","0.10 -0.08 -0.04 0")
GS="huesaturation=saturation=-0.10:colors=r+y,selectivecolor=reds='0.05 -0.05 0.0 0',curves=all='0/0.005 0.25/0.25 0.5/0.525 0.75/0.77 1/0.98',unsharp=5:5:0.45"
def g(b): return GB if b.startswith('W508') else GW if b[0]=='W' else GS if b.startswith('M552') else GW2 if b.startswith('M551') else GM
