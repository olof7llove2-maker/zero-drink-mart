#!/usr/bin/env python3
"""r78 — 2026-12-06 오전 쿠팡 파트너스 상품검색에서 확인한 쿠팡 상품 43종 가격 반영.

- 확인 시각: 2026-12-06 09:20~09:45 (아버님 파트너스 계정 상품검색 목록 판매가)
- 바뀐 상품: price 갱신 + 단가·개당 가격·할인율 재계산
- 그대로인 상품: priceCheckedAt/라벨만 오늘로 갱신
- 정가(listPrice)는 파트너스 검색에 노출되지 않아, 카드 할인율(%)과 기존 정가가
  맞는 상품만 그대로 두고 계산된 할인율만 다시 맞춘다(임의로 정가를 만들지 않음).
- 가격 이력: 12/6 관측점 한 점 추가 · stats 재계산 · priceHistoryDays 갱신
- 출력: data/products.json, data/price-history.json, js/products.js
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "products.json"
HIST = ROOT / "data" / "price-history.json"
JS = ROOT / "js" / "products.js"

TODAY = "2026-12-06"
TS = "2026-12-06T09:45:00+09:00"
CHECKED = "2026-12-06 09:45"
CHECKED_LABEL = "12/6 오전(09:20~09:45) 쿠팡 파트너스 상품검색 기준"

# id: 새 판매가 (파트너스 상품검색 카드 판매가)
CHANGED = {
    "welchs-zero-applemango-355ml-24": 15900,
    "haetaehtb-galbaesaida-jero-185ml-30gae": 11140,
    "narangd-cider-zero": 12510,
    "chojeongtansansu-190ml-30gae": 11900,
    "monster-ultra-355ml-24": 30190,
    "deodanbaek-deuringkeu-choko-250ml-18gae": 24100,
    "deodanbaek-deuringkeu-keopi-a-250ml-18gae": 23930,
    "deodanbaek-deuringkeu-banana-250ml-18gae": 27900,
    "deodanbaek-deuringkeu-milkteu-250ml-18gae": 27900,
    "deodanbaek-deuringkeu-minteuchoko-250ml-18gae": 26580,
    "deodanbaek-40g-gohamryang-deuringkeu-deobeulchoko-350ml-20gae": 52350,
    "deodanbaek-deuringkeu-dakeuchoko-330ml-12gae": 27260,
    "selrekseu-peuropit-banana-250ml-18gae": 26140,
    "selrekseu-peuropit-milkeubanilla-250ml-18gae": 27700,
    "meat-beef-gomgom-daepae-woosamgyup-1kg": 16490,
    "meat-pork-gomgom-muyeongol-daepae-1-5kg": 15990,
    "meat-chicken-harim-jayeonsilrok-breast-400g": 6900,
    "meat-chicken-harim-iff-breast-2kg": 22200,
    "mitree-jaieoneteu-dakgaseomsal-bokkeumbap-300g-12gae": 39600,
    "matitdak-steak-100g-10": 19620,
    "yozm-greek-plain-450g": 13500,
    "almondbreeze-unsweet-190ml-24": 15770,
    "dryou-proteinbar-crunch-560g": 16000,
    "meat-pork-dodram-handon-samgyeopsal-1kg": 28210,
    "itmate-sausage-100g-20": 46400,
}

# 오늘 확인했고 값이 그대로인 상품
SAME = [
    "seupeuraiteu-jero-saida-500ml-24gae",
    "tamsa-saemmul-2l-12",
    "keulrup-aesabisoda-orijineol-tansaneumryo-500ml-12gae",
    "deodanbaek-deuringkeu-ttalgi-250ml-18gae",
    "deodanbaek-melron-250ml-18gae",
    "binggeure-deodanbaek-6jong-gihoek-250ml-18gae",
    "haimyun-peurotin-baelreonseu-aektibeu-orijineol-250ml-18gae",
    "dakteoyu-peuro-40g-deuringkeu-choko-350ml-20gae",
    "nyukeeo-olpeurotin-gosohanmat-245ml-24gae",
    "teikeupit-maekseu-chokomat-peurotin-250ml-24gae",
    "teikeupit-maekseu-ttalgimat-250ml-18gae",
    "selrekseu-peuropit-ttalgichoko-250ml-18gae",
    "heodak-gimchikonjak-bokkeumbap-250g-16gae",
    "heodak-cube-5jong-100g-20",
    "meat-pork-gomgom-daepae-samgyeop-1kg-2",
    "gogeupjin-canada-moksal-1kg",
    "meat-pork-moamit-canada-moksal-1kg",
    "meat-chicken-hangang-iqf-tenderloin-2kg",
]


def recompute(p, price):
    p["price"] = price
    vol = p.get("volumeMl")
    pack = p.get("packCount") or 1
    weight = p.get("weightG")
    measure = p.get("measure") or "per100ml"

    if weight and (measure == "per100g" or p.get("part") == "meat" or p.get("container") == "powder"):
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
    elif isinstance(lp, int):
        p["discountPct"] = 0


def recompute_stats(series):
    prices = [s["price"] for s in series if isinstance(s.get("price"), (int, float))]
    dates = sorted({s["date"] for s in series})
    lo = min(series, key=lambda s: (s["price"], s["date"]))
    hi = max(series, key=lambda s: (s["price"], s["date"]))
    last = sorted(series, key=lambda s: (s["date"], s.get("ts", "")))[-1]
    return {
        "min": lo["price"],
        "minDate": lo["date"],
        "max": hi["price"],
        "maxDate": hi["date"],
        "avg": round(sum(prices) / len(prices)),
        "latest": last["price"],
        "latestDate": last["date"],
        "observations": len(prices),
        "days": len(dates),
    }


def add_note(p, text):
    note = (p.get("note") or "").strip()
    p["note"] = (note + " " if note else "") + text


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    by = {p["id"]: p for p in data["products"]}
    hist = json.loads(HIST.read_text(encoding="utf-8"))
    hprod = hist["products"]

    changes = []
    for pid, price in CHANGED.items():
        p = by[pid]
        old = p["price"]
        recompute(p, price)
        if isinstance(p.get("lowest30d"), (int, float)):
            p["lowest30d"] = min(int(p["lowest30d"]), price)
        p["priceCheckedAt"] = CHECKED
        p["priceCheckedLabel"] = CHECKED_LABEL
        add_note(p, f"12/6 파트너스 확인 {old:,}→{price:,}원.")
        changes.append((pid, old, price))
        entry = hprod[pid]
        series = entry["series"]
        if not any(s["date"] == TODAY for s in series):
            series.append({"date": TODAY, "price": price, "ts": TS, "src": "mart"})
        else:
            for s in series:
                if s["date"] == TODAY:
                    s["price"] = price
        entry["cardPrice"] = price
        entry["cardPriceCheckedAt"] = CHECKED
        entry["stats"] = recompute_stats(series)
        entry["lastObservedAt"] = TS
        p["priceHistoryDays"] = entry["stats"]["days"]

    for pid in SAME:
        p = by[pid]
        p["priceCheckedAt"] = CHECKED
        p["priceCheckedLabel"] = CHECKED_LABEL
        add_note(p, f"12/6 파트너스 확인 {p['price']:,}원 그대로.")
        entry = hprod[pid]
        series = entry["series"]
        if not any(s["date"] == TODAY for s in series):
            series.append({"date": TODAY, "price": p["price"], "ts": TS, "src": "mart"})
        else:
            for s in series:
                if s["date"] == TODAY:
                    s["price"] = p["price"]
        entry["cardPrice"] = p["price"]
        entry["cardPriceCheckedAt"] = CHECKED
        entry["stats"] = recompute_stats(series)
        entry["lastObservedAt"] = TS
        p["priceHistoryDays"] = entry["stats"]["days"]

    data["site"]["updatedAt"] = TODAY
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    HIST.write_text(json.dumps(hist, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    text = JS.read_text(encoding="utf-8")
    header = text[: text.index("const SITE = ")]

    def block(name, value):
        return "const " + name + " = " + json.dumps(value, ensure_ascii=False, indent=2) + ";\n"

    js = header
    js += block("SITE", data["site"]) + "\n"
    js += block("CATEGORIES", data["categories"]) + "\n"
    js += block("PARTS", data["parts"]) + "\n"
    js += block("SORTS", data["sorts"]) + "\n"
    js += block("CONTAINERS", data["containers"]) + "\n"
    js += block("INGREDIENT_FILTERS", data["ingredientFilters"]) + "\n"
    js += block("PRODUCTS", data["products"])
    JS.write_text(js, encoding="utf-8")

    print(f"가격 변경 {len(changes)}건 · 그대로 {len(SAME)}건")
    for pid, old, new in changes:
        p = by[pid]
        print(f"  {pid}: {old:,} -> {new:,} ({p.get('discountPct')}% )")


if __name__ == "__main__":
    main()
