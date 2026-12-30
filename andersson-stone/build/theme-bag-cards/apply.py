"""Bag text in the visitor's language + ring "from" prices on cards. Edits the theme's current files in place.
Usage: python3 apply.py <theme id> <backup dir> [theme id to read the originals from]   (saves the old files first; refuses if the expected code isn't there)"""
import sys, os, re, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "price-sync"))
from sh import gql
T = "gid://shopify/OnlineStoreTheme/" + sys.argv[1]; BK = sys.argv[2]; os.makedirs(BK, exist_ok=True)
NEW = ["snippets/as-ring-from.liquid", "snippets/as-cart-ring.liquid"]
def read(names, tid=sys.argv[1]):
    r = gql('query($i:ID!,$n:[String!]){theme(id:$i){name role files(filenames:$n){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}}}}', {"i": "gid://shopify/OnlineStoreTheme/" + tid, "n": names})["data"]["theme"]
    print(r["name"], r["role"]); return {f["filename"]: f["body"]["content"] for f in r["files"]["nodes"]}
N = ["snippets/price.liquid", "snippets/cart-drawer.liquid", "sections/main-cart-items.liquid", "sections/cart-notification-product.liquid", "assets/as-ring.js"]
SRC = sys.argv[3] if len(sys.argv) > 3 else sys.argv[1]   # optional: theme to read the originals from (the live one)
F = read(N, SRC); assert set(F) == set(N)
for k, v in F.items(): open(os.path.join(BK, k.replace("/", "__")), "w").write(v)
def sub(s, a, b, n=1):
    assert s.count(a) == n, f"theme code differs ({s.count(a)} of {n}): {a[:80]!r} - nothing changed"
    return s.replace(a, b)
out = {k: open(os.path.join(H, k)).read() for k in NEW}

p = F[N[0]]
p = sub(p, "  assign available = target.available | default: false\n", """  # Rings: show the same "from" price as the ring's own page (setting + cheapest lab-grown diamond for its shape)
  capture as_from_add
    render 'as-ring-from', product: product
  endcapture
  assign as_from_add = as_from_add | strip | plus: 0
  if as_from_add > 0
    assign as_from_set = product.selected_or_first_available_variant.price
    assign price = as_from_set | plus: as_from_add
    if as_dec != '' and target == product
      assign price = price | divided_by: 100.0 | round | times: 100
    endif
    if compare_at_price > as_from_set
      assign compare_at_price = compare_at_price | plus: as_from_add
    else
      assign compare_at_price = nil
    endif
  endif
  assign available = target.available | default: false
""")
out[N[0]] = p

SET = """{%- liquid
  capture as_ring_t
    render 'as-cart-ring', item: item, part: 'title'
  endcapture
  assign as_ring_t = as_ring_t | strip
  assign as_line_url = item.url
  assign as_line_name = item.product.title
  if as_ring_t != blank
    capture as_line_url
      render 'as-cart-ring', item: item, part: 'url'
    endcapture
    assign as_line_url = as_line_url | strip
    assign as_line_name = as_ring_t
  endif
-%}
"""
def cart(s, link_old, link_new, dl, part):
    s = sub(s, link_old, SET + link_new)
    i = s.index(link_new); j = s.index(dl, i) + len(dl); e = s.index("</dl>", j)
    s = s[:j] + "\n{%- if as_ring_t != blank -%}{%- render 'as-cart-ring', item: item, part: '" + part + "' -%}{%- else -%}" + s[j:e] + "{%- endif -%}\n" + s[e:]
    # screen-reader texts of this line (quantity, remove) use the same name
    k = s.index(link_new) + len(link_new)
    return s[:k] + s[k:].replace("t: product: item.product.title", "t: product: as_line_name").replace("t: title: item.title", "t: title: as_line_name")
d = F[N[1]]; m = re.search(r'<a href="\{\{ item\.url \}\}" class="cart-item__name break">\s*\{\{- item\.product\.title \| escape -\}\}\s*</a>', d); assert m
d = cart(d, m.group(0), '<a href="{{ as_line_url }}" class="cart-item__name break">{% if as_ring_t != blank %}{{ as_ring_t }}{% else %}{{ item.product.title | escape }}{% endif %}</a>',
         '<dl class="flex items-center gap-2 uppercase flex-wrap">', "details_short")
out[N[1]] = d
c = cart(F[N[2]], '<a href="{{ item.url }}" class="cart-item__name break">{{ item.product.title | escape }}</a>',
         '<a href="{{ as_line_url }}" class="cart-item__name break">{% if as_ring_t != blank %}{{ as_ring_t }}{% else %}{{ item.product.title | escape }}{% endif %}</a>', "<dl>", "details")
out[N[2]] = c
q = cart(F[N[3]], '<h3 class="cart-notification-product__name card__heading">{{ item.product.title | escape }}</h3>',
         '<h3 class="cart-notification-product__name card__heading">{% if as_ring_t != blank %}{{ as_ring_t }}{% else %}{{ item.product.title | escape }}{% endif %}</h3>', "<dl>", "details")
out[N[3]] = q
out[N[4]] = sub(F[N[4]], "props[t.prop_region] = region; props[t.prop_size] = ringSize; props[t.prop_setting] = setting.title; props[t.prop_variant] = setting.variant; props[t.prop_diamond] = d.title;",
    """// shown at checkout and in the order email: the visitor's language. The English originals stay on the order as hidden properties
      props['_Setting'] = setting.handle; props['_Variant'] = setting.variant; props['_Diamond'] = d.title;
      props[t.prop_setting] = self.cfg.title; props[t.prop_variant] = self.metalLabel() + (st.shape ? ' / ' + shapeName(st.shape) : '');
      props[t.prop_diamond] = (d.nat ? t.detail_nat : t.detail_lab) + ', ' + num(d.ct.toFixed(2)) + ' ct' + (st.shape ? ' ' + shapeName(st.shape) : '');
      props[t.prop_size] = 'EU ' + size + ' · Ø ' + num(diaMm(size)) + ' mm';""")
for k in NEW + N:   # helpers first, then the files that use them
    r = gql('mutation($t:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$t,files:$f){upsertedThemeFiles{filename} userErrors{filename message}}}',
            {"t": T, "f": [{"filename": k, "body": {"type": "TEXT", "value": out[k]}}]})
    e = r["data"]["themeFilesUpsert"]; print(k, e["userErrors"] or "ok"); assert not e["userErrors"]
back = read(list(out)); print("read back identical:", all(back[k] == out[k] for k in out))
