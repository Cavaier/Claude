Andersson Stone - complete product backup, 21 December 2026
127 products (all types, including the diamond app's ring and diamond products), 3,450 photos and videos,
all 8 languages.

WHAT'S IN IT
  products/<type>/<handle>/product.json   everything about one product: title, description, type, vendor, tags,
                                          SEO, category, template, options, every variant (price, compare-at price,
                                          SKU, barcode, tax, stock policy, stock levels, weight, cost, origin,
                                          HS code), product and variant metafields, collections, sales channels,
                                          photo/video order and alt text, and all translations (sv, da, nl, fr, de,
                                          it, es)
  products/<type>/<handle>/media/         the actual photo and video files, numbered in display order
  translations/                           translations of options, option values, metafields and alt texts
  index.json                              list of all products in this backup
  export_products.py                      makes a new backup
  restore_products.py                     puts products back

HOW TO PUT PRODUCTS BACK (Claude can do this for you; just say which products)
  Every product that has been deleted:     python3 restore_products.py <this folder> --missing
  One or more specific products:           python3 restore_products.py <this folder> <handle> <handle>
  Check first without changing anything:   add --dry-run
  It never overwrites a product that still exists. Tested 21 Dec 2026: a restored copy matched the original
  (texts, options, variants, prices, photos in order, variant photos, collections, metafields, translations).

Notes: a restored product gets a new Shopify ID. Old abandoned-checkout links won't find it, and the reviews app
may need to re-link its reviews. Orders are not affected (orders keep their own copy of what was bought).
