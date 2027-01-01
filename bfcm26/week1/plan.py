import json
P=[
("M555","IM8","3x stack, silver","Three different IM8 layouts: offer-free headline + tick list / labelled callouts / photo top, text panel bottom"),
("M556","Graphics","Full men's finish range","Type-led posters: one giant word / finish chart black-silver-gold / size guide S M L as a technical drawing"),
("M557","Frame film","2x duo, silver","One calm take per ad, logo only. Dark shirt and grey coast footage, no scene used before"),
("M558","AI film","Signet ring","3D ring in slow rotation: dark stone / brushed steel / shallow water"),
("M559","AI image","3x stack, black","Architecture world: raw concrete, hard shadow, one wrist"),
("M560","IM8","2x duo, silver","Us vs ordinary bracelet table / one-question headline / stat headline"),
("M561","Real photo","2x duo, silver","Full-bleed macro photo, logo and three words at most"),
("M562","Frame film","3x stack, gold","Hands at work: sleeves, watch off, keys. Two or three scenes"),
("M563","Graphics","3x stack, exploded","Product laid out as an exploded drawing / grid of parts / specification sheet"),
("M564","Reviews","3x stack, black","Real Trustpilot quotes, one quote per ad, three layouts"),
("M565","AI image","Minimal ring + cuff","Still life: folded black wool, glass, slate. No people"),
("M566","IM8","3x stack, gold","What's in the set line-up / three steps to wear it / round badge over photo"),
("M567","AI film","3x stack, silver","The three pieces fall and settle in slow motion, studio white"),
("M568","Carousel","Men's range","Build your stack: one piece per card, last card shows all three"),
("M569","Frame film","3x stack, black","Silhouette and hard light, metal is the only bright thing"),
("W509","AI image","3x stack, gold","Three worlds: silk in morning light / glass and water / pale stone sculpture"),
("W510","Real photo","3x stack, black","Editorial magazine pages: cover / one-line caption / two-photo spread"),
("W511","AI film","2x duo, gold","Macro film of the chains moving over skin-toned silk, logo only"),
("W512","IM8","2x duo, gold","Highlighted headline / tick list beside hand / before and after styling"),
("W513","Frame film","3x stack, gold","Warm window light, hair and collarbone, chin down crop"),
("W514","Graphics","2x duo, all finishes","Colour-field posters: one finish per ad, product cut-out at huge scale"),
("W515","AI image","3x stack, silver","Ice-pale world: frosted glass, mist, chrome"),
("W516","Real photo","2x duo, gold","Contact sheet / torn paper collage / single polaroid"),
("W517","Frame film","2x duo, black","Night mood: black dress, low light, metal shining"),
("W518","Graphics","3x stack, gold","Editorial glossary: the word, its definition, the product"),
("W519","Reviews","3x stack, gold","Real Trustpilot quotes set as letter, message and headline"),
("W520","AI film","3x stack, black","Ink-dark water surface, pieces rise out of it"),
("W521","IM8","3x stack, silver","Ingredient-style material card / week calendar / big claim"),
("W522","Carousel","Women's range","One outfit, five finishes and stacks"),
("W523","Frame film","3x stack, silver","Two or three scenes, white linen and sea air, no foam"),
]
assert len(P)==30
json.dump([dict(zip(("batch","type","product","idea"),p)) for p in P],open("week1/plan.json","w"),indent=1)
md=["# Week 1, 2027: 30 batches, 90 ads","","Evergreen, no offer. 15 men, 15 women. First six to build: M555, M556, M557, W509, W510, W511.","","| Batch | Type | Product | C1 / C2 / C3 idea |","|---|---|---|---|"]+["| %s | %s | %s | %s |"%p for p in P]
open("week1/plan.md","w").write("\n".join(md)+"\n")
# clean canvas
c=json.load(open("canvas-local/canvas.json"))
b=c["boards"]; nb={}
for i,(k,n) in enumerate((("M554C1.dc.html","Main.dc.html"),("M554C2.dc.html",)*2,("M554C3.dc.html",)*2)):
    e=dict(b[k]); e.update(x=10900+i*1160,y=0); nb[n]=e
c["boards"]=nb; c["order"]=list(nb)
row=2600; n={}
first={"M555","M556","M557","W509","W510","W511"}
T=lambda s:"\n".join("%s · %s · %s"%(p[0],p[1],p[2]) for p in P if p[0][0]==s)
n["info"]={"x":-900,"y":0,"w":740,"text":"WEEK 1 · 30 BATCHES\n\n15 men, 15 women. Evergreen, no offer.\n\nFIRST SIX: M555, M556, M557, W509, W510, W511\n\nMEN\n"+T("M")+"\n\nWOMEN\n"+T("W")+"\n\nComment on an ad to change or approve it."}
for i,x in enumerate(("M555","M556","M557")): 
    p=[q for q in P if q[0]==x][0]; n[x.lower()]={"x":500,"y":i*row-300,"text":f"MEN · {x} · {p[1].upper()} · IN PROGRESS","kind":"title1","maxW":3400}
for i,x in enumerate(("W509","W510","W511")):
    p=[q for q in P if q[0]==x][0]; n[x.lower()]={"x":5700,"y":i*row-300,"text":f"WOMEN · {x} · {p[1].upper()} · IN PROGRESS","kind":"title1","maxW":3400}
n["m554"]={"x":10900,"y":-300,"text":"MEN · M554 · RINGS, 3D · FOR APPROVAL","kind":"title1","maxW":3400}
c["notes"]=n
import os,shutil,glob
shutil.copy("canvas-local/M554C1.dc.html","/tmp/m.html")
for f in glob.glob("canvas-local/*.html"):
    if os.path.basename(f) not in ("M554C2.dc.html","M554C3.dc.html"): os.remove(f)
shutil.move("/tmp/m.html","canvas-local/Main.dc.html")
json.dump(c,open("canvas-local/canvas.json","w"),ensure_ascii=False)
