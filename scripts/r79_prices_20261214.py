#!/usr/bin/env python3
"""r79 — 2026-12-14 띠니 업데이트 한 번에 반영.

1) 쿠팡 확인 35종 판매가 최신화(변경 21·그대로 14) + 12/14 관측점·통계 재계산
   - 확인 시각: 2026-12-14 01:50~02:40, 아버님 쿠팡 파트너스(AF5520784) 상품검색 카드 판매가
     (코카콜라 제로만 상품 페이지)
   - 정가(listPrice)는 파트너스 검색에 노출되지 않으므로 기존 정가를 유지하고 할인율만 다시 계산한다
     (r78과 같은 원칙, 임의로 정가를 만들지 않음).
   - 나머지 쿠팡 30종·토스 12종은 이번에 확인하지 못해 손대지 않는다(근거 .tmpwork/pricecheck-20261214.tsv).
2) 신규 핫딜 4종 추가(77종 → 81종) + 실제 상품 이미지 연결
   - 뺀닭 블랙페퍼 닭가슴살 100g×50(57,500원, 정가 115,000원·50% — 상품 페이지에서 확인)
   - 스파클 스파클링 탄산수 플레인 500ml×40(15,470원)
   - 동원 미네마인 스파클링 고밀도 강탄산 500ml×40(15,800원 — 02:35 카드 재확인, 01:50 15,900원에서 100원 내림)
   - 곰곰 호주산 차돌박이(냉동) 500g×2(23,560원)
   - 스파클·동원·곰곰은 상품 페이지가 '사용권한이 제한된 페이지'로 정가를 확인하지 못해
     listPrice/discountPct를 비워 두고 할인율을 만들지 않는다(카드의 '카드 할인 %'는 정가 기준이 아님).
3) 화면 개선 — 첫 진입 1초 스플래시 제거, 판매처 문구 '쿠팡·토스' 정리, 상품 수 81종, 캐시 20261214r79

사용법: python3 scripts/r79_prices_20261214.py            (실제 반영)
        python3 scripts/r79_prices_20261214.py --dry-run  (파일 안 쓰고 결과만 출력)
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
MANIFEST = ROOT / "manifest.webmanifest"
APP = ROOT / "js" / "app.js"

TODAY = "2026-12-14"
TS = "2026-12-14T02:40:00+09:00"
CHECKED = "2026-12-14 02:40"
CHECKED_LABEL = "12/14 새벽(01:50~02:40) 쿠팡 파트너스 상품검색 기준"
BUILD = "20261214r79"
PRODUCT_COUNT = "81종"

# ── 값이 바뀐 상품 (id: 새 판매가)
CHANGED = {
    "welchs-zero-applemango-355ml-24": 16380,
    "deodanbaek-deuringkeu-choko-250ml-18gae": 24480,
    "deodanbaek-deuringkeu-ttalgi-250ml-18gae": 24260,
    "deodanbaek-deuringkeu-keopi-a-250ml-18gae": 24260,
    "deodanbaek-melron-250ml-18gae": 24360,
    "deodanbaek-deuringkeu-dakeuchoko-330ml-12gae": 27760,
    "deodanbaek-deuringkeu-banana-250ml-18gae": 25900,
    "deodanbaek-40g-gohamryang-deuringkeu-deobeulchoko-350ml-20gae": 52960,
    "selrekseu-peuropit-milkeubanilla-250ml-18gae": 27800,
    "selrekseu-peuropit-ttalgichoko-250ml-18gae": 26900,
    "selrekseu-peuropit-banana-250ml-18gae": 26900,
    "dakteoyu-peuro-40g-deuringkeu-choko-350ml-20gae": 49540,
    "orion-dakteoyu-peuro-honhap-ttalgi-choko-banana-250ml-12gae": 25130,
    "matitdak-jumbo-friedrice-350g-12": 65760,
    "meat-pork-gomgom-daepae-samgyeop-1kg-2": 10100,
    "meat-beef-gomgom-au-buchaesal-gui-600g": 23890,
    "meat-pork-dodram-handon-samgyeopsal-1kg": 28090,
    "yozm-greek-plain-450g": 14910,
    "seupeuraiteu-jero-saida-500ml-24gae": 16130,
    "monster-ultra-355ml-24": 30890,
    "harim-blackpepper-100g-10": 21030,
}

# ── 오늘 확인했고 값이 그대로인 상품
SAME = [
    "kokakolra-jero-190ml-30gae",              # 상품 페이지(JSON-LD) 15,740·정가 21,600
    "binggeure-deodanbaek-6jong-gihoek-250ml-18gae",
    "teikeupit-maekseu-ttalgimat-250ml-18gae",
    "heodak-gimchikonjak-bokkeumbap-250g-16gae",
    "mitree-jaieoneteu-dakgaseomsal-bokkeumbap-300g-12gae",
    "matitdak-steak-100g-10",
    "meat-pork-gomgom-muyeongol-daepae-1-5kg",
    "meat-beef-gomgom-daepae-woosamgyup-1kg",
    "gogeupjin-canada-moksal-1kg",
    "meat-pork-moamit-canada-moksal-1kg",
    "chojeongtansansu-190ml-30gae",
    "tamsa-saemmul-2l-12",
    "itmate-sausage-100g-20",                # 5종 혼합 100g×20 46,400원 그대로
    "heodak-cube-5jong-100g-20",             # 5종 혼합 100g×20 35,990원(12%) 그대로
]

# ── 이번에 확인하지 못한 상품(토스 12종 포함) — 손대지 않음. 근거는 .tmpwork/pricecheck-20261214.tsv
UNCONFIRMED = [
    "toss-pepsi-jero-syugeo-raimhyang-355ml-24gae", "toss-seupakeul-saengsu-murabel-2l-30gae",
    "toss-woongjin-aesabi-orijineol-500ml-24", "toss-ggogida-stick-chicken-breast-100g-30",
    "toss-hanwoo-tupeul-sohanmari-moum-400g", "toss-daepae-samgyeop-2kg",
    "toss-papane-tongsamgyeop-suyuk-1kg-2", "toss-gogijungdok-samgyeop-8mm-1kg",
    "toss-gogijungdok-hanip-samgyeop-500g-4", "toss-gogijungdok-maeun-dwaejigalbi-jjim-800g-2",
    "toss-neoldam-godanbaek-baekkop-baegel-10", "toss-benetin-plant-protein-isolate-choco-2kg",
    "haetaehtb-galbaesaida-jero-185ml-30gae", "narangd-cider-zero",
    "keulrup-aesabisoda-orijineol-tansaneumryo-500ml-12gae",
    "nyukeeo-olpeurotin-gosohanmat-245ml-24gae", "teikeupit-maekseu-gosohanmat-250ml-18gae",
    "deodanbaek-deuringkeu-karamel-250ml-18gae", "deodanbaek-deuringkeu-milkteu-250ml-18gae",
    "deodanbaek-deuringkeu-minteuchoko-250ml-18gae", "dakteoyu-peuro-40g-deuringkeu-ttalgi-350ml-20gae",
    "teikeupit-maekseu-4jong-honhap-250ml-12pae", "selrekseu-peuropit-moka-chokolrit-250ml-18gae",
    "haimyun-peurotin-baelreonseu-aektibeu-orijineol-250ml-18gae",
    "teikeupit-maekseu-chokomat-peurotin-250ml-24gae", "bsn-synta-6-2-27kg-choco",
    "optimum-gold-standard-whey-899g-choco", "kalobai-peopekteu-pawosweikeu-beulrende-choko-1-8kg",
    "heodak-ganjanggyeran-gonjak-bokkeumbap-250g-12p", "hoodis-greek-plain-450g-3",
    "dryou-proteinbar-crunch-560g", "post-proteinbar-mini-231g-2", "almondbreeze-unsweet-190ml-24",
    "meat-chicken-deobareundak-breast-2kg", "meat-chicken-harim-iff-breast-2kg",
    "meat-chicken-harim-jayeonsilrok-breast-400g", "meat-chicken-harim-jayeonsilrok-breast-1kg-3",
    "meat-chicken-hangang-iqf-tenderloin-2kg", "meat-chicken-harim-tenderloin-350g",
    "au-hongdukke-slice-500g-2", "meat-beef-au-buchaesal-steak-600g", "gomgom-handon-apdari-1kg",
]

NOTES = {
    "harim-blackpepper-100g-10": "12/14 파트너스 확인 19,070→21,030원(하림 닭가슴살 블랙페퍼 100g 10개).",
    "matitdak-jumbo-friedrice-350g-12": "12/14 파트너스 확인 53,960→65,760원(정가 67,800원·3% 할인 표기로 같은 상품 확인).",
    "yozm-greek-plain-450g": "12/14 파트너스 확인 13,500→14,910원.",
    "monster-ultra-355ml-24": "12/14 파트너스 확인 30,190→30,890원.",
    "orion-dakteoyu-peuro-honhap-ttalgi-choko-banana-250ml-12gae": "12/14 파트너스 확인 25,100→25,130원(카드 이름이 잘려 3종혼합 12개로 판단).",
    "meat-pork-dodram-handon-samgyeopsal-1kg": "12/14 파트너스 확인 28,210→28,090원(정가 38,000원·26% 일치).",
    "seupeuraiteu-jero-saida-500ml-24gae": "12/14 파트너스 확인 16,530→16,130원(정가 38,800원·58% 일치).",
    "meat-pork-gomgom-daepae-samgyeop-1kg-2": "12/14 파트너스 확인 9,900→10,100원(정가 16,990원·40% 일치).",
}

# ── 신규 4종 (2026-12-14 02:40 확인)
NEW_PRODUCTS = [
    {
        "id": "ppaldak-blackpepper-100g-50",
        "part": "chicken",
        "category": "chicken-meal",
        "categoryId": "chicken-meal",
        "group": "닭가슴살·안심",
        "brand": "뺀닭",
        "name": "뺀닭 블랙페퍼 닭가슴살, 100g, 50개",
        "kind": "닭가슴살 블랙페퍼 · 냉동 간편식",
        "flavor": "블랙페퍼",
        "price": 57500,
        "listPrice": 115000,
        "discountPct": 50,
        "weightG": 5000,
        "packCount": 50,
        "eachLabel": "팩",
        "measure": "per100g",
        "per100g": 1150,
        "perValue": 1150.0,
        "unitPrice": "100g당 1,150원",
        "unitPricePer100g": 1150,
        "eachPrice": 1150,
        "unitEach": "1팩(100g)당 1,150원",
        "proteinPer100g": 21.0,
        "proteinPerPackG": 21,
        "kcalPerPack": 145,
        "proteinStatus": "21g",
        "proteinBasis": "1팩(100g)",
        "nutritionSource": "구매 후기 여러 건이 같은 제품 라벨을 인용(1팩 100g 145kcal·단백질 21g·나트륨 250mg) — 상품 페이지 필수표기에는 영양성분이 없어 라벨 인용값",
        "storage": "냉동",
        "reviewCount": 3215,
        "popularScore": 94.55,
        "platform": "coupang",
        "url": "https://www.coupang.com/vp/products/9482806099?itemId=28235580949",
        "affiliateUrl": "https://link.coupang.com/a/jsd8kBU8s0",
        "image": "images/ppaldak-blackpepper-100g-50.jpg",
        "tip": "냉동 블랙페퍼 닭가슴살 100g×50, 100g당 1,150원",
        "shipNote": "무료배송(45,000원 이상) · 내일(12/15) 도착 예정 · 판매자 비즈 2023",
        "note": "12/14 파트너스 상품검색에서 처음 올린 상품이에요. 100g 50팩(5kg) 57,500원, 100g당 1,150원이에요. 상품 페이지 기준 정가 115,000원에서 50% 할인한 일반할인가이고(와우 쿠폰가는 38,500원·100g당 770원), 후기 3,215개·한 달 5,000명 이상 구매한 상품이에요. 띠니 닭가슴살 간편식 중 가장 낮던 꼬기다 스틱(토스, 100g당 1,653원)·잇메이트 소시지(1,690원)·허닭 큐브(1,800원)보다 100g당 30~36% 싸요. 다만 5kg 한 번에 5만 원대 결제라 냉동실 자리가 필요하고, 50팩 구성만 이 가격이에요(10팩 18,500원·20팩 31,000원).",
        "priceCheckedAt": CHECKED,
        "priceCheckedLabel": CHECKED_LABEL,
    },
    {
        "id": "sparkle-sparkling-plain-500ml-40",
        "part": "zero",
        "category": "sparkling",
        "categoryId": "sparkling",
        "group": "제로음료·생수",
        "brand": "스파클",
        "name": "스파클 스파클링 탄산수 플레인, 500ml, 40개",
        "kind": "탄산수",
        "flavor": "플레인",
        "price": 15470,
        "listPrice": None,
        "discountPct": None,
        "volumeMl": 500,
        "packCount": 40,
        "eachLabel": "병",
        "container": "pet-small",
        "measure": "per100ml",
        "perValue": 77.35,
        "unitPrice": "100ml당 77원",
        "unitPricePer100ml": 77,
        "eachPrice": 387,
        "unitEach": "1병당 387원",
        "caffeine": "none",
        "platform": "coupang",
        "url": "https://www.coupang.com/vp/products/8574818708?itemId=24847286616",
        "affiliateUrl": "https://link.coupang.com/a/jsd5jYnvUW",
        "image": "images/sparkle-sparkling-plain-500ml-40.jpg",
        "tip": "무향 탄산수 500ml×40, 100ml당 77원",
        "note": "12/14 파트너스 상품검색에서 처음 올린 상품이에요. 500ml 40병(20L) 15,470원, 100ml당 77원·1병 387원이에요. 띠니 탄산수 축은 초정탄산수 190ml 30개(100ml당 209원) 하나뿐이었는데, 이 상품은 100ml당 77원으로 63% 싸요. 같은 상품 20개(8,390원·100ml당 84원)보다 40개가 단가 우위예요. 정가(할인 전 가격)는 상품 페이지가 '사용권한이 제한된 페이지'로 열리지 않아 확인하지 못했고, 카드에 뜬 '카드 할인 48%'는 정가 기준이 아니라 할인율로 적지 않았어요.",
        "priceCheckedAt": CHECKED,
        "priceCheckedLabel": CHECKED_LABEL,
    },
    {
        "id": "dongwon-minemine-gangtansan-500ml-40",
        "part": "zero",
        "category": "sparkling",
        "categoryId": "sparkling",
        "group": "제로음료·생수",
        "brand": "동원",
        "name": "동원 미네마인 스파클링 고밀도 강탄산, 500ml, 40개",
        "kind": "탄산수 · 강탄산",
        "flavor": "플레인(강탄산)",
        "price": 15800,
        "listPrice": None,
        "discountPct": None,
        "volumeMl": 500,
        "packCount": 40,
        "eachLabel": "병",
        "container": "pet-small",
        "measure": "per100ml",
        "perValue": 79.0,
        "unitPrice": "100ml당 79원",
        "unitPricePer100ml": 79,
        "eachPrice": 395,
        "unitEach": "1병당 395원",
        "caffeine": "none",
        "platform": "coupang",
        "url": "https://www.coupang.com/vp/products/9456368773?itemId=28730375530",
        "affiliateUrl": "https://link.coupang.com/a/jsd6fQW2pg",
        "image": "images/dongwon-minemine-gangtansan-500ml-40.jpg",
        "tip": "강탄산 탄산수 500ml×40, 100ml당 79원",
        "note": "12/14 파트너스 상품검색에서 처음 올린 상품이에요. 500ml 40병(20L) 15,800원, 100ml당 79원·1병 395원이에요(01:50에 15,900원으로 봤는데 02:35 카드에서 100원 내린 값으로 다시 확인). 같은 40병 구성에서 스파클(15,470원·100ml당 77원)보다 330원 비싸지만 탄산이 센 '고밀도 강탄산'이라 탄산 강한 쪽을 원할 때 맞아요. 정가는 상품 페이지가 열리지 않아 확인하지 못해 할인율을 적지 않았어요(카드의 '카드 할인 78%'는 정가 기준이 아님).",
        "priceCheckedAt": CHECKED,
        "priceCheckedLabel": CHECKED_LABEL,
    },
    {
        "id": "meat-beef-gomgom-au-chadolbak-i-500g-2",
        "part": "meat",
        "category": "beef",
        "categoryId": "beef",
        "group": "소·돼지고기",
        "meatType": "소고기",
        "cut": "차돌박이",
        "cutGroup": "차돌박이(구이용)",
        "brand": "곰곰",
        "name": "곰곰 호주산 차돌박이 (냉동), 500g, 2개",
        "kind": "호주산 차돌박이 · 냉동 구이용",
        "price": 23560,
        "listPrice": None,
        "discountPct": None,
        "weightG": 1000,
        "packCount": 2,
        "eachLabel": "팩",
        "measure": "per100g",
        "per100g": 2356,
        "perValue": 2356.0,
        "unitPrice": "100g당 2,356원",
        "unitPricePer100g": 2356,
        "eachPrice": 11780,
        "unitEach": "1팩(500g)당 11,780원",
        "proteinPer100g": 17.4,
        "fatPer100g": 20.7,
        "nutritionBasis": "부위 기준 참고치",
        "nutritionNote": "제품 영양성분표가 없는 원물이라 국가표준식품성분표·USDA 부위 표준값 참고치예요",
        "nutritionLabel": "100g당 단백질 ~17.4g · 지방 ~20.7g (부위 기준)",
        "storage": "냉동",
        "platform": "coupang",
        "url": "https://www.coupang.com/vp/products/8519725414?itemId=24799272369",
        "affiliateUrl": "https://link.coupang.com/a/jsd2Ukhffo",
        "image": "images/meat-beef-gomgom-au-chadolbak-i-500g-2.jpg",
        "tip": "호주산 차돌박이 500g×2, 100g당 2,356원",
        "note": "12/14 파트너스 상품검색에서 처음 올린 상품이에요. 500g 두 팩(1kg) 23,560원, 100g당 2,356원·한 팩 11,780원이에요. 띠니 소 축은 대패 우삼겹(100g 1,649원)·호주산 부채살(3,982원)뿐이라 구이용 차돌박이가 비어 있었는데, 부채살보다 100g당 41% 싸고 1kg이라 두 끼 정도예요. 정가는 상품 페이지가 열리지 않아 확인하지 못해 할인율을 적지 않았어요(카드의 '카드 할인 59%'는 정가 기준이 아님). 냉동이라 해동 후 바로 구워야 해요.",
        "priceCheckedAt": CHECKED,
        "priceCheckedLabel": CHECKED_LABEL,
    },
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
        # 묶음 상품은 '1팩(100g)당 OOO원' 숫자도 같이 맞춥니다(이전 회차 숫자가 남아 있던 종 정정).
        pack_n = p.get("packCount") or 1
        if pack_n > 1 and isinstance(p.get("unitEach"), str):
            each = round(price / pack_n)
            p["unitEach"] = re.sub(r"당 [\d,]+원", f"당 {each:,}원", p["unitEach"])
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
    """카드 대표가가 바뀔 때 파생값(100g당·1팩·1병당)을 현재가에 맞춥니다.

    recompute()는 perValue·unitPricePer100g를 쓰지만, grade.js의 unitValueOf는
    먼저 per100g(옛 필드)를 보기 때문에 가격이 오른 뒤에도 옛 값이 남아 있었습니다.
    """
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


def strip_splash(html):
    """r53 첫 진입 스플래시(약 1초) + 인라인 스크립트를 지웁니다."""
    start_mark = "  <!-- r53 — 첫 진입 인트로(약 1초) -->"
    if start_mark not in html:
        return html
    start = html.index(start_mark)
    end = html.index("  </script>\n", start) + len("  </script>\n")
    # 뒤에 남는 빈 줄 하나까지 정리
    if html[end:end + 1] == "\n":
        end += 1
    return html[:start] + html[end:]


def rewrite_index(html):
    html = strip_splash(html)
    # 판매처 문구 정리 — 실제로 링크가 있는 곳은 쿠팡·토스뿐
    html = html.replace("쿠팡·네이버·톡딜·토스", "쿠팡·토스")
    html = html.replace("쿠팡·토스·네이버·톡딜", "쿠팡·토스")
    html = html.replace("쿠팡·토스·네이버·카톡 톡딜", "쿠팡·토스")
    html = html.replace(
        "토스쇼핑 쉐어링크·네이버 쇼핑 커넥트 활동으로도 수수료를 받을 수 있어요.",
        "토스쇼핑 쉐어링크 활동으로도 수수료를 받을 수 있어요.",
    )
    html = html.replace(
        "            <li><b>카톡 톡딜</b>은 기간 한정 특가라, 끝나면 일반 판매가로 돌아가요. 카드에 마감 시각을 함께 적어 드려요.</li>\n",
        "",
    )
    # 상품 수 81종
    html = html.replace("77종", PRODUCT_COUNT)
    # 캐시 버전·OG 이미지
    html = re.sub(r"20261206r78", BUILD, html)
    html = html.replace("og-image-r75.png", "og-image-r79.png")
    return html


def rewrite_app_js(text):
    text = text.replace(
        "쿠팡·토스·네이버·카톡 톡딜 최저가를 모아 비교하는 띠니예요. 직접 팔지 않고 원래 판매처로 연결해요.",
        "쿠팡·토스 최저가를 모아 비교하는 띠니예요. 직접 팔지 않고 원래 판매처로 연결해요.",
    )
    text = text.replace(
        '/* r55 — 카테고리 탭 \'판매처별 모아보기\' 칩 (재영 님: 카톡 톡딜은 빼고 쿠팡·토스·네이버 3개만) */\n'
        'const STORE_TILES = [\n'
        '  { id: "coupang", label: "쿠팡" },\n'
        '  { id: "toss", label: "토스" },\n'
        '  { id: "naver", label: "네이버" },\n'
        '];',
        '/* r55 — 카테고리 탭 \'판매처별 모아보기\' 칩 (r79: 실제로 상품이 있는 쿠팡·토스만) */\n'
        'const STORE_TILES = [\n'
        '  { id: "coupang", label: "쿠팡" },\n'
        '  { id: "toss", label: "토스" },\n'
        '];',
    )
    return text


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
        add_note(p, NOTES.get(pid, f"12/14 파트너스 확인 {old:,}→{price:,}원."))
        changes.append((pid, old, price))

    for pid in SAME:
        p = by[pid]
        p["priceCheckedAt"] = CHECKED
        p["priceCheckedLabel"] = CHECKED_LABEL
        sync_derived(p)
        add_note(p, f"12/14 파트너스 확인 {p['price']:,}원 그대로.")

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

    added = add_new_products(data, hist)
    data["site"]["updatedAt"] = TODAY
    hist["meta"]["note"] = (
        "r79(2026-12-14) — 신규 4종(뺀닭 블랙페퍼 닭가슴살·스파클·동원 미네마인·곰곰 차돌박이) 추적 시작, "
        "쿠팡 확인 35종 가격 재확인."
    )

    print(f"변경 {len(changes)}건 · 그대로 {len(SAME)}건 · 미확인 {len(UNCONFIRMED)}건 · 신규 {len(added)}종")
    for pid, old, new in changes:
        p = by[pid]
        print(f"  {pid}: {old:,} -> {new:,}원 ({p.get('discountPct')}%, {p.get('unitPrice')})")
    for p in added:
        print(f"  + {p['id']}: {p['price']:,}원 ({p.get('unitPrice')})")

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

    manifest = MANIFEST.read_text(encoding="utf-8")
    manifest = manifest.replace(
        "쿠팡·토스·네이버 최저가를 모아 비교하는 띠니", "쿠팡·토스 최저가를 모아 비교하는 띠니"
    )
    MANIFEST.write_text(manifest, encoding="utf-8")

    APP.write_text(rewrite_app_js(APP.read_text(encoding="utf-8")), encoding="utf-8")

    print(f"반영 완료 · 상품 {len(data['products'])}종 · updatedAt {data['site']['updatedAt']} · 캐시 {BUILD}")


if __name__ == "__main__":
    main()
