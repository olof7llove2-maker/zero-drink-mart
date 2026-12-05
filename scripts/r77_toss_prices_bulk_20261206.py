#!/usr/bin/env python3
"""r77 — 2026-12-06 토스 쉐어링크 상품 10종 판매가 일괄 최신화.

아버님(신승용 / 리암승용) 토스쇼핑 쉐어링크 어드민 '링크 관리'
(`sharelink.toss.im/links/manage`)의 '판매가' 열을 2026-12-06 02:00~02:05에
읽어 확인한 값으로 맞춘다. 11월 말 하루특가가 끝난 뒤 12월 들어 오른 값이
사이트에 반영되지 않아 실제 판매가보다 싸게 표시되던 것을 바로잡는다.

확인 근거
- 판매가: 어드민 '링크 관리' 표 (12/6 02:05, 링크 상태 전부 '활성')
- 정가·할인율: 어드민 상품 상세와 같은 값임을 확인한 집계 사이트(딜바고)의
  정가 표기로 교차확인. 같은 방식으로 확인한 '고기중독 한입삼겹살'은
  어드민 상세(정가 59,000원·67%)와 값이 일치했다.
- 정가가 그대로인 상품은 판매가만 바꾸고 할인율을 다시 계산한다.

변경(10종) — 12/6 02:05 어드민 판매가
  널담 고단백 배꼽 베이글 10개            9,600 → 13,900 (50%)  1개 960 → 1,390원
  고기중독 삼겹살 8mm 1kg                12,990 → 13,800 (45%) 100g 1,299 → 1,380원
  웅진식품 애사비 오리지널 500ml×24       14,400 → 17,900 (38%) 100ml 120 → 149원
  파파네정육점 통삼겹살 1kg×2             18,810 → 19,800 (44%) 100g 941 → 990원
  고기중독 매운 돼지갈비찜 800g×2         15,500 → 17,900 (62%) 100g 969 → 1,119원
  1++한우 투뿔 소한마리 모둠 400g         33,900 → 39,900 (43%) 100g 8,475 → 9,975원
  꼬기다 스틱 닭가슴살 100g×30            37,600 → 49,600 (50%) 1팩 1,253 → 1,653원
  베네틴 플랜트 프로틴 2kg                24,800 → 29,900 (44%) 100g 1,240 → 1,495원
  펩시 제로 슈거 라임향 355ml×24          14,869 → 16,790 (36%) 1캔 620 → 700원
  (스파클 생수 2L×30은 15,980원 그대로 — 오늘 다시 확인한 값으로 확인 시각만 갱신)

lowest30d 는 11/6~12/6 관측값 중 최저가로 다시 넣는다(하루특가가 끝나 값이
오른 품목이 '🔥 역대 최저'로 잘못 뜨지 않게 하는 r74 보정과 함께 동작).

출력: data/products.json, data/price-history.json, js/products.js, index.html, sw.js
사용법: python3 scripts/r77_toss_prices_bulk_20261206.py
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

CHECKED = "2026-12-06 02:05"
CHECKED_LABEL = "12/6 02:05 토스쉐어링크 판매가 기준"
TS = "2026-12-06T02:05:00+09:00"
TODAY = "2026-12-06"
BUILD = "20261206r77"

UPDATES = [
    {
        "id": "toss-neoldam-godanbaek-baekkop-baegel-10",
        "price": 13900,
        "listPrice": 27900,
        "discountPct": 50,
        "eachPrice": 1390,
        "unitEach": "1개당 1,390원",
        "unitPrice": "1개당 1,390원",
        "perValue": 1390.0,
        "lowest30d": 9600,
        "tip": "고단백 베이글 10개, 1개당 1,390원",
        "note": (
            "아버님 토스 쉐어링크예요. 12/6 02:05 어드민 링크 관리 판매가가 13,900원이에요 — "
            "11월 말까지 9,600원이던 값이 12월 들어 올랐어요(1개당 960원 → 1,390원). "
            "정가 27,900원 대비 50% 할인이고, 10개에 13,900원이에요. "
            "베이글 카테고리 1위·리뷰 2만 7천 개·평점 4.7로 후기가 압도적이지만, "
            "30일 안 최저는 11/23의 9,600원이라 지금은 그보다 45% 비싼 편이에요. "
            "무료배송·내일 도착이고, 급하지 않으면 다음 특가를 기다리는 편이 싸요."
        ),
    },
    {
        "id": "toss-gogijungdok-samgyeop-8mm-1kg",
        "price": 13800,
        "listPrice": 24900,
        "discountPct": 45,
        "per100g": 1380,
        "perValue": 1380.0,
        "unitPrice": "100g당 1,380원",
        "eachPrice": 13800,
        "unitEach": "1팩(1kg)당 13,800원",
        "lowest30d": 11560,
        "tip": "8mm 도톰 썰기 삼겹살 1kg, 100g당 1,380원",
        "note": (
            "아버님 토스 쉐어링크예요. 12/6 02:05 어드민 링크 관리 판매가가 13,800원이에요 — "
            "11/24에 12,990원에서 810원 올랐어요(100g당 1,299원 → 1,380원). "
            "8mm로 도톰하게 썰려 굽기만 하면 되고, 리뷰 938개·평점 4.2·무료배송·내일 도착이에요. "
            "정가 24,900원 대비 45% 할인이고, 30일 안 최저는 11/23 하루특가 11,560원이에요. "
            "같은 고기중독 한입삼겹살(500g×4, 100g당 950원)보다 100g당 45% 비싸요. "
            "급하지 않으면 다음 특가를 기다리는 편이 싸요."
        ),
    },
    {
        "id": "toss-woongjin-aesabi-orijineol-500ml-24",
        "price": 17900,
        "listPrice": 28900,
        "discountPct": 38,
        "unitPricePer100ml": 149,
        "perValue": 149.2,
        "unitPrice": "100ml당 149원",
        "eachPrice": 746,
        "unitEach": "1병당 746원",
        "lowest30d": 12900,
        "tip": "애사비 오리지널 24병, 100ml당 149원",
        "note": (
            "아버님 토스 쉐어링크예요. 12/6 02:05 어드민 링크 관리 판매가가 17,900원이에요 — "
            "11/25에 14,400원이던 값에서 3,500원 올랐어요(100ml당 120원 → 149원). "
            "500ml 24병(12L)에 1병당 746원이고, 정가 28,900원 대비 38% 할인이에요. "
            "웅진식품 공식 판매·평점 4.9·리뷰 3,172개·내일 도착 예정이고 토스 기타탄산음료 3위예요. "
            "30일 안 최저는 11/24 하루특가 12,900원이라 지금은 그보다 39% 비싼 편이에요. "
            "띠니 애사비 중 단가는 여전히 가장 낮지만(클룹 애사비소다 500ml 12병 100ml당 233원), "
            "급하지 않으면 다음 하루특가를 기다리는 편이 싸요."
        ),
    },
    {
        "id": "toss-papane-tongsamgyeop-suyuk-1kg-2",
        "price": 19800,
        "listPrice": 35600,
        "discountPct": 44,
        "per100g": 990,
        "perValue": 990.0,
        "unitPrice": "100g당 990원",
        "eachPrice": 9900,
        "unitEach": "1팩(1kg)당 9,900원",
        "lowest30d": 15900,
        "tip": "수육·보쌈용 통삼겹 2kg, 100g당 990원",
        "note": (
            "아버님 토스 쉐어링크예요. 12/6 02:05 어드민 링크 관리 판매가가 19,800원이에요 — "
            "11/24에 18,810원에서 990원 올랐어요(100g당 941원 → 990원). "
            "1kg 두 팩(2kg)에 100g당 990원이고, 통삼겹이라 수육·보쌈용으로 두툼하게 썰어 삶기 좋아요. "
            "정육 1위·리뷰 8,442개·평점 4.3이고, 정가 35,600원 대비 44% 할인이에요. "
            "30일 안 최저는 11/23 하루특가 15,900원이에요. 급하지 않으면 다음 하루특가를 기다리는 편이 싸요."
        ),
    },
    {
        "id": "toss-gogijungdok-maeun-dwaejigalbi-jjim-800g-2",
        "price": 17900,
        "listPrice": 47000,
        "discountPct": 62,
        "per100g": 1119,
        "perValue": 1118.8,
        "unitPrice": "100g당 1,119원",
        "eachPrice": 8950,
        "unitEach": "1팩(800g)당 8,950원",
        "lowest30d": 12900,
        "tip": "매운 돼지갈비찜 800g×2, 100g당 1,119원(양념·조리 완료)",
        "note": (
            "아버님 토스 쉐어링크예요. 12/6 02:05 어드민 링크 관리 판매가가 17,900원이에요 — "
            "11/29에 15,500원이던 값에서 2,400원 올랐어요(100g당 969원 → 1,119원, 한 팩 8,950원). "
            "정가 47,000원 대비 62% 할인이라 할인 폭은 여전히 크지만, "
            "30일 안 최저는 11/28 하루특가 12,900원이라 지금은 그보다 39% 비싸요. "
            "데워서 바로 먹는 매운 갈비찜이라 밥 한 공기랑 먹으면 한 끼 단백질 반찬이 되고, "
            "평점 4.2·리뷰 3,437개·기타냉장냉동요리 3위·내일 도착 예정이에요. "
            "양념·조리된 무게가 섞여 있어 원육 100g 단가와 1:1로 견주기는 무리예요. "
            "급하지 않으면 다음 하루특가를 기다리는 편이 싸요."
        ),
    },
    {
        "id": "toss-hanwoo-tupeul-sohanmari-moum-400g",
        "price": 39900,
        "listPrice": 69900,
        "discountPct": 43,
        "per100g": 9975,
        "perValue": 9975.0,
        "unitPrice": "100g당 9,975원",
        "eachPrice": 39900,
        "unitEach": "1세트(400g)당 39,900원",
        "lowest30d": 31610,
        "reviewCount": 1479,
        "tip": "1++ 한우 등심·채끝 모둠 400g, 100g당 9,975원",
        "note": (
            "아버님 토스 쉐어링크예요. 12/6 02:05 어드민 링크 관리 판매가가 39,900원이에요 — "
            "11/29에 33,900원이던 값에서 6,000원 올랐어요(100g당 8,475원 → 9,975원). "
            "등심·채끝·부채처럼 지방이 고르게 오른 1++ 등급 부위를 모둠으로 담은 400g 세트고, "
            "정가 69,900원 대비 43% 할인이에요. 30일 안 최저는 11/28 하루특가 31,610원이에요. "
            "띠니 소고기 중에서는 단가가 가장 높지만, 수입 부채살·우삼겹(100g당 1,575~3,817원)과는 "
            "등급이 다른 한우 구이용이라 데일리 식단보다는 주말 구이나 기념일에 맞아요. "
            "평점 4.4·리뷰 1,479개·한우혼합세트 5위예요. 급하지 않으면 다음 하루특가를 기다리는 편이 싸요."
        ),
    },
    {
        "id": "toss-ggogida-stick-chicken-breast-100g-30",
        "price": 49600,
        "listPrice": 99000,
        "discountPct": 50,
        "per100g": 1653,
        "perValue": 1653.3,
        "unitPrice": "100g당 1,653원",
        "eachPrice": 1653,
        "unitEach": "1팩(100g)당 1,653원",
        "lowest30d": 32000,
        "reviewCount": 208,
        "tip": "닭가슴살 스틱 30팩, 1팩(100g)당 1,653원",
        "note": (
            "아버님 토스 쉐어링크예요. 12/6 02:05 어드민 링크 관리 판매가가 49,600원이에요 — "
            "11/29에 37,600원이던 값에서 12,000원 올랐어요(1팩 100g당 1,253원 → 1,653원). "
            "5가지 맛(숯불데리야끼·갈릭·불갈비·블랙페퍼·소이갈릭)이 섞인 100g 낱팩 30개이고, "
            "정가 99,000원 대비 50% 할인이에요. 30일 안 최저는 11/28 하루특가 32,000원이에요. "
            "평점 4.8·리뷰 208개·무료배송·내일 도착 예정이고, 띠니 닭가슴살 간편식 중에서는 여전히 "
            "100g 단가가 가장 낮아요(잇메이트 소시지 1,690원·허닭 큐브 1,800원·맛있닭 스테이크 1,848원). "
            "급하지 않으면 다음 하루특가를 기다리는 편이 싸요."
        ),
    },
    {
        "id": "toss-benetin-plant-protein-isolate-choco-2kg",
        "price": 29900,
        "listPrice": 53000,
        "discountPct": 44,
        "per100g": 1495,
        "perValue": 1495.0,
        "unitPrice": "100g당 1,495원",
        "eachPrice": 29900,
        "unitEach": "1통(2kg)당 29,900원",
        "lowest30d": 24800,
        "reviewCount": 1018,
        "tip": "식물성(분리대두단백) 단백 · 100g당 1,495원",
        "note": (
            "식물성(분리대두단백) 단백질 파우더예요 — 유청(우유) 단백이 아닙니다. "
            "12/6 02:05 어드민 링크 관리 판매가가 29,900원이에요 — 11/28의 24,800원에서 5,100원 올랐어요"
            "(100g당 1,240원 → 1,495원). 정가 53,000원 대비 44% 할인이고, 30일 안 최저는 11/23의 24,800원이에요. "
            "2kg이라 100g 단가로는 여전히 띠니 파우더 중 가장 낮아요(칼로바이 퍼펙트 파워쉐이크 1.8kg 100g당 2,328원·"
            "신타6 3,916원). 복합 프로틴 파우더 2위·리뷰 1,018개·평점 4.8이고, "
            "단백질 1회 섭취량·함량은 상품 상세 이미지에만 있어 단백질 20g당 단가는 계산하지 않았어요. "
            "아버님 토스 쉐어링크 링크(_m/5i4EMLkf)로 클릭·판매가 띠니 채널에 잡혀요(수수료 5%)."
        ),
    },
    {
        "id": "toss-pepsi-jero-syugeo-raimhyang-355ml-24gae",
        "price": 16790,
        "listPrice": 26200,
        "discountPct": 36,
        "unitPricePer100ml": 197,
        "perValue": 197.1,
        "unitPrice": "100ml당 197원",
        "eachPrice": 700,
        "unitEach": "1캔당 700원",
        "lowest30d": 14869,
        "note": (
            "아버님 토스 쉐어링크예요. 12/6 02:05 어드민 링크 관리 판매가가 16,790원이에요 — "
            "12/1에 14,869원에서 1,921원 올랐어요(100ml당 175원 → 197원, 1캔당 700원). "
            "355ml 24캔(8.52L)에 정가 26,200원 대비 36% 할인이에요. "
            "30일 안 최저는 11/29의 14,869원이라 지금은 그보다 13% 비싼 편이에요. "
            "띠니 제로 콜라 중에서는 여전히 100ml당 단가가 가장 낮아요(웰치스 192원·코카콜라 제로 190ml 276원). "
            "토스 앱 전용 상품이라 웹에서는 가격이 보이지 않아, 쉐어링크 판매가로 확인해요."
        ),
    },
    {
        "id": "toss-seupakeul-saengsu-murabel-2l-30gae",
        "price": 15980,
        "listPrice": 25000,
        "discountPct": 36,
        "unitPricePer100ml": 27,
        "perValue": 26.6,
        "unitPrice": "100ml당 27원",
        "eachPrice": 533,
        "unitEach": "1병당 533원",
        "lowest30d": 13900,
        "note": (
            "아버님 토스 쉐어링크예요. 12/6 02:05 어드민 링크 관리 판매가를 다시 확인했어요 — "
            "15,980원 그대로예요. 2L 30병(60L)에 100ml당 27원, 1병당 533원이고 정가 25,000원 대비 36% 할인이에요. "
            "30일 안 최저는 11/17의 13,900원이라 지금은 그보다 15% 비싼, 30일 기준 가장 높은 가격이에요. "
            "생수 중에서는 탐사 샘물 2L 12개(100ml당 23원)가 더 싸요. "
            "스파클 공식 판매·평점 4.8·리뷰 16,671개·오늘출발·내일 도착 예정이에요. "
            "급하지 않으면 다음 하루특가를 기다리는 편이 싸요."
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
    hist = json.loads(HIST.read_text(encoding="utf-8"))
    hprod = hist["products"]

    changed = []
    for upd in UPDATES:
        pid = upd["id"]
        p = by_id[pid]
        before = p["price"]
        p["price"] = upd["price"]
        p["listPrice"] = upd["listPrice"]
        p["discountPct"] = upd["discountPct"]
        for key in ("per100g", "unitPricePer100ml", "perValue", "unitPrice", "eachPrice", "unitEach", "tip", "reviewCount"):
            if key in upd:
                p[key] = upd[key]
        p["lowest30d"] = upd["lowest30d"]
        p["note"] = upd["note"]
        p["priceCheckedAt"] = CHECKED
        p["priceCheckedLabel"] = CHECKED_LABEL

        # 가격 이력: 오늘 관측점 한 점 추가
        entry = hprod[pid]
        series = entry["series"]
        if not any(s["date"] == TODAY for s in series):
            series.append({"date": TODAY, "price": upd["price"], "ts": TS, "src": "mart"})
        else:
            for s in series:
                if s["date"] == TODAY:
                    s["price"] = upd["price"]
        entry["cardPrice"] = upd["price"]
        entry["cardListPrice"] = upd["listPrice"]
        entry["cardPriceCheckedAt"] = CHECKED
        entry["stats"] = recompute_stats(series)
        entry["lastObservedAt"] = TS

        stats = entry["stats"]
        p["priceHistoryDays"] = stats["days"]
        changed.append((pid, before, p["price"]))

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

    idx = INDEX.read_text(encoding="utf-8")
    idx = idx.replace("20261206r76", BUILD)
    INDEX.write_text(idx, encoding="utf-8")

    sw = SW.read_text(encoding="utf-8")
    sw = re.sub(r'const SW_BUILD = "[^"]+"', f'const SW_BUILD = "{BUILD}"', sw)
    SW.write_text(sw, encoding="utf-8")

    for pid, before, after in changed:
        p = by_id[pid]
        delta = after - before
        print(f"{pid}: {before:,} → {after:,}원 ({delta:+,}) · 정가 {p['listPrice']:,} · {p['discountPct']}% · {p['unitPrice']}")
    print("상품", len(data["products"]), "종 · updatedAt", data["site"]["updatedAt"], "· 캐시", BUILD)


if __name__ == "__main__":
    main()
