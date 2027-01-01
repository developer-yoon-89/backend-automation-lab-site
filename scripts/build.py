#!/usr/bin/env python3
"""Render data/products.json into the marked regions of index.html.

python3 scripts/build.py          write index.html
python3 scripts/build.py --check  exit 1 if index.html is out of date
"""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://backendautomationlab.com/"


def esc(text):
    return html.escape(str(text), quote=True)


def price(p):
    return "$0+" if p["price"] == 0 else f"{'From ' if p.get('from') else ''}${p['price']}"


def action(p):
    return "View service" if p.get("service") else "Get it free" if p["price"] == 0 else "View product"


def card(p):
    includes = "".join(f"<li>{esc(i)}</li>" for i in p["includes"])
    name = esc(p["name"])
    return f"""<article class="card product">
<img src="covers/thumbs/{p['cover']}.webp" width="640" height="640" loading="lazy" alt="">
<span class="tag">{esc(p['tag'])}</span><h3>{name}</h3><p>{esc(p['summary'])}</p>
<ul class="includes">{includes}</ul>
<details><summary>Requirements and limits<span class="vh"> for {name}</span></summary><p><b>You need:</b> {esc(p['requires'])}</p><p><b>Good to know:</b> {esc(p['note'])}</p></details>
<div class="price"><div><strong>{price(p)}</strong><span>{esc(p['kind'])}</span></div><a class="btn buy" href="{esc(p['url'])}">{action(p)}<span class="vh">: {name}</span></a></div>
</article>"""


def products_html(data):
    out = []
    for g in data["groups"]:
        cards = "\n".join(card(p) for p in data["products"] if p["group"] == g["id"])
        out.append(f'<h3 class="group" id="{g["id"]}">{esc(g["title"])}</h3>\n<div class="grid">\n{cards}\n</div>')
    return "\n".join(out)


def json_ld(data):
    items = []
    for i, p in enumerate(data["products"], 1):
        offer = {"@type": "Offer", "url": p["url"], "priceCurrency": "USD"}
        if p.get("from"):
            offer["priceSpecification"] = {"@type": "PriceSpecification", "minPrice": p["price"], "priceCurrency": "USD"}
        else:
            offer.update(price=p["price"], availability="https://schema.org/InStock")
        item = {"@type": "Service" if p.get("service") else "Product", "name": p["name"], "description": p["summary"],
                "image": f"{SITE}covers/{p['cover']}.png", "url": p["url"], "offers": offer}
        item["provider" if p.get("service") else "brand"] = {
            "@type": "Organization" if p.get("service") else "Brand", "name": "Backend Automation Lab"}
        items.append({"@type": "ListItem", "position": i, "item": item})
    body = json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": "Backend Automation Lab products",
                       "itemListElement": items}, ensure_ascii=False, indent=1).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{body}\n</script>'


def render(page, data):
    for name, body in (("products", products_html(data)), ("json-ld", json_ld(data))):
        pattern = re.compile(f"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)", re.S)
        page, n = pattern.subn(lambda m: f"{m[1]}{body}\n{m[2]}", page)
        if n != 1:
            raise SystemExit(f"index.html needs exactly one {name} region, found {n}")
    return page


def main():
    data = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))
    path = ROOT / "index.html"
    old = path.read_text(encoding="utf-8")
    new = render(old, data)
    if "--check" in sys.argv[1:]:
        if new != old:
            raise SystemExit("index.html is out of date: run python3 scripts/build.py")
    else:
        path.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
