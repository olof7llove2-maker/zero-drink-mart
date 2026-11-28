#!/usr/bin/env python3
"""r74 — 2026-11-29 토스 하루특가 3종 익일 가격 갱신 + 펩시 판매가 보정.

11/28 23:59에 끝난 r72 하루특가 3종의 11/29 아침 실제 판매가를
아버님(신승용, ssy7199@naver.com / 리암승용) 토스쇼핑 쉐어링크
링크 관리(sharelink.toss.im/links/manage)에서 확인한 값으로 반영한다.

확인 시각: 2026-11-29 08:35~08:55 (링크 관리 '판매가' 열 · 링크 상태 전부 '활성')
  상품                                     11/28 특가 → 11/29 판매가
1. 꼬기다 스틱 닭가슴살, 5종혼합, 100g, 30개   32,000 → 37,600원 (+5,600, +17.5%)  1팩 1,067 → 1,253원
2. 고기중독 매운 돼지갈비찜, 800g, 2개        12,900 → 15,500원 (+2,600, +20.2%)  100g 806 → 969원
3. 1++한우 투뿔 소한마리 모둠, 400g, 1세트    31,610 → 33,900원 (+2,290, +7.2%)   100g 7,903 → 8,475원
4. 펩시 제로 슈거 라임향, 355ml, 24개         14,880 → 14,869원 (-11)            100ml 175원 그대로
   (사이트에 적혀 있던 14,880원은 11/16 앱 확인값. 링크 관리 판매가는 14,869원)

세 상품 모두 링크 상태 '활성'이고 토스쇼핑 상품 페이지도 정상 판매 중(품절 표기 없음).
정가(99,000 / 47,000 / 69,900원)는 그대로 두고 할인율만 다시 계산했다(62 / 67 / 51%).
r74 판정 보정: 30일 최저보다 지금 값이 비싸면 정가 60% 이상 할인이어도 '🔥 역대 최저'로
올리지 않는다(grade.js applyDeepCut·verify_grade.py). 11/28 하루특가가 끝나 값이 오른
꼬기다·고기중독 갈비찜이 '역대 최저'로 표시되던 것을 막는다.

출력: data/products.json, data/price-history.json, js/products.js, index.html, sw.js
사용법: python3 scripts/r74_toss_3deal_next_day_20261129.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "products.json"
HIST = ROOT / "data" / "price-history.json"
JS = ROOT / "js" / "products.js"
INDEX = ROOT / "index.html"
SW = ROOT / "sw.js"

CHECKED = "2026-11-29 08:45"
CHECKED_LABEL = "11/29 08:45 토스쉐어링크 판매가 기준"
TS = "2026-11-29T08:45:00+09:00"
TODAY = "2026-11-29"
BUILD = "20261129r74"

UPDATES = [
    {
        "id": "toss-ggogida-stick-chicken-breast-100g-30",
        "price": 37600,
        "discountPct": 62,
        "per100g": 1253,
        "perValue": 1253.3,
        "unitPrice": "100g당 1,253원",
        "eachPrice": 1253,
        "unitEach": "1팩(100g)당 1,253원",
        "lowest30d": 32000,
        "priceHistoryDays": 2,
        "tip": "닭가슴살 스틱 30팩, 1팩(100g)당 1,253원",
        "note": (
            "아버님 토스 쉐어링크예요. 11/28 하루특가(32,000원)가 끝나 11/29 아침 판매가가 37,600원으로 올랐어요"
            "(+5,600원, +17.5%) — 1팩(100g)당 1,067원에서 1,253원이 됐어요. "
            "그래도 띠니 닭가슴살 간편식 중에서는 100g 단가가 가장 낮아요(잇메이트 소시지 1,690원·허닭 큐브 1,800원·"
            "맛있닭 스테이크 1,848원·하림 블랙페퍼 1,907원) — 원물 닭가슴살(750~985원)에 이어 두 번째로 싼 축이에요. "
            "5가지 맛(숯불데리야끼·갈릭·불갈비·블랙페퍼·소이갈릭)이 섞인 100g 낱팩이라 하나 뜯어 데우면 되고, "
            "평점 4.8·리뷰 208개·무료배송·내일 도착 예정이에요. 정가 99,000원 대비 62% 할인이에요. "
            "급하지 않으면 다음 하루특가를 기다리는 편이 싸요."
        ),
    },
    {
        "id": "toss-gogijungdok-maeun-dwaejigalbi-jjim-800g-2",
        "price": 15500,
        "discountPct": 67,
        "per100g": 969,
        "perValue": 968.8,
        "unitPrice": "100g당 969원",
        "eachPrice": 7750,
        "unitEach": "1팩(800g)당 7,750원",
        "lowest30d": 12900,
        "priceHistoryDays": 2,
        "reviewCount": 3437,
        "tip": "매운 돼지갈비찜 800g×2, 100g당 969원(양념·조리 완료)",
        "note": (
            "아버님 토스 쉐어링크예요. 11/28 하루특가(12,900원)가 끝나 11/29 아침 판매가가 15,500원으로 올랐어요"
            "(+2,600원, +20.2%) — 100g당 806원에서 969원, 한 팩(800g)에 7,750원이에요. "
            "정가 47,000원 대비 67% 할인이라 할인 폭은 여전히 크지만, 어제 특가보다는 비싸요. "
            "데워서 바로 먹는 매운 갈비찜이라 밥 한 공기랑 먹으면 한 끼 단백질 반찬이 되고, "
            "평점 4.2·리뷰 3,437개·기타냉장냉동요리 3위·내일 도착 예정이에요. "
            "양념·조리된 무게가 섞여 있어 삼겹살·목살 같은 원육 100g 단가와 1:1로 견주기는 무리예요 — "
            "원육 최저가는 파파네 통삼겹 100g당 941원이에요. 급하지 않으면 다음 하루특가를 기다리는 편이 싸요."
        ),
    },
    {
        "id": "toss-hanwoo-tupeul-sohanmari-moum-400g",
        "price": 33900,
        "discountPct": 51,
        "per100g": 8475,
        "perValue": 8475.0,
        "unitPrice": "100g당 8,475원",
        "eachPrice": 33900,
        "unitEach": "1세트(400g)당 33,900원",
        "lowest30d": 31610,
        "priceHistoryDays": 2,
        "reviewCount": 1479,
        "tip": "1++ 한우 등심·채끝 모둠 400g, 100g당 8,475원",
        "note": (
            "아버님 토스 쉐어링크예요. 11/28 하루특가(31,610원)가 끝나 11/29 아침 판매가가 33,900원으로 올랐어요"
            "(+2,290원, +7.2%) — 100g당 7,903원에서 8,475원이에요. "
            "등심·채끝·부채처럼 지방이 고르게 오른 1++ 등급 부위를 모둠으로 담은 400g 세트고, 정가 69,900원 대비 51% 할인이에요. "
            "띠니 소고기 중에서는 단가가 가장 높지만, 수입 부채살·우삼겹(100g당 1,575~3,817원)과는 등급이 다른 "
            "한우 구이용이라 데일리 식단보다는 주말 구이나 기념일에 맞아요. "
            "평점 4.4·리뷰 1,479개·한우혼합세트 5위이고, 12/1(화) 도착 예정이에요. "
            "급하지 않으면 다음 하루특가를 기다리는 편이 싸요."
        ),
    },
    {
        "id": "toss-pepsi-jero-syugeo-raimhyang-355ml-24gae",
        "price": 14869,
        "discountPct": 43,
        "per100ml": 175,
        "perValue": 174.5,
        "unitPrice": "100ml당 175원",
        "eachPrice": 620,
        "unitEach": "1캔당 620원",
        "lowest30d": 14869,
        "priceCheckedLabel": CHECKED_LABEL,
        "note": (
            "아버님 토스 쉐어링크예요. 11/29 아침 링크 관리 판매가로 14,869원을 확인했어요 — "
            "355ml 24캔에 1캔당 620원, 100ml당 175원이고 정가 26,200원 대비 43% 할인이에요. "
            "사이트에 적혀 있던 14,880원은 11/16에 앱에서 본 값이라 판매가 기준으로 바로잡았어요(11원 차이). "
            "띠니 제로 콜라 중에서는 100ml당 단가가 가장 낮아요(웰치스 192원·코카콜라 제로 190ml 276원). "
            "토스 앱 전용 상품이라 웹에서는 가격이 보이지 않아, 쉐어링크 판매가로 확인해요."
        ),
    },
]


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


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    by_id = {p["id"]: p for p in data["products"]}

    changed = []
    for upd in UPDATES:
        pid = upd["id"]
        p = by_id[pid]
        before = p["price"]
        p["price"] = upd["price"]
        p["discountPct"] = upd["discountPct"]
        if "per100g" in upd:
            p["per100g"] = upd["per100g"]
        if "per100ml" in upd:
            p["unitPricePer100ml"] = upd["per100ml"]
        p["perValue"] = upd["perValue"]
        p["unitPrice"] = upd["unitPrice"]
        p["eachPrice"] = upd["eachPrice"]
        p["unitEach"] = upd["unitEach"]
        p["lowest30d"] = upd["lowest30d"]
        p["priceHistoryDays"] = upd.get("priceHistoryDays", p.get("priceHistoryDays"))
        p["reviewCount"] = upd.get("reviewCount", p.get("reviewCount"))
        if "tip" in upd:
            p["tip"] = upd["tip"]
        p["note"] = upd["note"]
        p["priceCheckedAt"] = CHECKED
        p["priceCheckedLabel"] = upd.get("priceCheckedLabel", CHECKED_LABEL)
        changed.append((pid, before, p["price"]))

    data["site"]["updatedAt"] = TODAY
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # ── 가격 이력: 오늘 관측점 한 점 추가
    hist = json.loads(HIST.read_text(encoding="utf-8"))
    hprod = hist["products"]
    for pid, _, new_price in changed:
        entry = hprod[pid]
        series = entry["series"]
        if not any(s["date"] == TODAY for s in series):
            series.append({"date": TODAY, "price": new_price, "ts": TS, "src": "mart"})
        else:
            for s in series:
                if s["date"] == TODAY:
                    s["price"] = new_price
        entry["cardPrice"] = new_price
        entry["cardPriceCheckedAt"] = CHECKED
        entry["stats"] = recompute_stats(series)
        entry["lastObservedAt"] = TS
    HIST.write_text(json.dumps(hist, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # ── js/products.js 다시 만들기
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

    # ── 캐시 문자열 r74
    idx = INDEX.read_text(encoding="utf-8")
    idx = re.sub(r"20261128r73", BUILD, idx)
    INDEX.write_text(idx, encoding="utf-8")

    sw = SW.read_text(encoding="utf-8")
    sw = re.sub(r'const SW_BUILD = "[^"]+"', f'const SW_BUILD = "{BUILD}"', sw)
    SW.write_text(sw, encoding="utf-8")

    for pid, before, after in changed:
        p = by_id[pid]
        delta = after - before
        print(f"{pid}: {before:,} → {after:,}원 ({delta:+,}) · {p['discountPct']}% · {p['unitPrice']}")
    print("상품", len(data["products"]), "종 · updatedAt", data["site"]["updatedAt"], "· 캐시", BUILD)


if __name__ == "__main__":
    main()
