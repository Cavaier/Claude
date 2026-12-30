import sys,json
sys.path.insert(0,'/home/user/Claude/andersson-stone/build/price-sync')
from sh import gql
T='gid://shopify/OnlineStoreTheme/216363368779';B='/home/user/Claude/andersson-stone/build/theme-hidden-price/'
t=gql('query($i:ID!){theme(id:$i){role processing files(filenames:["sections/main-product.liquid","snippets/meta-tags.liquid"]){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}}}}',{'i':T})['data']['theme'];print(t['role'],t['processing'],len(t['files']['nodes']))
assert t['role']=='UNPUBLISHED' and not t['processing']
L=json.load(open('/tmp/claude-0/s/216622483979/scratchpad/live.json'))
a='<script type="application/ld+json">\n      {{ product | structured_data }}\n    </script>'
m=L['sections/main-product.liquid'];assert m.count(a)==1
m=m.replace(a,'<script type="application/ld+json">\n      {% if as_is_ring %}{% render \'as-ring-structured-data\', product: product %}{% else %}{{ product | structured_data }}{% endif %}\n    </script>')
g=L['snippets/meta-tags.liquid'];b='  <meta property="og:price:amount" content="{{ product.price | money_without_currency | strip_html }}">';assert g.count(b)==1
g=g.replace(b,'''  {%- liquid
    assign og_price = product.price
    assign og_type_product = product.type | downcase
    if og_type_product == 'setting'
      assign og_from = shop.metafields.andersson.ring_diamond_from.value[cart.currency.iso_code]
      assign og_variant = product.selected_or_first_available_variant
      for o in product.options
        assign on = o | downcase
        if on == 'shape'
          assign og_shape = og_variant.options[forloop.index0] | downcase
          if og_from[og_shape]
            assign og_price = og_variant.price | plus: og_from[og_shape]
          endif
        endif
      endfor
    endif
  -%}
  <meta property="og:price:amount" content="{{ og_price | money_without_currency | strip_html }}">''')
s=open(B+'snippets/as-ring-structured-data.liquid').read()
files={'snippets/as-ring-structured-data.liquid':s,'sections/main-product.liquid':m,'snippets/meta-tags.liquid':g}
for n in t['files']['nodes']:
    if '--force' not in sys.argv: assert n['body']['content']==L[n['filename']],n['filename']
print(gql('mutation($t:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$t,files:$f){upsertedThemeFiles{filename} userErrors{filename message}}}',{'t':T,'f':[{'filename':k,'body':{'type':'TEXT','value':v}} for k,v in files.items()]})['data'])
