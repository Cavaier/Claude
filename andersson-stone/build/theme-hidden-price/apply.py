"""Apply the hidden from-price change to a theme, editing the theme's current files in place.
Usage: python3 apply.py <theme id> <backup dir>   (saves the old files first; refuses if the expected code isn't there)"""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "price-sync"))
from sh import gql
T = "gid://shopify/OnlineStoreTheme/" + sys.argv[1]; BK = sys.argv[2]; os.makedirs(BK, exist_ok=True)
N = ["sections/main-product.liquid", "snippets/meta-tags.liquid"]
def read(names):
    r = gql('query($i:ID!,$n:[String!]){theme(id:$i){name role files(filenames:$n){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": T, "n": names})["data"]["theme"]
    print(r["name"], r["role"]); return {f["filename"]: f["body"]["content"] for f in r["files"]["nodes"]}
F = read(N)
for k, v in F.items(): open(os.path.join(BK, k.replace("/", "__")), "w").write(v)
a = '<script type="application/ld+json">\n      {{ product | structured_data }}\n    </script>'
b = '  <meta property="og:price:amount" content="{{ product.price | money_without_currency | strip_html }}">'
m, g = F[N[0]], F[N[1]]
assert m.count(a) == 1 and g.count(b) == 1 and "as_is_ring" in m, "theme code differs - nothing changed"
m = m.replace(a, '<script type="application/ld+json">\n      {% if as_is_ring %}{% render \'as-ring-structured-data\', product: product %}{% else %}{{ product | structured_data }}{% endif %}\n    </script>')
g = g.replace(b, open(os.path.join(H, "og-price.liquid")).read().rstrip("\n"))
new = {"snippets/as-ring-structured-data.liquid": open(os.path.join(H, "snippets/as-ring-structured-data.liquid")).read(), N[0]: m, N[1]: g}
for k in new:   # the new snippet first, then the files that use it
    r = gql('mutation($t:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$t,files:$f){upsertedThemeFiles{filename} userErrors{filename message}}}',
            {"t": T, "f": [{"filename": k, "body": {"type": "TEXT", "value": new[k]}}]})
    print(json.dumps(r.get("data") or r)); assert not r["data"]["themeFilesUpsert"]["userErrors"]
back = read(list(new)); print("read back identical:", all(back[k] == new[k] for k in new))
