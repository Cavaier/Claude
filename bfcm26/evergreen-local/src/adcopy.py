# adcopy.py: writes copy-<lang>.md for the 12 ads (headline and description max 27 characters)
import json,os
H=[("W505C1 · W415 C2","her",""),("W505C2 · W431 C2","her","gold"),("W505C3 · W500 C1","her","gold"),("W505C4 · Black single take","her","black"),("W505C5 · Gold 3 scenes","her","gold"),("W505C6 · Gold single take","her","gold"),
("M550C1 · M470 C1","him","silver"),("M550C2 · M388 C2","him","black"),("M550C3 · M531 C2","him","black"),("M550C4 · Silver single take","him","silver"),("M550C5 · Black, navy shirt","him","black"),("M550C6 · Black, cuff","him","black")]
D={}
D['sv']=[("Svart, silver eller guld. Samma tre armband, din färg. Ett blankt armband och två smala kedjor i rostfritt stål 316L som tål vatten.","Välj din färg","Tål vatten. Justerbar."),
("Guld för varje dag, inte bara de speciella. Ett blankt, platt armband och två smala kedjor. De tål vatten, så de får sitta kvar.","Vardagsguld","Tre armband. Ett set."),
("På i morse. Kvar i kväll. Guldsetet tål vatten, svett och värme.","Ta aldrig av dem","Rostfritt stål 316L"),
("Lågmäld design.","Upptäck Cavaier","Minimalistiska smycken"),("Mindre, men varje dag.","Upptäck Cavaier","Minimalistiska smycken"),("De små sakerna som får sitta kvar.","Upptäck Cavaier","Minimalistiska smycken"),
("Dusch. Gym. Sömn. Behåll på. 3x Minimal armbandsstack i rostfritt stål 316L som tål vatten. Justerbar S/M/L.","Behåll på","Tål vatten. Justerbar."),
("Armband du aldrig behöver ta av. Tål dusch och svett, gjorda för att bäras varje dag.","Svarta armband, alltid på","Rostfritt stål 316L"),
("Gym, pool, dusch. Det svarta setet klarar alltihop. Tål vatten, svett och värme.","Satta på prov","Rostfritt stål 316L"),
("Lågmäld design.","Upptäck Cavaier","Minimalistiska smycken"),("Svarta smycken för dig som inte behöver synas mest.","Upptäck Cavaier","Minimalistiska smycken"),("Ett set. Varje dag.","Upptäck Cavaier","Minimalistiska smycken")]
D['nb']=[("Svart, sølv eller gull. De samme tre armbåndene, din farge. Et blankt armbånd og to smale kjeder i vanntett 316L rustfritt stål.","Velg din farge","Vanntett. Justerbar."),
("Gull for hver dag, ikke bare de spesielle. Et blankt, flatt armbånd og to smale kjeder. De er vanntette, så de får sitte på.","Hverdagsgull","Tre armbånd. Ett sett."),
("På i morges. Fortsatt på i kveld. Gullsettet er vanntett og tåler svette og varme.","Ta dem aldri av","316L rustfritt stål"),
("Dempet design.","Oppdag Cavaier","Minimalistiske smykker"),("Mindre, men hver dag.","Oppdag Cavaier","Minimalistiske smykker"),("De små tingene som får sitte på.","Oppdag Cavaier","Minimalistiske smykker"),
("Dusj. Trening. Søvn. Behold på. 3x Minimal stack-sett i vanntett 316L rustfritt stål. Justerbar S/M/L.","Behold på","Vanntett. Justerbar."),
("Armbånd du aldri trenger å ta av. Tåler dusj og svette, laget for å brukes hver dag.","Svarte armbånd, alltid på","316L rustfritt stål"),
("Trening, basseng, dusj. Det svarte settet tåler alt sammen. Vann, svette og varme.","Satt på prøve","316L rustfritt stål"),
("Dempet design.","Oppdag Cavaier","Minimalistiske smykker"),("Svarte smykker for deg som ikke trenger å synes mest.","Oppdag Cavaier","Minimalistiske smykker"),("Ett sett. Hver dag.","Oppdag Cavaier","Minimalistiske smykker")]
D['fi']=[("Musta, hopea tai kulta. Samat kolme rannekorua, sinun värisi. Kiiltävä rannekoru ja kaksi siroa ketjua vedenkestävää 316L-ruostumatonta terästä.","Valitse värisi","Vedenkestävä. Säädettävä."),
("Kultaa jokaiseen päivään, ei vain juhlaan. Kiiltävä, litteä rannekoru ja kaksi siroa ketjua. Vedenkestävät, joten ne voivat pysyä ranteessa.","Arjen kultaa","Kolme korua. Yksi setti."),
("Aamulla ranteeseen. Illalla yhä ranteessa. Kultainen setti kestää vettä, hikeä ja lämpöä.","Älä koskaan ota pois","316L-ruostumaton teräs"),
("Hillittyä muotoilua.","Tutustu Cavaieriin","Minimalistisia koruja"),("Vähemmän, mutta joka päivä.","Tutustu Cavaieriin","Minimalistisia koruja"),("Pienet asiat, jotka pysyvät ranteessa.","Tutustu Cavaieriin","Minimalistisia koruja"),
("Suihku. Sali. Uni. Pidä ranteessa. 3x Minimal Stack -setti vedenkestävää 316L-ruostumatonta terästä. Säädettävä S/M/L.","Pidä ranteessa","Vedenkestävä. Säädettävä."),
("Rannekorut, joita ei tarvitse ottaa pois. Kestävät suihkun ja hien, tehty jokapäiväiseen käyttöön.","Mustaa, aina ranteessa","316L-ruostumaton teräs"),
("Sali, allas, suihku. Musta setti kestää kaiken: veden, hien ja lämmön.","Kovassa testissä","316L-ruostumaton teräs"),
("Hillittyä muotoilua.","Tutustu Cavaieriin","Minimalistisia koruja"),("Mustia koruja sinulle, jonka ei tarvitse erottua.","Tutustu Cavaieriin","Minimalistisia koruja"),("Yksi setti. Joka päivä.","Tutustu Cavaieriin","Minimalistisia koruja")]
D['pl']=[("Czarny, srebrny lub złoty. Te same trzy bransoletki, Twój kolor. Gładka bransoletka i dwa delikatne łańcuszki z wodoodpornej stali nierdzewnej 316L.","Wybierz swój kolor","Wodoodporne. Regulowane."),
("Złoty blask na co dzień, nie tylko od święta. Gładka, płaska bransoletka i dwa delikatne łańcuszki. Wodoodporne, więc mogą zostać na ręce.","Złoty blask na co dzień","Trzy bransoletki. Zestaw."),
("Rano na nadgarstku. Wieczorem wciąż tam. Złoty zestaw jest odporny na wodę, pot i ciepło.","Nigdy ich nie zdejmuj","Stal nierdzewna 316L"),
("Dyskretny design.","Odkryj Cavaier","Minimalistyczna biżuteria"),("Mniej, ale na co dzień.","Odkryj Cavaier","Minimalistyczna biżuteria"),("Drobiazgi, których się nie zdejmuje.","Odkryj Cavaier","Minimalistyczna biżuteria"),
("Prysznic. Siłownia. Sen. Nie zdejmuj. 3x Minimalistyczne bransoletki z wodoodpornej stali nierdzewnej 316L, z regulowanym rozmiarem.","Nie zdejmuj","Wodoodporne. Regulowane."),
("Bransoletki, których nie musisz zdejmować. Odporne na prysznic i pot, stworzone do noszenia na co dzień.","Czarne, zawsze na ręce","Stal nierdzewna 316L"),
("Siłownia, basen, prysznic. Czarny zestaw zniesie wszystko: wodę, pot i ciepło.","Wystawiony na próbę","Stal nierdzewna 316L"),
("Dyskretny design.","Odkryj Cavaier","Minimalistyczna biżuteria"),("Czarna biżuteria dla tych, którzy nie muszą się wyróżniać.","Odkryj Cavaier","Minimalistyczna biżuteria"),("Jeden zestaw. Każdego dnia.","Odkryj Cavaier","Minimalistyczna biżuteria")]
D['nl']=[("Zwart, zilver of goud. Dezelfde drie armbanden, jouw kleur. Een gladde armband en twee fijne kettinkjes van waterdicht 316L roestvrij staal.","Kies jouw kleur","Waterdicht. Verstelbaar."),
("Goud voor elke dag, niet alleen de bijzondere. Een gladde, platte armband en twee fijne kettinkjes. Waterdicht, dus ze kunnen altijd om blijven.","Elke dag goud","Drie armbanden. Eén set."),
("’s Ochtends om. ’s Avonds nog steeds. De gouden set is bestand tegen water, zweet en hitte.","Doe ze nooit af","316L roestvrij staal"),
("Ingetogen design.","Ontdek Cavaier","Minimalistische sieraden"),("Minder, maar elke dag.","Ontdek Cavaier","Minimalistische sieraden"),("De kleine dingen die je omhoudt.","Ontdek Cavaier","Minimalistische sieraden"),
("Douchen. Sporten. Slapen. Gewoon omhouden. Drie minimalistische armbanden van waterdicht 316L roestvrij staal. Verstelbaar S/M/L.","Gewoon omhouden","Waterdicht. Verstelbaar."),
("Armbanden die je nooit hoeft af te doen. Bestand tegen douche en zweet, gemaakt om elke dag te dragen.","Zwart, en altijd om","316L roestvrij staal"),
("Sporten, zwemmen, douchen. De zwarte set kan overal tegen: water, zweet en hitte.","Op de proef gesteld","316L roestvrij staal"),
("Ingetogen design.","Ontdek Cavaier","Minimalistische sieraden"),("Zwarte sieraden voor wie niet hoeft op te vallen.","Ontdek Cavaier","Minimalistische sieraden"),("Eén set. Elke dag.","Ontdek Cavaier","Minimalistische sieraden")]
dom={'sv':['cavaier.se'],'nb':['cavaier.no'],'fi':['cavaier.fi'],'pl':['cavaier.pl'],'nl':['cavaier.nl','cavaier.be']}
os.makedirs('copy',exist_ok=True)
for l,rows in D.items():
    assert len(rows)==12
    o=[f'# Ad copy {l}','','Product link: '+' and '.join(f'`https://{d}/products/3x-minimal-stack-set-for-<her or him>`' for d in dom[l])+', on the colour variant shown.','','| Ad | Primary text | Headline | Description | Link |','|---|---|---|---|---|']
    for (n,g,c),(p,h,d) in zip(H,rows):
        for x in(h,d):
            if len(x)>27: print('LONG',l,len(x),x)
        o.append(f'| {n} | {p} | {h} | {d} | for-{g}{" ("+c+")" if c else ""} |')
    open(f'copy/{l}.md','w').write('\n'.join(o)+'\n')
