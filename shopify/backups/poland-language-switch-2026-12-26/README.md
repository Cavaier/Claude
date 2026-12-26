# cavaier.pl: backup before switching the default language to Polish (26 Dec 2026)

Taken before making Polish the default language on the Poland store (arkunf-h1).
Shopify deletes the Polish translations when the default language changes, so this is the restore copy.

- `pl_translations_cavaier_poland.json`: all Polish translations (products, collections, pages, menus, policies, options, emails, theme templates). Gaps are listed in `pl_translations_cavaier_poland_INCOMPLETE.json`.
- `en_base_*.json`, `en_base_options.json`: the English main content before it was replaced with Polish.
- `theme_pl/original/`: theme JSON files of "Cavaier · Poland · Live" before the change; `theme_pl/new/`: what was written.
- `browser/`: English packing slip and main email templates saved from the admin.
- `pl_privacy_rendered.html`: the Polish privacy policy as shown on cavaier.pl.
- `scripts/`: the scripts used to build, write and verify the changes.

Store text only: no keys, passwords or customer data.
