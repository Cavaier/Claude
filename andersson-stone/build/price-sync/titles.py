"""New ad titles and descriptions for the rings, used with the full "from" price (setting + cheapest lab diamond)."""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "feed"))
from langs import L
T = {
 "sv": lambda s, m, b: f"Förlovningsring med {s} labbodlad diamant, {m} – {b}",
 "en": lambda s, m, b: f"Engagement Ring with {s} Lab-Grown Diamond, {m} – {b}",
 "de": lambda s, m, b: f"Verlobungsring mit Labordiamant im {s}, {m} – {b}",
 "da": lambda s, m, b: f"Forlovelsesring med {s} laboratoriedyrket diamant, {m} – {b}",
 "fr": lambda s, m, b: f"Bague de fiançailles avec diamant de laboratoire {s}, {m} – {b}",
 "it": lambda s, m, b: f"Anello di fidanzamento con diamante creato in laboratorio {s}, {m} – {b}",
 "es": lambda s, m, b: f"Anillo de compromiso con diamante de laboratorio {s}, {m} – {b}",
 "nl": lambda s, m, b: f"Verlovingsring met {s} labgemaakte diamant, {m} – {b}",
}
D = {
 "sv": "Från-pris för ringen med den billigaste labbodlade mittdiamanten i vald form. På produktsidan väljer du själv diamant – labbodlad eller naturlig, med IGI- eller GIA-certifikat. ",
 "en": "From price for the ring with the lowest-priced lab-grown centre diamond in the chosen shape. You choose your own diamond on the product page – lab-grown or natural, with an IGI or GIA certificate. ",
 "de": "Ab-Preis für den Ring mit dem günstigsten Labordiamanten als Mittelstein in der gewählten Form. Ihren Diamanten wählen Sie auf der Produktseite – Labor- oder Naturdiamant, mit IGI- oder GIA-Zertifikat. ",
 "da": "Fra-pris for ringen med den billigste laboratoriedyrkede midterdiamant i den valgte form. Du vælger selv diamanten på produktsiden – laboratoriedyrket eller naturlig, med IGI- eller GIA-certifikat. ",
 "fr": "Prix de départ de la bague avec le diamant central de laboratoire le moins cher dans la forme choisie. Vous choisissez votre diamant sur la page produit – de laboratoire ou naturel, certifié IGI ou GIA. ",
 "it": "Prezzo di partenza dell'anello con il diamante centrale creato in laboratorio meno caro nella forma scelta. Il diamante si sceglie nella pagina prodotto – creato in laboratorio o naturale, con certificato IGI o GIA. ",
 "es": "Precio desde del anillo con el diamante central de laboratorio más económico en la forma elegida. Eliges tu diamante en la página del producto – de laboratorio o natural, con certificado IGI o GIA. ",
 "nl": "Vanafprijs voor de ring met de voordeligste labgemaakte middendiamant in de gekozen vorm. Je kiest je eigen diamant op de productpagina – labgemaakt of natuurlijk, met IGI- of GIA-certificaat. ",
}
def metal(l, m):
    if m == "950 Platinum": return l["plat"][0]
    k, c, _ = m.split(" "); return f"{k} {l['col'][c][0]}"
def base(lang, title, m, s):
    """Ring name out of the 18 Dec title: everything before ' <in> <metal>, <for> <shape>'."""
    l = L[lang]; tail = l["ring"]("\0", metal(l, m), l["sh"][s]).split("\0")[1].split(" – ")[0]
    if tail not in title: return None
    b = title.split(tail)[0]
    return b[:-len(l["engsuf"])] if b.endswith(l["engsuf"]) else b
def tidy(lang, b):
    if lang == "sv": b = b.replace(" förlovningsring", "")
    if lang == "en": b = b.replace(" Engagement Ring", "")
    if lang == "de": b = b.replace("Solitär-Verlobungsring", "Solitärring")
    return b[0].lower() + b[1:] if lang in ("sv", "da") and not b.startswith(("Emerald", "Trilogy", "Eternal", "Celestial", "Cascade")) else b
def title(lang, b, m, s):
    l = L[lang]; t = T[lang](l["sh"][s], metal(l, m), tidy(lang, b))
    return t if len(t) <= 150 else t.rsplit(" – ", 1)[0]   # Google's limit is 150 characters
def description(lang, old):
    o = L[lang]["rdesc"]; return (D[lang] + old[len(o):])[:5000] if old.startswith(o) else (old if old.startswith(D[lang]) else None)
