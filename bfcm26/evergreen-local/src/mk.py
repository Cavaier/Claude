# mk.py: writes one copy json per language (en.json is the master)
import json
def J(f,w415,w431,m470,w500,m531,m388,hs=None):
    d={"W415-C2":dict(f=f,l=w415[0],h=w415[1],p=w415[2],b=w415[3]),"W431-C2":dict(l=w431[0],h=w431[1],p=w431[2],b=w431[3]),
     "M470-C1":dict(s=m470[0],h=m470[1],p=m470[2],b=m470[3],t=m470[4:6]),"W500-C1":dict(hook=w500[0],l=w500[1],h=w500[2],s=w500[3:5]),
     "M531-C2":dict(l=m531[0],h1=m531[1],q=m531[2],a=m531[3],h2=m531[4]),"M388-C2":dict(a=m388[0],b=m388[1],c=m388[2],d=m388[3])}
    if hs: d["M470-C1"]["hs"]=hs
    return d
L={}
L['sv']=J(["Svart","Silver","Guld"],
 ["Ett set, tre armband","Välj din <b>färg.</b>","Svart, silver eller guld. Samma tre armband.","Hitta din färg"],
 ["För varje dag","Vardagsguld<br><b>som får sitta kvar</b>","Ett blankt, platt armband och två smala kedjor. De tål vatten, så du kan ha dem på dig jämt.","Se guldsetet →"],
 ["Ta av","Behåll på","Dusch, gym, sömn. 3x Minimal armbandsstack tål vatten.","Se armbanden","Rostfritt stål 316L","Justerbar S/M/L"],
 ["På i morse.<br><b>Kvar i kväll.</b>","Guldsetet","Ta aldrig<br><b>av dem</b>","Tål vatten","Tål svett och värme"],
 ["Det svarta setet","Satta på<br>prov","Klarar de<br>gym, pool<br>och dusch?","Alltihop.<br>De tål vatten,<br>svett och värme.","Alltid<br>på"],
 ["Svarta armband","du aldrig behöver ta av","Tål vatten","Justerbar storlek"],)
L['nb']=J(["Svart","Sølv","Gull"],
 ["Ett sett, tre armbånd","Velg din <b>farge.</b>","Svart, sølv eller gull. De samme tre armbåndene.","Finn din farge"],
 ["For hver dag","Hverdagsgull<br><b>som får sitte på</b>","Et blankt, flatt armbånd og to smale kjeder. De er vanntette, så du kan ha dem på hele tiden.","Se gullsettet →"],
 ["Ta av","Behold på","Dusj, trening, søvn. 3x Minimal stack-sett er vanntett.","Se settet","316L rustfritt stål","Justerbar S/M/L"],
 ["På i morges.<br><b>Fortsatt på<br>i kveld.</b>","Gullsettet","Ta dem<br><b>aldri av</b>","Vanntett","Tåler svette og varme"],
 ["Det svarte settet","Satt på<br>prøve","Tåler de<br>trening, basseng<br>og dusj?","Alt sammen.<br>De tåler vann,<br>svette og varme.","Alltid<br>på"],
 ["Svarte armbånd","du aldri trenger å ta av","Vanntette","Justerbar størrelse"])
L['fi']=J(["Musta","Hopea","Kulta"],
 ["Yksi setti, kolme rannekorua","Valitse <b>värisi.</b>","Musta, hopea tai kulta. Samat kolme rannekorua.","Löydä värisi"],
 ["Joka päivään","Arjen kultaa,<br><b>joka pysyy ranteessa</b>","Kiiltävä, litteä rannekoru ja kaksi siroa ketjua. Vedenkestävät, joten voit pitää ne aina ranteessa.","Katso kultainen setti →"],
 ["Ota pois","Pidä ranteessa","Suihku, sali, uni. 3x Minimal Stack -setti on vedenkestävä.","Katso setti","316L-ruostumaton teräs","Säädettävä S/M/L"],
 ["Aamulla<br>ranteeseen.<br><b>Illalla yhä<br>ranteessa.</b>","Kultainen setti","Älä koskaan<br><b>ota pois</b>","Vedenkestävä","Kestää hikeä ja lämpöä"],
 ["Musta setti","Kovassa<br>testissä","Kestääkö se<br>salin, altaan<br>ja suihkun?","Kaiken.<br>Se kestää vettä,<br>hikeä ja lämpöä.","Aina<br>ranteessa"],
 ["Mustat rannekorut,","joita ei tarvitse ottaa pois","Vedenkestävät","Säädettävä koko"],88)
L['pl']=J(["Czarny","Srebrny","Złoty"],
 ["Jeden zestaw, trzy bransoletki","Wybierz swój <b>kolor.</b>","Czarny, srebrny lub złoty. Te same trzy bransoletki.","Znajdź swój kolor"],
 ["Do noszenia zawsze","Złoty blask<br><b>na co dzień</b>","Gładka, płaska bransoletka i dwa delikatne łańcuszki. Wodoodporne, więc nie musisz ich zdejmować.","Zobacz złoty zestaw →"],
 ["Zdejmij","Nie zdejmuj","Prysznic, siłownia, sen. 3x Minimalistyczne bransoletki są wodoodporne.","Zobacz zestaw","Stal nierdzewna 316L","Regulowany rozmiar"],
 ["Rano na<br>nadgarstku.<br><b>Wieczorem<br>wciąż tam.</b>","Złoty zestaw","Nigdy ich<br><b>nie zdejmuj</b>","Wodoodporne","Odporne na pot i ciepło"],
 ["Czarny zestaw","Wystawiony<br>na próbę","Czy przetrwa<br>siłownię, basen<br>i prysznic?","Wszystko.<br>Odporny na wodę,<br>pot i ciepło.","Zawsze<br>na ręce"],
 ["Czarne bransoletki,","których nie musisz zdejmować","Wodoodporne","Regulowany rozmiar"],100)
L['nl']=J(["Zwart","Zilver","Goud"],
 ["Eén set, drie armbanden","Kies jouw <b>kleur.</b>","Zwart, zilver of goud. Dezelfde drie armbanden.","Vind jouw kleur"],
 ["Voor elke dag","Elke dag goud,<br><b>dag en nacht om</b>","Een gladde, platte armband en twee fijne kettinkjes. Waterdicht, dus je kunt ze altijd omhouden.","Bekijk de gouden set →"],
 ["Afdoen","Omhouden","Douchen, sporten, slapen. Drie armbanden, volledig waterdicht.","Bekijk de set","316L roestvrij staal","Verstelbaar S/M/L"],
 ["’s Ochtends om.<br><b>’s Avonds<br>nog steeds.</b>","De gouden set","Doe ze<br><b>nooit af</b>","Waterdicht","Bestand tegen zweet en hitte"],
 ["De zwarte set","Op de proef<br>gesteld","Kan hij tegen<br>sporten, zwemmen<br>en douchen?","Tegen alles.<br>Water, zweet<br>en hitte.","Altijd<br>om"],
 ["Zwarte armbanden","die je nooit hoeft af te doen","Waterdicht","Verstelbare maat"])
en=json.load(open('en.json'));en['M388-C2']=dict(a="Black jewelry",b="you never have to take off",c="Waterproof",d="Adjustable size");L['en']=en
for k,v in L.items(): json.dump(v,open(k+'.json','w'),ensure_ascii=False,indent=1)
