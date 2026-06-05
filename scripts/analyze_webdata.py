"""Analyze CommerceML webdata for catalog stats."""
import json
import os
import re
import xml.etree.ElementTree as ET

NS = {"c": "urn:1C.ru:commerceml_2_1"}
BASE = os.path.join(os.path.dirname(__file__), "..", "webdata", "webdata")


def parse_catalog():
    import_tree = ET.parse(os.path.join(BASE, "import0_1.xml"))
    import_root = import_tree.getroot()

    props = {}
    for p in import_root.findall(".//c:Классификатор/c:Свойства/c:Свойство", NS):
        props[p.find("c:Ид", NS).text] = p.find("c:Наименование", NS).text.strip()

    products = []
    for t in import_root.findall(".//c:Каталог/c:Товары/c:Товар", NS):
        pid = t.find("c:Ид", NS).text
        sku = (t.find("c:Артикул", NS).text or "").strip()
        name = (t.find("c:Наименование", NS).text or "").strip()
        desc_el = t.find("c:Описание", NS)
        desc = (desc_el.text or "").strip() if desc_el is not None else ""
        brand_el = t.find("c:ТорговаяМарка", NS)
        brand = (brand_el.text or "").strip() if brand_el is not None else ""
        images = [img.text for img in t.findall("c:Картинка", NS) if img.text]
        attrs = {}
        for z in t.findall("c:ЗначенияСвойств/c:ЗначенияСвойства", NS):
            aid = z.find("c:Ид", NS).text
            val_el = z.find("c:Значение", NS)
            val = (val_el.text or "").strip() if val_el is not None else ""
            attrs[props.get(aid, aid)] = val
        products.append(
            {
                "id": pid,
                "sku": sku,
                "name": name,
                "description": desc,
                "brand": brand,
                "images": images,
                "attributes": attrs,
            }
        )

    offers_tree = ET.parse(os.path.join(BASE, "offers0_1.xml"))
    offers_root = offers_tree.getroot()

    warehouses = {}
    for w in offers_root.findall(".//c:Склады/c:Склад", NS):
        warehouses[w.find("c:Ид", NS).text] = w.find("c:Наименование", NS).text.strip()

    offers = {}
    for o in offers_root.findall(".//c:Предложения/c:Предложение", NS):
        pid = o.find("c:Ид", NS).text
        price_el = o.find("c:Цены/c:Цена/c:ЦенаЗаЕдиницу", NS)
        price = None
        if price_el is not None and price_el.text:
            price = float(price_el.text.replace(" ", "").replace("\xa0", ""))
        qty_el = o.find("c:Количество", NS)
        qty = int(float(qty_el.text)) if qty_el is not None and qty_el.text else 0
        stock_by_wh = {}
        for s in o.findall("c:Склад", NS):
            wh_id = s.get("ИдСклада")
            wh_qty = int(float(s.get("КоличествоНаСкладе", "0")))
            if wh_qty > 0:
                stock_by_wh[warehouses.get(wh_id, wh_id)] = wh_qty
        offers[pid] = {
            "price_rub": price,
            "quantity_total": qty,
            "stock_by_warehouse": stock_by_wh,
        }

    catalog = []
    for p in products:
        o = offers.get(p["id"], {})
        catalog.append({**p, **o})
    return catalog, warehouses


def main():
    catalog, warehouses = parse_catalog()

    found = missing = 0
    for p in catalog:
        for img in p["images"]:
            path = os.path.join(BASE, img.replace("/", os.sep))
            if os.path.exists(path):
                found += 1
            else:
                missing += 1

    prices = [x["price_rub"] for x in catalog if x.get("price_rub")]
    powers = []
    for p in catalog:
        pw = p["attributes"].get("Мощность (Вт)")
        if pw:
            try:
                powers.append(int(pw.replace("\xa0", "").replace(" ", "")))
            except ValueError:
                pass

    print("=== STATS ===")
    print("Products:", len(catalog))
    print("With description:", sum(1 for x in catalog if x["description"]))
    print("With image refs:", sum(1 for x in catalog if x["images"]))
    print("In stock:", sum(1 for x in catalog if x.get("quantity_total", 0) > 0))
    if prices:
        print("Price range RUB:", min(prices), "-", max(prices))
    print("Images on disk:", found, "missing:", missing)
    if powers:
        print("Power W:", min(powers), "-", max(powers))

    print("\n=== CATALOG ===")
    for i, p in enumerate(catalog, 1):
        print(
            f"{i}. {p['name'][:90]} | {p.get('price_rub')} RUB | "
            f"stock {p.get('quantity_total', 0)} | imgs {len(p['images'])}"
        )

    out = os.path.join(os.path.dirname(__file__), "..", "docs", "catalog_parsed.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"warehouses": warehouses, "products": catalog}, f, ensure_ascii=False, indent=2)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
