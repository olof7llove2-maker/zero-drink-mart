#!/usr/bin/env python3
"""2027-01-01 (금) 21:00 주 1회 띠니마트 핵심 상품 가격 최신화 (r82).

- 쿠팡 파트너스 Open API(상품검색)로 핵심 9종 재확인 + 공개 가격추적 사이트 2종 교차 확인
  - 확인 시각: 2027-01-01 21:03~21:20 KST
  - 매칭 규칙: 같은 productId + 같은 옵션(itemId/vendorItemId)만 채택
  - 공개 가격추적(로우차트·쿠알·꿀타임·굿Buy 등)으로만 확인한 2종은 그 사실을 note에 남긴다
- 변경 5종:
    meat-chicken-harim-jayeonsilrok-breast-400g   5,900 → 4,950 (-16.1%, 60일 최저가 갱신 · 푸시 대상)
    meat-beef-gomgom-au-buchaesal-gui-600g       23,890 → 22,890 (-4.2%)
    kokakolra-jero-190ml-30gae                   15,740 → 15,160 (-3.7%)
    narangd-cider-zero                           12,770 → 12,600 (-1.3%)
    deodanbaek-deuringkeu-choko-250ml-18gae      24,450 → 24,550 (+0.4%)
- 그대로 확인 4종(확인 시각만 갱신):
    meat-beef-gomgom-daepae-woosamgyup-1kg, seupeuraiteu-jero-saida-500ml-24gae,
    meat-chicken-harim-jayeonsilrok-breast-1kg-3, meat-chicken-harim-iff-breast-2kg
- 미확인 1종(손대지 않음): selrekseu-peuropit-milkeubanilla-250ml-18gae
    (API에서 같은 vendorItemId가 다른 productId 9846595954에 26,010원으로 보이고,
     공개 추적은 24,390~27,800원으로 갈려 확정하지 않음)
- dealEndsAt이 있는 상품 없음(0종) → 만료 정리 없음
- 정가(listPrice)는 새로 확인되지 않아 유지, 할인율만 다시 계산(r80과 같은 원칙)
- 사이트 updatedAt 2027-01-01 · 캐시 20270101r82

사용법: python3 scripts/update_prices_20270101_2100.py            (실제 반영)
        python3 scripts/update_prices_20270101_2100.py --dry-run  (파일 안 쓰고 출력만)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "products.json"
HIST = ROOT / "data" / "price-history.json"
JS = ROOT / "js" / "products.js"
INDEX = ROOT / "index.html"
SW = ROOT / "sw.js"

TODAY = "2027-01-01"
TS = "2027-01-01T21:10:00+09:00"
CHECKED = "2027-01-01 21:10"
API_LABEL = "1/1 밤 쿠팡 파트너스 Open API 검색 기준"
TRACK_LABEL = "1/1 밤 공개 가격추적(로우차트·쿠알·꿀타임) 확인"
OLD_BUILD = "20261225r81"
BUILD = "20270101r82"

# id: 새 판매가 (실제로 값이 바뀐 상품만)
CHANGED = {
    "meat-chicken-harim-jayeonsilrok-breast-400g": 4950,
    "meat-beef-gomgom-au-buchaesal-gui-600g": 22890,
    "kokakolra-jero-190ml-30gae": 15160,
    "narangd-cider-zero": 12600,
    "deodanbaek-deuringkeu-choko-250ml-18gae": 24550,
}

# 공개 가격추적으로만 확인한 상품(나머지는 Open API 옵션 일치)
TRACKER_ONLY = {
    "meat-beef-gomgom-au-buchaesal-gui-600g",
    "kokakolra-jero-190ml-30gae",
}

# 그대로 확인된 상품 (확인 시각만 갱신)
SAME = [
    "meat-beef-gomgom-daepae-woosamgyup-1kg",
    "seupeuraiteu-jero-saida-500ml-24gae",
    "meat-chicken-harim-jayeonsilrok-breast-1kg-3",
    "meat-chicken-harim-iff-breast-2kg",
]

# 미확인 — 손대지 않음
UNCONFIRMED = [
    "selrekseu-peuropit-milkeubanilla-250ml-18gae",
]

NOTES = {
    "meat-chicken-harim-jayeonsilrok-breast-400g": (
        "1/1 21시 쿠팡 파트너스 Open API·공개 가격추적(로우차트·쿠알·꿀타임·굿Buy) 확인 "
        "5,900→4,950원(-16.1%, 100g당 1,238원, 로켓프레시). 60일 관측 최저가 갱신. "
        "같은 페이지 다른 옵션 400g×2팩 9,900원(100g당 1,238원)."
    ),
    "meat-beef-gomgom-au-buchaesal-gui-600g": (
        "1/1 21시 공개 가격추적(로우차트·쿠알·굿Buy 등) 확인 23,890→22,890원(-4.2%, 100g당 3,815원). "
        "Open API 검색에 이 productId가 잡히지 않아 상품 페이지 직접 확인은 못 했어요."
    ),
    "kokakolra-jero-190ml-30gae": (
        "1/1 21시 로우차트·쿠알 등 공개 가격추적 확인 15,740→15,160원(-3.7%, 100ml당 266원). "
        "Open API 검색에 이 productId가 잡히지 않아 상품 페이지 직접 확인은 못 했어요."
    ),
    "narangd-cider-zero": (
        "1/1 21시 쿠팡 파트너스 Open API 확인 12,770→12,600원(-1.3%, 100ml당 168원)."
    ),
    "deodanbaek-deuringkeu-choko-250ml-18gae": (
        "1/1 21시 쿠팡 파트너스 Open API 확인 24,450→24,550원(+0.4%)."
    ),
    "meat-beef-gomgom-daepae-woosamgyup-1kg": "1/1 21시 쿠팡 파트너스 Open API 확인 16,490원 그대로.",
    "seupeuraiteu-jero-saida-500ml-24gae": "1/1 21시 쿠팡 파트너스 Open API 확인 16,050원 그대로.",
    "meat-chicken-harim-jayeonsilrok-breast-1kg-3": "1/1 21시 쿠팡 파트너스 Open API 확인 30,650원 그대로.",
    "meat-chicken-harim-iff-breast-2kg": "1/1 21시 쿠팡 파트너스 Open API 확인 22,200원 그대로.",
}


def measure_kind(p):
    if p.get("category") in ("shake", "breast", "tenderloin") or p.get("container") == "powder":
        return "per100g"
    if p.get("part") in ("zero", "protein"):
        return "per100ml"
    return "per100g"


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
        p["eachPrice"] = round(price / pack) if pack > 1 else price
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


def sync_derived(p):
    weight = p.get("weightG")
    if isinstance(weight, (int, float)) and weight > 0 and "price" in p:
        p["per100g"] = round(p["price"] / weight * 100)
    ue = p.get("unitEach")
    if not isinstance(ue, str) or "당" not in ue:
        return
    pack = p.get("packCount") or 1
    each = round(p["price"] / pack) if pack > 1 else p["price"]
    new = re.sub(r"당 [\d,]+원", f"당 {each:,}원", ue)
    if new != ue:
        p["unitEach"] = new


def recalc_protein20(p):
    kind = measure_kind(p)
    calc = None
    if kind == "per100g":
        g100 = p.get("proteinPer100g")
        per = p.get("perValue")
        if isinstance(g100, (int, float)) and g100 > 0 and isinstance(per, (int, float)):
            calc = round(per * 20 / g100)
    else:
        gb = p.get("protein_g_per_bottle")
        each = p.get("eachPrice")
        if isinstance(gb, (int, float)) and gb > 0 and isinstance(each, (int, float)):
            calc = round(each / gb * 20)
    if calc is None:
        return False
    changed = False
    for key in ("protein20", "pricePer20gProtein"):
        if key in p or p.get(key) is not None:
            if p.get(key) != calc:
                p[key] = calc
                changed = True
    return changed


def recompute_stats(series):
    prices = [s["price"] for s in series if isinstance(s.get("price"), (int, float))]
    dates = sorted({s["date"] for s in series})
    lo = min(series, key=lambda s: (s["price"], s["date"]))
    hi = max(series, key=lambda s: (s["price"], s["date"]))
    last = sorted(series, key=lambda s: (s["date"], s.get("ts", "")))[-1]
    return {
        "min": lo["price"], "minDate": lo["date"],
        "max": hi["price"], "maxDate": hi["date"],
        "avg": round(sum(prices) / len(prices)),
        "latest": last["price"], "latestDate": last["date"],
        "observations": len(prices), "days": len(dates),
    }


def add_note(p, text):
    note = (p.get("note") or "").strip()
    p["note"] = (note + " " if note else "") + text


def main():
    dry = "--dry-run" in sys.argv
    data = json.loads(DATA.read_text(encoding="utf-8"))
    by = {p["id"]: p for p in data["products"]}
    hist = json.loads(HIST.read_text(encoding="utf-8"))
    hprod = hist["products"]

    missing = [i for i in list(CHANGED) + SAME + UNCONFIRMED if i not in by]
    if missing:
        raise SystemExit(f"products.json에 없는 id: {missing}")

    changes = []
    for pid, price in CHANGED.items():
        p = by[pid]
        old = p["price"]
        recompute(p, price)
        sync_derived(p)
        if isinstance(p.get("lowest30d"), (int, float)):
            p["lowest30d"] = min(int(p["lowest30d"]), price)
        p["priceCheckedAt"] = CHECKED
        p["priceCheckedLabel"] = TRACK_LABEL if pid in TRACKER_ONLY else API_LABEL
        add_note(p, NOTES[pid])
        changes.append((pid, old, price))

    for pid in SAME:
        p = by[pid]
        p["priceCheckedAt"] = CHECKED
        p["priceCheckedLabel"] = API_LABEL
        sync_derived(p)
        add_note(p, NOTES[pid])

    n_p20 = 0
    for pid in list(CHANGED) + SAME:
        if recalc_protein20(by[pid]):
            n_p20 += 1

    for pid in list(CHANGED) + SAME:
        p = by[pid]
        entry = hprod.get(pid)
        if entry is None:
            continue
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
    hist["meta"]["note"] = (
        "r82(2027-01-01) — 주 1회 핵심 10종 확인: 변경 5종(자연실록 400g 5,900→4,950 최저가 갱신 포함) · "
        "그대로 4종 · 미확인 1종(셀렉스 밀크 바닐라)."
    )

    print(f"변경 {len(changes)}건 · 그대로 {len(SAME)}건 · 미확인 {len(UNCONFIRMED)}건 · 단백질20 재계산 {n_p20}종")
    for pid, old, new in changes:
        p = by[pid]
        pct = (new - old) / old * 100
        print(f"  {pid}: {old:,} -> {new:,}원 ({pct:+.1f}%, {p.get('discountPct')}%, {p.get('unitPrice')}, {p.get('unitEach')}, protein20={p.get('protein20')})")
    for pid in SAME:
        p = by[pid]
        print(f"  = {pid}: {p['price']:,}원 ({p.get('unitPrice')})")

    if dry:
        print(f"[dry-run] 파일을 쓰지 않았습니다. 상품 수 {len(data['products'])}종")
        return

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

    idx = INDEX.read_text(encoding="utf-8")
    if OLD_BUILD in idx:
        idx = idx.replace(OLD_BUILD, BUILD)
        INDEX.write_text(idx, encoding="utf-8")

    sw = SW.read_text(encoding="utf-8")
    sw = re.sub(r'const SW_BUILD = "[^"]+"', f'const SW_BUILD = "{BUILD}"', sw)
    SW.write_text(sw, encoding="utf-8")

    print(f"반영 완료 · 상품 {len(data['products'])}종 · updatedAt {data['site']['updatedAt']} · 캐시 {BUILD}")


if __name__ == "__main__":
    main()
