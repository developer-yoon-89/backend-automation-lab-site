# backend-automation-lab-site
Public product and policy pages for Backend Automation Lab.

## Editing products

Product names, prices, and descriptions live in `data/products.json`. After a change:

```sh
python3 scripts/build.py                 # rewrites the product cards and JSON-LD in index.html
python3 -m unittest discover -s tests
```

Edit the rest of `index.html` by hand. Anything between the `products` and `json-ld` markers is overwritten.

Prices must match the Gumroad and Contra listings. `checked` records the day they were last compared.
Each product needs `covers/<cover>.png` (1600 x 1600) and `covers/thumbs/<cover>.webp` (640 x 640).
