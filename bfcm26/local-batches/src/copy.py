import json
# ad: {scene: (align, x-margin, top, maxw, color)}; w=white d=dark; third scene gets the logo
Z={'W506C1':{1:('r',70,1270,640,'w'),2:('l',70,1340,680,'w'),3:('l',70,300,800,'w')},
'W506C2':{1:('r',70,1395,430,'w'),3:('r',70,1265,470,'w')},
'W506C3':{1:('l',70,1385,900,'d'),2:('r',60,1390,500,'d'),3:('l',70,1300,900,'d')},
'W507C1':{1:('l',55,560,380,'d'),3:('l',70,1320,900,'d')},
'W507C2':{1:('r',70,1430,470,'w'),2:('r',60,1130,430,'d'),3:('r',70,1240,560,'w')},
'W507C3':{1:('r',70,1330,560,'w'),3:('r',70,1340,470,'w')},
'W508C1':{1:('l',60,290,470,'d'),2:('l',60,310,480,'d'),3:('r',60,1285,480,'d')},
'W508C2':{1:('r',60,1180,440,'d'),3:('r',60,1290,370,'d')},
'W508C3':{1:('l',60,560,400,'d'),3:('l',70,1340,900,'d')},
'M551C1':{1:('l',60,330,430,'d'),3:('r',50,330,340,'d')},
'M551C2':{1:('r',45,330,360,'d'),3:('l',50,300,420,'d')},
'M551C3':{1:('r',60,560,400,'d'),3:('l',60,330,480,'d')},
'M552C1':{1:('l',60,290,520,'w'),2:('r',60,1190,560,'w'),3:('r',60,280,700,'w')},
'M552C2':{1:('r',90,300,600,'W'),3:('r',150,290,520,'W')},
'M552C3':{1:('r',60,1260,400,'w'),3:('l',60,290,760,'w')},
'M553C1':{1:('l',60,280,860,'w'),2:('l',60,290,440,'w'),3:('l',60,1330,305,'w')},
'M553C2':{1:('l',60,1395,640,'w'),2:('l',60,1340,600,'w'),3:('l',60,1350,560,'w')},
'M553C3':{1:('l',60,1310,900,'w'),2:('l',60,1330,800,'w'),3:('r',60,290,520,'d')}}
def B(s): return s.replace('|','<br>').replace('[','<b>').replace(']','</b>')
T={
'W506C1':dict(en=["You’ll forget|[you’re wearing it]","Shower, sleep, gym.|It stays on.","The gold stack"],sv=["Du glömmer|[att du har det på]","Dusch, sömn, gym.|Det sitter kvar.","Guldsetet"],nb=["Du glemmer|[at du har det på]","Dusj, søvn, trening.|Det sitter på.","Gullsettet"],pl=["Zapomnisz,|[że masz je na sobie]","Prysznic, sen, siłownia.|Zostają na ręce.","Złoty zestaw"],nl=["Je vergeet|[dat je ze draagt]","Douchen, slapen, sporten.|Ze blijven om.","De gouden set"]),
'W506C2':dict(en=["Gold you can|[shower in]",0,"Waterproof.|Sweat and heat|resistant."],sv=["Guld du kan|[duscha med]",0,"Tål vatten,|svett|och värme."],nb=["Gull du kan|[dusje med]",0,"Vanntett.|Tåler svette|og varme."],pl=["Złoty zestaw|[pod prysznic]",0,"Wodoodporny.|Odporny na pot|i ciepło."],nl=["Goud waarmee|je [kunt douchen]",0,"Waterdicht.|Bestand tegen|zweet en hitte."]),
'W506C3':dict(en=["One less thing|[to take off at night]","Sleep in it","On today.|On tomorrow."],sv=["En sak mindre|[att ta av i kväll]","Sov med|det på","På i dag.|På i morgon."],nb=["Én ting mindre|[å ta av i kveld]","Sov med|det på","På i dag.|På i morgen."],pl=["Jedna rzecz mniej|[do zdjęcia wieczorem]","Możesz|w nich spać","Dziś na ręce.|Jutro też."],nl=["Eén ding minder|[om ’s avonds af te doen]","Slaap er|gewoon mee","Vandaag om.|Morgen ook."]),
'W507C1':dict(en=["Three|bracelets.|[One|decision.]",0,"One flat cuff.|Two slim chains."],sv=["Tre|armband.|[Ett|beslut.]",0,"Ett platt armband.|Två smala kedjor."],nb=["Tre|armbånd.|[Ett|valg.]",0,"Ett flatt armbånd.|To smale kjeder."],pl=["Trzy|bransoletki.|[Jeden|wybór.]",0,"Płaska bransoletka.|Dwa delikatne łańcuszki."],nl=["Drie|armbanden.|[Eén|keuze.]",0,"Eén platte armband.|Twee fijne kettinkjes."]),
'W507C2':dict(en=["Dressed up","Dressed|[down]","The same three|bracelets"],sv=["Till fest","Till|[vardag]","Samma tre|armband"],nb=["Til fest","Til|[hverdags]","De samme tre|armbåndene"],pl=["Na wyjście","Na|[co dzień]","Te same trzy|bransoletki"],nl=["Voor een|feestje","Voor|[elke dag]","Dezelfde drie|armbanden"]),
'W507C3':dict(en=["The one you|reach for.|[Every morning.]",0,"Adjustable.|Case included."],sv=["Det du sträcker|dig efter.|[Varje morgon.]",0,"Justerbar.|Smyckeskrin ingår."],nb=["Det du strekker|deg etter.|[Hver morgen.]",0,"Justerbar.|Skrin inkludert."],pl=["Te, po które|sięgasz.|[Każdego ranka.]",0,"Regulowane.|Etui w zestawie."],nl=["De set|die je pakt.|[Elke ochtend.]",0,"Verstelbaar|in S, M en L."]),
'W508C1':dict(en=["Not gold.|Not silver.","[Black.]","Goes with|everything|you own"],sv=["Inte guld.|Inte silver.","[Svart.]","Passar till|allt du|redan har"],nb=["Ikke gull.|Ikke sølv.","[Svart.]","Passer til|alt du|allerede har"],pl=["Nie złoto.|Nie srebro.","[Czerń.]","Pasuje do|wszystkiego,|co już masz"],nl=["Geen goud.|Geen zilver.","[Zwart.]","Past bij|alles wat|je al hebt"]),
'W508C2':dict(en=["White linen.|[Black|jewelry.]",0,"Nothing|else needed"],sv=["Vitt lin.|[Svarta|smycken.]",0,"Mer behövs|inte"],nb=["Hvitt lin.|[Svarte|smykker.]",0,"Mer trenger|du ikke"],pl=["Biały len.|[Czarna|biżuteria.]",0,"Nic więcej|nie trzeba"],nl=["Wit linnen.|[Zwarte|sieraden.]",0,"Meer heb je|niet nodig"]),
'W508C3':dict(en=["Quiet|from afar",0,"[Detailed|up close]"],sv=["Diskret|på håll",0,"[Detaljerat|på nära håll]"],nb=["Diskret|på avstand",0,"[Detaljert|på nært hold]"],pl=["Z daleka|dyskretne",0,"[Z bliska|pełne detali]"],nl=["Van ver|ingetogen",0,"[Van dichtbij|vol detail]"]),
'M551C1':dict(en=["Go ahead.|[Get it wet.]",0,"Still on."],sv=["Kör på.|[Blöt ner det.]",0,"Sitter|kvar."],nb=["Bare kjør på.|[Det tåler vann.]",0,"Fortsatt|på."],pl=["Śmiało.|[Zamocz je.]",0,"Wciąż|na ręce."],nl=["Ga je gang.|[Maak ze nat.]",0,"Nog|steeds om."]),
'M551C2':dict(en=["Take it off|[before|you swim?]",0,"No need.|It’s waterproof."],sv=["Ta av det|[innan|du badar?]",0,"Behövs inte.|Det tål vatten."],nb=["Ta det av|[før|du bader?]",0,"Trengs ikke.|Det er vanntett."],pl=["Zdjąć je|[przed|pływaniem?]",0,"Nie trzeba.|Są wodoodporne."],nl=["Afdoen|[voor het|zwemmen?]",0,"Hoeft niet.|Ze zijn waterdicht."]),
'M551C3':dict(en=["Rain.|Gym.|[Shower.]",0,"Nothing|to take off"],sv=["Regn.|Gym.|[Dusch.]",0,"Inget|att ta av"],nb=["Regn.|Trening.|[Dusj.]",0,"Ingenting|å ta av"],pl=["Deszcz.|Siłownia.|[Prysznic.]",0,"Nie trzeba|ich zdejmować"],nl=["Regen.|Sporten.|[Douchen.]",0,"Niets om|af te doen"]),
'M552C1':dict(en=["Silver,|[without|the fuss]","Stainless steel.|Waterproof.","Put it on. Done."],sv=["Silver,|[utan|krångel]","Rostfritt stål.|Tål vatten.","Ta på det. Klart."],nb=["Sølv,|[uten|styr]","Rustfritt stål.|Vanntett.","Ta det på. Ferdig."],pl=["Srebrny|zestaw,|[zero zachodu]","Stal nierdzewna.|Wodoodporna.","Zakładasz. Gotowe."],nl=["Zilver,|[zonder|gedoe]","Roestvrij staal.|Waterdicht.","Omdoen. Klaar."]),
'M552C2':dict(en=["One wrist.|[One wave.]",0,"Made|for this"],sv=["En handled.|[En våg.]",0,"Gjort|för det här"],nb=["Ett håndledd.|[Én bølge.]",0,"Laget|for dette"],pl=["Jeden nadgarstek.|[Jedna fala.]",0,"Stworzone|do tego"],nl=["Eén pols.|[Eén golf.]",0,"Hiervoor|gemaakt"]),
'M552C3':dict(en=["No watch|[today?]",0,"Wear this|instead"],sv=["Ingen klocka|[i dag?]",0,"Ta det här|i stället"],nb=["Ingen klokke|[i dag?]",0,"Ta dette|i stedet"],pl=["Dziś bez|[zegarka?]",0,"Załóż je|zamiast niego"],nl=["Geen horloge|[vandaag?]",0,"Doe dan|deze om"]),
'M553C1':dict(en=["Never worn|[a bracelet?]","Start|with [black]","Slim.|Waterproof.|Adjustable."],sv=["Aldrig burit|[armband?]","Börja|med [svart]","Smalt.|Tål vatten.|Justerbart."],nb=["Aldri brukt|[armbånd?]","Start|med [svart]","Smalt.|Vanntett.|Justerbart."],pl=["Pierwsza|[bransoletka?]","Zacznij|od [czerni]","Smukłe.|Wodoodporne.|Regulowane."],nl=["Nog nooit een|[armband gedragen?]","Begin|met [zwart]","Slank.|Waterdicht.|Verstelbaar."]),
'M553C2':dict(en=["Sleeves rolled up.|[Now what?]","Three slim|bracelets","The black stack"],sv=["Uppkavlade ärmar.|[Och sen?]","Tre smala|armband","Det svarta setet"],nb=["Opprullede ermer.|[Og så?]","Tre smale|armbånd","Det svarte settet"],pl=["Rękawy podwinięte.|[Co dalej?]","Trzy smukłe|bransoletki","Czarny zestaw"],nl=["Mouwen opgerold.|[En nu?]","Drie slanke|armbanden","De zwarte set"]),
'M553C3':dict(en=["Nothing loud","[Just black]","316L|stainless steel"],sv=["Inget som skriker","[Bara svart]","Rostfritt|stål 316L"],nb=["Ikke noe som roper","[Bare svart]","316L|rustfritt stål"],pl=["Nic krzykliwego","[Po prostu czerń]","Stal nierdzewna|316L"],nl=["Niets opvallends","[Gewoon zwart]","316L|roestvrij staal"])}
o=[]
for a,L in T.items():
    assert set(L)=={'en','sv','nb','pl','nl'}
    for l,t in L.items():
        for i in(1,2,3):
            if t[i-1]: o.append(dict(f=f'{l}_{a}_{i}',t=B(t[i-1]),z=Z[a][i],logo=i==3,first=i==1))
            else: assert i not in Z[a]
json.dump(o,open('cards.json','w'),ensure_ascii=False);print(len(o))
