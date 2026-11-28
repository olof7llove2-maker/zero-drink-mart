#!/usr/bin/env python3
"""r73 — 2026-11-28 쿠팡 파트너스 상품검색에서 확인한 쿠팡 상품 가격 반영.

- 확인 시각: 2026-11-28 00:00~00:50 (아버님 파트너스 계정 상품검색 목록 판매가)
- 바뀐 상품: price 갱신 + 100ml/100g 단가·개당 가격 재계산 + 할인율 재계산
- 그대로인 상품: priceCheckedAt/라벨만 오늘로 갱신
- 출력: data/products.json, js/products.js
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "products.json"
JS = ROOT / "js" / "products.js"

CHECKED_AT = "2026-11-28 00:50"
CHECKED_LABEL = "11/28 새벽(00:00~00:50) 쿠팡 파트너스 상품검색 기준"

# id: 새 판매가
CHANGED = {
    "welchs-zero-applemango-355ml-24": 16380,
    "monster-ultra-355ml-24": 29970,
    "narangd-cider-zero": 11900,
    "chojeongtansansu-190ml-30gae": 10700,
    "deodanbaek-deuringkeu-choko-250ml-18gae": 24290,
    "deodanbaek-deuringkeu-ttalgi-250ml-18gae": 23750,
    "deodanbaek-deuringkeu-keopi-a-250ml-18gae": 23950,
    "deodanbaek-deuringkeu-banana-250ml-18gae": 25800,
    "deodanbaek-deuringkeu-minteuchoko-250ml-18gae": 26880,
    "deodanbaek-deuringkeu-milkteu-250ml-18gae": 24510,
    "deodanbaek-deuringkeu-dakeuchoko-330ml-12gae": 27050,
    "deodanbaek-40g-gohamryang-deuringkeu-deobeulchoko-350ml-20gae": 54430,
    "selrekseu-peuropit-banana-250ml-18gae": 25170,
    "selrekseu-peuropit-moka-chokolrit-250ml-18gae": 27800,
    "dakteoyu-peuro-40g-deuringkeu-choko-350ml-20gae": 49440,
    "dakteoyu-peuro-40g-deuringkeu-ttalgi-350ml-20gae": 49490,
    "yozm-greek-plain-450g": 14890,
    "harim-blackpepper-100g-10": 19070,
}

# 오늘 확인했고 값이 그대로인 상품
SAME = [
    "kokakolra-jero-190ml-30gae",
    "haetaehtb-galbaesaida-jero-185ml-30gae",
    "tamsa-saemmul-2l-12",
    "seupeuraiteu-jero-saida-500ml-24gae",
    "deodanbaek-melron-250ml-18gae",
    "binggeure-deodanbaek-6jong-gihoek-250ml-18gae",
    "haimyun-peurotin-baelreonseu-aektibeu-orijineol-250ml-18gae",
    "nyukeeo-olpeurotin-gosohanmat-245ml-24gae",
    "teikeupit-maekseu-ttalgimat-250ml-18gae",
    "orion-dakteoyu-peuro-honhap-ttalgi-choko-banana-250ml-12gae",
    "mitree-jaieoneteu-dakgaseomsal-bokkeumbap-300g-12gae",
    "almondbreeze-unsweet-190ml-24",
]

# 초정탄산수: 파트너스 표시가 10,700원·17% → 정가 12,900원으로 바로잡는다(기존 30,900원은 묶음 정가).
FIX_LIST_PRICE = {"chojeongtansansu-190ml-30gae": 12900}


def recompute(p, price):
    p["price"] = price
    vol = p.get("volumeMl")
    pack = p.get("packCount") or 1
    weight = p.get("weightG")
    measure = p.get("measure") or "per100ml"

    if p.get("weightG") and (measure == "per100g" or p.get("part") == "meat" or p.get("container") == "powder"):
        per = price / weight * 100
        p["perValue"] = round(per, 1)
        p["unitPrice"] = f"100g당 {round(per):,}원"
        p["unitPricePer100g"] = round(per)
        p["eachPrice"] = price
    elif vol:
        per = price / (vol * pack) * 100
        p["perValue"] = round(per, 1)
        p["unitPrice"] = f"100ml당 {round(per):,}원"
        p["unitPricePer100ml"] = round(per)
        each = round(price / pack)
        p["eachPrice"] = each
        label = p.get("eachLabel") or "개"
        p["unitEach"] = f"1{label}당 {each:,}원"

    lp = p.get("listPrice")
    if isinstance(lp, int) and lp > price:
        p["discountPct"] = round((1 - price / lp) * 100)
    elif isinstance(lp, int) and lp <= price:
        p["discountPct"] = 0


def main():
    doc = json.loads(DATA.read_text(encoding="utf-8"))
    by = {p["id"]: p for p in doc["products"]}
    changed = 0

    for pid, price in CHANGED.items():
        p = by[pid]
        old = p["price"]
        if pid in FIX_LIST_PRICE:
            p["listPrice"] = FIX_LIST_PRICE[pid]
        recompute(p, price)
        p["priceCheckedAt"] = CHECKED_AT
        p["priceCheckedLabel"] = CHECKED_LABEL
        note = (p.get("note") or "").strip()
        p["note"] = (note + " " if note else "") + f"11/28 파트너스 확인 {old:,}→{price:,}원."
        changed += 1

    for pid in SAME:
        p = by[pid]
        p["priceCheckedAt"] = CHECKED_AT
        p["priceCheckedLabel"] = CHECKED_LABEL
        note = (p.get("note") or "").strip()
        p["note"] = (note + " " if note else "") + f"11/28 파트너스 확인 {p['price']:,}원 그대로."

    DATA.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    text = JS.read_text(encoding="utf-8")
    head = text[: text.index("const PRODUCTS = ")]
    JS.write_text(
        head + "const PRODUCTS = " + json.dumps(doc["products"], ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    print(f"가격 변경 {changed}건 · 그대로 확인 {len(SAME)}건 반영")


if __name__ == "__main__":
    main()
