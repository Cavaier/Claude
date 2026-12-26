import json,sys
W=json.load(open('backup/pl_product_payloads_to_send.json'))
idx=[int(x) for x in sys.argv[1].split(',')]
d=W[idx[0]]['descriptionHtml']
assert all(W[i]['descriptionHtml']==d for i in idx)
args=['$d: String!']; body=[]; var={'d':d}
for n,i in enumerate(idx):
    p=W[i]; f=[f'id: $id{n}', 'descriptionHtml: $d']; var[f'id{n}']=p['id']; args.append(f'$id{n}: ID!')
    if 'title' in p: f.append(f'title: $t{n}'); var[f't{n}']=p['title']; args.append(f'$t{n}: String!')
    if 'productType' in p: f.append(f'productType: $pt{n}'); var[f'pt{n}']=p['productType']; args.append(f'$pt{n}: String!')
    if 'seo' in p:
        s=[]
        if 'title' in p['seo']: s.append(f'title: $st{n}'); var[f'st{n}']=p['seo']['title']; args.append(f'$st{n}: String!')
        if 'description' in p['seo']: s.append(f'description: $sd{n}'); var[f'sd{n}']=p['seo']['description']; args.append(f'$sd{n}: String!')
        f.append('seo: {'+', '.join(s)+'}')
    body.append(f'u{n}: productUpdate(product: {{{", ".join(f)}}}) {{ product {{ id }} userErrors {{ field message }} }}')
print('mutation('+', '.join(args)+') { '+' '.join(body)+' }')
print(json.dumps(var,ensure_ascii=False))
