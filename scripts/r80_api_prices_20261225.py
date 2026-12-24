#!/usr/bin/env python3
"""r80 — 2026-12-25 띠니 업데이트 한 번에 반영.

1) 쿠팡 파트너스 Open API(아버님 AF5520784, 아버님 명의 키) 상품검색으로 기존 쿠팡 69종 재확인
   - 확인 시각: 2026-12-25 00:20~00:45 KST
   - 매칭 규칙(추측 금지): 같은 productId이면서 그 상품의 '옵션 ID'가 우리 것과 같은 것만 채택
       · itemId 일치 45종 · vendorItemId 일치 5종 · ID 없이 productId+같은 가격 일치 3종
     → 확인 53종(변경 35 · 그대로 18) / 미확인 16종(손대지 않음)
   - 정가(listPrice)는 Open API 검색에 노출되지 않으므로 기존 정가를 유지하고 할인율만 다시 계산한다
     (r78·r79와 같은 원칙, 임의로 정가를 만들지 않음).
   - 단백질 20g당 가격(protein20·pricePer20gProtein)이 옛 가격 기준으로 남아 있던 확인 품목은
     현재 가격 기준으로 다시 계산한다(같은 카드에 1g당 값과 20g당 값이 어긋나지 않게).
   - r78·r79의 recompute가 무게 기준 묶음 상품의 eachPrice에 총액을 넣던 버그 정정
     (eachPrice = 가격 ÷ 팩 수; 해당 6종 중 확인 5종은 이번 recompute에서, 미확인인 닥터유 프로틴바 크런치 1종은 FIXES에서).
2) 신규 1종 추가(81종 → 82종): CJ제일제당 햇반 백미 210g×24개(로켓배송)
   - productId 9509930958 / itemId 1052228937 / vendorItemId 90950003988 — 11/17 상품 페이지 스냅샷
     (data/retort-candidates-20261117.json)과 같은 itemId로 같은 상품·같은 옵션(210g 24개) 확인.
   - 12/25 Open API 판매가 26,600원. 정가 32,890원·평점 5.0·리뷰 587,905는 11/17 스냅샷 값(그 날짜 기준으로 표기).
   - 제휴 단축 링크: 파트너스 Open API deeplink로 발급(link.coupang.com/a/jKodjICEN2).
   - 카테고리는 새 탭/칩을 만들지 않고 기존 part "rice"·category "friedrice"(고단백 볶음밥) 안에 넣는다.
3) 캐시 r80: sw.js SW_BUILD 20261225r80 · index.html ?v=20261225r80 · 상품 수 82종 · OG og-image-r80.png

사용법: python3 scripts/r80_api_prices_20261225.py            (실제 반영)
        python3 scripts/r80_api_prices_20261225.py --dry-run  (파일 안 쓰고 결과만 출력)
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

TODAY = "2026-12-25"
TS = "2026-12-25T00:50:00+09:00"
CHECKED = "2026-12-25 00:50"
CHECKED_LABEL = "12/25 새벽 쿠팡 파트너스 Open API 검색 기준"
BUILD = "20261225r80"
PRODUCT_COUNT = "82종"

# ── 값이 바뀐 상품 (id: 12/25 Open API 판매가) — itemId·vendorItemId로 같은 옵션 확인
CHANGED = {
    "haetaehtb-galbaesaida-jero-185ml-30gae": 10150,
    "seupeuraiteu-jero-saida-500ml-24gae": 16050,
    "narangd-cider-zero": 12770,
    "dongwon-minemine-gangtansan-500ml-40": 15900,
    "tamsa-saemmul-2l-12": 5990,
    "monster-ultra-355ml-24": 30030,
    "deodanbaek-deuringkeu-keopi-a-250ml-18gae": 24380,
    "deodanbaek-deuringkeu-ttalgi-250ml-18gae": 24170,
    "deodanbaek-deuringkeu-choko-250ml-18gae": 24450,
    "teikeupit-maekseu-gosohanmat-250ml-18gae": 24480,
    "deodanbaek-melron-250ml-18gae": 24440,
    "deodanbaek-40g-gohamryang-deuringkeu-deobeulchoko-350ml-20gae": 48080,
    "dakteoyu-peuro-40g-deuringkeu-choko-350ml-20gae": 49430,
    "deodanbaek-deuringkeu-dakeuchoko-330ml-12gae": 25650,
    "dakteoyu-peuro-40g-deuringkeu-ttalgi-350ml-20gae": 49520,
    "deodanbaek-deuringkeu-milkteu-250ml-18gae": 25900,
    "orion-dakteoyu-peuro-honhap-ttalgi-choko-banana-250ml-12gae": 25070,
    "selrekseu-peuropit-ttalgichoko-250ml-18gae": 26700,
    "deodanbaek-deuringkeu-minteuchoko-250ml-18gae": 25900,
    "selrekseu-peuropit-banana-250ml-18gae": 26680,
    "teikeupit-maekseu-ttalgimat-250ml-18gae": 24480,
    "matitdak-jumbo-friedrice-350g-12": 53960,
    "heodak-ganjanggyeran-gonjak-bokkeumbap-250g-12p": 29880,
    "yozm-greek-plain-450g": 12110,
    "hoodis-greek-plain-450g-3": 15100,
    "almondbreeze-unsweet-190ml-24": 15900,
    "meat-chicken-harim-jayeonsilrok-breast-400g": 5900,
    "meat-chicken-harim-jayeonsilrok-breast-1kg-3": 30650,
    "harim-blackpepper-100g-10": 20000,
    "matitdak-steak-100g-10": 19900,
    "itmate-sausage-100g-20": 33800,
    "ppaldak-blackpepper-100g-50": 60000,
    "au-hongdukke-slice-500g-2": 29000,
    "meat-pork-gomgom-daepae-samgyeop-1kg-2": 10000,
    "meat-pork-dodram-handon-samgyeopsal-1kg": 26970,
}

# ── 오늘 확인했고 값이 그대로인 상품 (같은 옵션 ID 또는 productId+같은 가격)
SAME = [
    "welchs-zero-applemango-355ml-24",
    "chojeongtansansu-190ml-30gae",
    "sparkle-sparkling-plain-500ml-40",
    "keulrup-aesabisoda-orijineol-tansaneumryo-500ml-12gae",
    "nyukeeo-olpeurotin-gosohanmat-245ml-24gae",
    "binggeure-deodanbaek-6jong-gihoek-250ml-18gae",
    "deodanbaek-deuringkeu-banana-250ml-18gae",
    "mitree-jaieoneteu-dakgaseomsal-bokkeumbap-300g-12gae",
    "heodak-gimchikonjak-bokkeumbap-250g-16gae",
    "meat-chicken-deobareundak-breast-2kg",
    "meat-chicken-harim-iff-breast-2kg",
    "meat-chicken-hangang-iqf-tenderloin-2kg",
    "meat-chicken-harim-tenderloin-350g",
    "meat-beef-gomgom-daepae-woosamgyup-1kg",
    "meat-beef-gomgom-au-chadolbak-i-500g-2",
    "gogeupjin-canada-moksal-1kg",
    "meat-pork-gomgom-muyeongol-daepae-1-5kg",
    "meat-pork-moamit-canada-moksal-1kg",
]

# ── 이번에 확인하지 못한 상품(토스 12종은 원래 이 목록에 없음·손대지 않음)
#   근거: Open API 상품검색에서 같은 productId(또는 같은 옵션 itemId/vendorItemId)를 찾지 못함
UNCONFIRMED = [
    "kokakolra-jero-190ml-30gae",                               # 검색 결과에 productId 없음
    "deodanbaek-deuringkeu-karamel-250ml-18gae",                # 검색 결과에 productId 없음
    "selrekseu-peuropit-milkeubanilla-250ml-18gae",             # productId는 나오나 우리 vendorItemId(86983543109) 옵션 없음
    "teikeupit-maekseu-4jong-honhap-250ml-12pae",               # 검색 결과에 productId 없음
    "selrekseu-peuropit-moka-chokolrit-250ml-18gae",            # 검색 결과에 productId 없음
    "haimyun-peurotin-baelreonseu-aektibeu-orijineol-250ml-18gae",  # productId는 나오나 우리 itemId(15078790606) 옵션 없음
    "teikeupit-maekseu-chokomat-peurotin-250ml-24gae",          # 검색 결과에 productId 없음
    "bsn-synta-6-2-27kg-choco",                                 # 검색 결과에 productId 없음(키워드 검색 시 무관 상품만)
    "optimum-gold-standard-whey-899g-choco",                    # 검색 결과에 productId 없음
    "kalobai-peopekteu-pawosweiku-beulrende-choko-1-8kg",       # 검색 결과에 productId 없음
    "dryou-proteinbar-crunch-560g",                             # 검색 결과에 productId 없음
    "post-proteinbar-mini-231g-2",                              # 검색 결과에 productId 없음
    "heodak-cube-5jong-100g-20",                                # 검색 결과에 productId 없음
    "meat-beef-au-buchaesal-steak-600g",                        # 검색 결과에 productId 없음
    "meat-beef-gomgom-au-buchaesal-gui-600g",                   # productId는 나오나 우리 옵션 ID가 아닌 다른 옵션(13,200원 등)만
    "gomgom-handon-apdari-1kg",                                 # productId는 나오나 우리 itemId(70512939979) 옵션 없음
]

# ── 신규 1종: CJ제일제당 햇반 백미 210g×24개 (로켓배송, 2026-12-25 Open API 검색·deeplink)
NEW_PRODUCTS = [
    {
        "id": "cj-haetban-baekmi-210g-24gae",
        "part": "rice",
        "category": "friedrice",
        "categoryId": "friedrice",
        "group": "고단백 볶음밥",
        "brand": "CJ제일제당",
        "name": "CJ제일제당 햇반 백미, 210g, 24개",
        "kind": "즉석밥 · 백미 210g",
        "flavor": "백미",
        "price": 26600,
        "listPrice": 32890,
        "discountPct": 19,
        "weightG": 5040,
        "packCount": 24,
        "eachLabel": "개",
        "measure": "per100g",
        "rating": 5.0,
        "reviewCount": 587905,
        "popularScore": 93.0,
        "proteinPer100g": 2.4,
        "kcalPer100g": 150.0,
        "proteinPerPackG": 5,
        "kcalPerPack": 315,
        "nutritionSource": "상품 이미지 라벨(햇반 백미 210g): 1개 315kcal · 나트륨 15mg · 탄수화물 70g · 당류 0g · 지방 1.5g · 단백질 5g",
        "proteinStatus": "5g",
        "proteinBasis": "1개(210g)",
        "proteinUnitLabel": "1개 단백질",
        "proteinPer100gSource": "5g ÷ 210g × 100 = 2.4g/100g",
        "storage": "실온",
        "platform": "coupang",
        "url": "https://www.coupang.com/vp/products/9509930958?itemId=1052228937&vendorItemId=90950003988",
        "affiliateUrl": "https://link.coupang.com/a/jKodjICEN2",
        "image": "images/cj-hatban-baekmi-210g-24gae.jpg",
        "tip": "CJ 햇반 백미 210g×24, 100g당 528원",
        "shipNote": "로켓배송",
        "per100g": 528,
        "perValue": 527.8,
        "unitPrice": "100g당 528원",
        "unitPricePer100g": 528,
        "eachPrice": 1108,
        "unitEach": "1개(210g)당 1,108원",
        "protein20": 4398,
        "pricePer20gProtein": 4398,
        "proteinPackStatus": "5g",
        "note": "12/25 쿠팡 파트너스 Open API 상품검색에서 처음 올린 상품이에요. CJ제일제당 햇반 백미밥 210g 24개입(5.04kg) 26,600원, 1개 1,108원·100g당 528원이에요. 로켓배송. 리뷰 587,905건·평점 5.0은 11/17 상품 페이지 스냅샷 기준이에요. 정가 32,890원도 그 11/17 확인 값이라 그 기준 19% 할인으로 적었어요(12/25 Open API 검색에는 판매가만 노출). 영양은 상품 라벨 기준 1개 315kcal·탄수화물 70g·단백질 5g. 밥 단독 식단템이라 단백질 20g당 가격은 참고용이에요.",
        "priceCheckedAt": CHECKED,
        "priceCheckedLabel": CHECKED_LABEL,
    },
]

# ── 가격과 무관한 파생값 정정 (미확인 1종: r78 recompute가 넣은 eachPrice 총액 버그)
FIXES = {
    "dryou-proteinbar-crunch-560g": {
        "eachPrice": 2000,          # 16,000 ÷ 8개
        "unitEach": "1개(70g)당 2,000원",
    },
}


def measure_kind(p):
    """js/app.js의 measureKind와 같은 규칙."""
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
        # r80 정정: 묶음 상품의 1팩당 가격은 총액이 아니라 가격 ÷ 팩 수 (r78·r79는 총액을 넣었음)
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


def insert_after_category(products, newp):
    """같은 분류 상품들 뒤에 넣어 파일 순서를 읽기 좋게 유지합니다."""
    last = -1
    for i, p in enumerate(products):
        if p.get("category") == newp["category"]:
            last = i
    if last >= 0:
        products.insert(last + 1, newp)
    else:
        products.append(newp)


def sync_derived(p):
    """카드 대표가가 바뀔 때 파생값(100g당·1팩·1병당)을 현재가에 맞춥니다."""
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
    """단백질 20g당 가격을 현재 가격 기준으로 다시 계산(App의 protein20Info와 같은 식)."""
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


def add_new_products(data, hist):
    by = {p["id"]: p for p in data["products"]}
    added = []
    for raw in NEW_PRODUCTS:
        if raw["id"] in by:
            continue
        p = dict(raw)
        p["priceHistoryDays"] = 1
        insert_after_category(data["products"], p)
        by[p["id"]] = p
        hist["products"][p["id"]] = {
            "id": p["id"],
            "name": p["name"],
            "platform": p["platform"],
            "cardPrice": p["price"],
            "cardPriceCheckedAt": CHECKED,
            "cardListPrice": p["listPrice"],
            "source": "mart",
            "status": "tracking-started",
            "statusDetail": "not-tracked",
            "series": [{"date": TODAY, "price": p["price"], "ts": TS, "src": "mart"}],
            "stats": recompute_stats([{"date": TODAY, "price": p["price"], "ts": TS, "src": "mart"}]),
            "lastObservedAt": TS,
        }
        added.append(p)
    return added


def rewrite_index(html):
    html = html.replace("81종", PRODUCT_COUNT)
    html = html.replace("20261214r79", BUILD)
    html = html.replace("og-image-r79.png", "og-image-r80.png")
    return html


def main():
    dry = "--dry-run" in sys.argv
    data = json.loads(DATA.read_text(encoding="utf-8"))
    by = {p["id"]: p for p in data["products"]}
    hist = json.loads(HIST.read_text(encoding="utf-8"))
    hprod = hist["products"]

    missing = [i for i in list(CHANGED) + SAME if i not in by]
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
        p["priceCheckedLabel"] = CHECKED_LABEL
        add_note(p, f"12/25 쿠팡 파트너스 Open API 확인 {old:,}→{price:,}원.")
        changes.append((pid, old, price))

    for pid in SAME:
        p = by[pid]
        p["priceCheckedAt"] = CHECKED
        p["priceCheckedLabel"] = CHECKED_LABEL
        sync_derived(p)
        add_note(p, f"12/25 쿠팡 파트너스 Open API 확인 {p['price']:,}원 그대로.")

    # 단백질 20g당 가격 재계산(확인 53종)
    n_p20 = 0
    for pid in list(CHANGED) + SAME:
        if recalc_protein20(by[pid]):
            n_p20 += 1

    for pid in list(CHANGED) + SAME:
        p = by[pid]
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

    # 미확인 1종의 파생값 정정(eachPrice 총액 버그) — 가격은 그대로
    for pid, fix in FIXES.items():
        p = by[pid]
        p.update(fix)
        recalc_protein20(p)

    added = add_new_products(data, hist)
    data["site"]["updatedAt"] = TODAY
    hist["meta"]["note"] = (
        "r80(2026-12-25) — 쿠팡 파트너스 Open API로 쿠팡 확인 53종 가격 재확인(변경 35·그대로 18), "
        "신규 1종(CJ제일제당 햇반 백미 210g×24) 추적 시작."
    )

    print(f"변경 {len(changes)}건 · 그대로 {len(SAME)}건 · 미확인 {len(UNCONFIRMED)}건 · 신규 {len(added)}종 · 단백질20 재계산 {n_p20}종")
    for pid, old, new in changes:
        p = by[pid]
        print(f"  {pid}: {old:,} -> {new:,}원 ({p.get('discountPct')}%, {p.get('unitPrice')}, {p.get('unitEach')})")
    for p in added:
        print(f"  + {p['id']}: {p['price']:,}원 ({p.get('unitPrice')}, {p.get('unitEach')})")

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

    idx = rewrite_index(INDEX.read_text(encoding="utf-8"))
    INDEX.write_text(idx, encoding="utf-8")

    sw = SW.read_text(encoding="utf-8")
    sw = re.sub(r'const SW_BUILD = "[^"]+"', f'const SW_BUILD = "{BUILD}"', sw)
    SW.write_text(sw, encoding="utf-8")

    print(f"반영 완료 · 상품 {len(data['products'])}종 · updatedAt {data['site']['updatedAt']} · 캐시 {BUILD}")


if __name__ == "__main__":
    main()
