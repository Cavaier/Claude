#!/usr/bin/env python3
"""Rebuild the pl translation backup for cavaier_poland from saved query results."""
import json, os, re, glob, csv, datetime, sys

ROOT = "/root/.claude/projects/-home-user-Claude/"
OUT = "/tmp/claude-0/s/110193621553/scratchpad/backup/"
TYPES = {
 "Product":"PRODUCT","Collection":"COLLECTION","Page":"PAGE","Blog":"BLOG","Article":"ARTICLE",
 "Menu":"MENU","Link":"LINK","Shop":"SHOP","ShopPolicy":"SHOP_POLICY",
 "ProductOption":"PRODUCT_OPTION","ProductOptionValue":"PRODUCT_OPTION_VALUE",
 "Metafield":"METAFIELD","Metaobject":"METAOBJECT","OnlineStoreFilterSetting":"FILTER",
 "DeliveryMethodDefinition":"DELIVERY_METHOD_DEFINITION","PaymentGateway":"PAYMENT_GATEWAY",
 "PackingSlipTemplate":"PACKING_SLIP_TEMPLATE","EmailTemplate":"EMAIL_TEMPLATE",
 "MediaImage":"MEDIA_IMAGE","CollectionImage":"COLLECTION_IMAGE",
 "OnlineStoreTheme":"ONLINE_STORE_THEME","OnlineStoreThemeJsonTemplate":"ONLINE_STORE_THEME_JSON_TEMPLATE",
 "OnlineStoreThemeSectionGroup":"ONLINE_STORE_THEME_SECTION_GROUP",
 "OnlineStoreThemeSettingsDataSections":"ONLINE_STORE_THEME_SETTINGS_DATA_SECTIONS",
 "OnlineStoreThemeSettingsCategory":"ONLINE_STORE_THEME_SETTINGS_CATEGORY",
 "OnlineStoreThemeLocaleContent":"ONLINE_STORE_THEME_LOCALE_CONTENT",
 "OnlineStoreThemeAppEmbed":"ONLINE_STORE_THEME_APP_EMBED","SellingPlan":"SELLING_PLAN",
 "SellingPlanGroup":"SELLING_PLAN_GROUP",
}
def rtype(rid):
    m = re.match(r"gid://shopify/([A-Za-z]+)/", rid)
    return TYPES.get(m.group(1), "UNKNOWN:"+m.group(1)) if m else "UNKNOWN"

today = datetime.date.today()
texts = []        # (source, text)
saved_paths = set()

def collect(obj, src):
    if isinstance(obj, str):
        for p in re.findall(r"Full output saved to: (\S+\.txt)", obj):
            saved_paths.add(p)
        s = obj.strip()
        if s.startswith("{") and '"data"' in s and ('"nodes"' in s or "translatableResources" in s):
            texts.append((src, s))
    elif isinstance(obj, list):
        for x in obj: collect(x, src)
    elif isinstance(obj, dict):
        for v in obj.values(): collect(v, src)

for f in glob.glob(ROOT + "**/*.jsonl", recursive=True):
    if datetime.date.fromtimestamp(os.path.getmtime(f)) != today: continue
    with open(f, encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh):
            try: rec = json.loads(line)
            except Exception: continue
            msg = rec.get("message") or {}
            content = msg.get("content")
            if isinstance(content, list):
                for c in content:
                    if isinstance(c, dict) and c.get("type") == "tool_result":
                        collect(c.get("content"), f"{os.path.basename(f)}:{i}")
            if "toolUseResult" in rec:
                collect(rec["toolUseResult"], f"{os.path.basename(f)}:{i}:tur")

for p in glob.glob(ROOT + "**/tool-results/*.txt", recursive=True):
    if datetime.date.fromtimestamp(os.path.getmtime(p)) == today: saved_paths.add(p)
for p in sorted(saved_paths):
    try:
        s = open(p, encoding="utf-8").read()
        st = s.strip()
        if '"data"' in st and ("translatableResources" in st or '"nodes"' in st):
            texts.append((p, st))
    except Exception as e:
        print("cannot read", p, e)

best = {}   # rid -> (rank, node)
failed = []
partial = {}
seen = set()
for src, s in texts:
    if s in seen: continue
    seen.add(s)
    try:
        d = json.loads(s)
    except Exception as e:
        failed.append((src, len(s), str(e)[:80]))
        # salvage: resourceId + title value from truncated output (marked partial)
        rid = re.search(r'"resourceId":\s*"([^"]+)"', s)
        if rid:
            t = re.search(r'"key":\s*"title",\s*"value":\s*"((?:[^"\\]|\\.)*)"', s)
            partial[rid.group(1)] = {"source": src, "chars": len(s),
                                     "title": json.loads('"'+t.group(1)+'"') if t else None}
        continue
    data = d.get("data") if isinstance(d, dict) else None
    if not isinstance(data, dict): continue
    for v in data.values():
        if not isinstance(v, dict) or "nodes" not in v: continue
        for n in v["nodes"]:
            rid = n.get("resourceId")
            if not rid: continue
            tr = n.get("translations") or []
            valued = bool(tr) and all("value" in t for t in tr)
            keyonly = bool(tr) and not valued
            # rank: full fetch (has 'value' field or empty translations from a full query) beats key-only
            rank = (0 if keyonly else 1, len(tr))
            if rid not in best or rank > best[rid][0]:
                best[rid] = (rank, n)

out, incomplete = {}, {}
for rid, (rank, n) in best.items():
    t = rtype(rid)
    if rank[0] == 0:
        incomplete.setdefault(t, []).append({"resourceId": rid, "translation_keys": [x["key"] for x in n["translations"]]})
        continue
    out.setdefault(t, []).append({"resourceId": rid, "translations": [
        {"key": x["key"], "value": x.get("value"), "outdated": x.get("outdated")} for x in n.get("translations") or []]})
for t in out: out[t].sort(key=lambda r: r["resourceId"])
# truncated resources that never got a complete copy
for rid in list(partial):
    if rid in best and best[rid][0][0] == 1: partial.pop(rid)

with open(OUT + "pl_translations_cavaier_poland.json", "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
with open(OUT + "pl_translations_cavaier_poland_INCOMPLETE.json", "w", encoding="utf-8") as fh:
    json.dump({"note": "Resources NOT fully backed up. 'partial_truncated' = output cut off at 60k chars, only title salvaged. 'key_only' = only key inventory, no values.",
               "partial_truncated": partial, "key_only": incomplete}, fh, ensure_ascii=False, indent=1)
with open(OUT + "summary.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["type","resources","resources_with_>=1_translation","total_translation_strings"])
    for t in sorted(set(TYPES.values()) | set(out)):
        rs = out.get(t, [])
        w.writerow([t, len(rs), sum(1 for r in rs if r["translations"]), sum(len(r["translations"]) for r in rs)])
print("texts:", len(texts), "unique resources:", len(best))
print("parse failures:", len(failed))
for f in failed: print("  FAIL", f)
print("partial (truncated, not otherwise complete):", sorted(partial))
print("key-only (no valued copy):", {k: len(v) for k, v in incomplete.items()})
