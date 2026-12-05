#!/usr/bin/env python3
"""r76 — '고기중독 한입삼겹살, 500g, 4개' 판매가 재확인 + 정가·할인·30일 최저 반영 (2026-12-06).

재영 님 요청(2026-12-06 01:12): "판매가 다시확인해봐"

정찰 결과 — 판매가 18,990원은 그대로 맞다(세 화면이 같은 값)
  · sharelink.toss.im/links/manage → '판매가' 열: 18,990원 (01:20 확인)
  · sharelink.toss.im/links/products/2463826413 (상품 상세) → '최대할인가' 펼침:
      정가 59,000원 · 67% · 기간 할인 -40,010원(쿠폰 없음) · 잔여 22:46:47(→ 12/6 23:59 종료)
      · 100g당 950원 · 무료배송 · 수수료 5%
  · 어드민 홈 '지금 많이 팔리는 BEST' 1위 카드: 18,990원 · 67% 특가 · "지금 30일 내 최저가예요"

새로 확인된 것
  · 정가 59,000원 / 67% 할인 → r75에서는 '확인 불가'로 비워 두었던 listPrice·discountPct를 채운다.
  · 어제(12/5)는 15,900원(100g당 795원) 특가였다 — 아카라이브 핫딜(12/5 11:22), 다사자(12/5 11:33 갱신),
    폴딜, 딜바고, 오늘의득템(humong.net, tacaItemId 2463826413 동일) 모두 같은 값. 오늘 00시에 오르며 18,990원.
  · 외부 가격 기록(오늘의득템, 112일): 최저 15,600원(10/16) · 평균 22,029원 · 최고 34,400원.
    폴딜 가격 흐름: 10/12 18,990 → 10/16 15,600 → 10/26 22,990 → 12/5 15,900 → 12/6 18,990.
  · 그래서 lowest30d는 어제 특가가 15,900원 — 정가 60% 이상 할인이라 applyDeepCut이 붙이는
    '🔥 역대 최저'를 막고(어제보다 19% 비싼데 역대 최저는 거짓), '🟡 아쉬워요'로 정직하게 남긴다.

출력: data/products.json, data/price-history.json, js/products.js, index.html, sw.js
사용법: python3 scripts/r76_toss_hanip_samgyeop_price_recheck_20261206.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "products.json"
HIST = ROOT / "data" / "price-history.json"
JS = ROOT / "js" / "products.js"
INDEX = ROOT / "index.html"
SW = ROOT / "sw.js"

PID = "toss-gogijungdok-hanip-samgyeop-500g-4"
CHECKED = "2026-12-06 01:30"
CHECKED_LABEL = "12/6 01:30 토스쉐어링크 판매가 기준"
BUILD_OLD = "20261206r75"
BUILD_NEW = "20261206r76"

LIST_PRICE = 59000
DISCOUNT_PCT = 67
LOWEST_30D = 15900

NOTE = (
    "아버님 토스 쉐어링크예요. 12/6 01:30에 판매가 18,990원을 쉐어링크 어드민 '링크 관리' 표와 "
    "상품 상세에서 다시 확인했어요 — 500g 네 팩(총 2kg)에 100g당 950원, 한 팩에 4,748원이에요. "
    "정가 59,000원에 기간 할인 40,010원(67%)이 붙은 가격이고, 그 할인은 오늘 12/6 23:59에 끝나요. "
    "어제(12/5)는 15,900원(100g당 795원) 특가였으니 지금은 어제보다 3,090원(19%) 비싸요. "
    "외부 가격 기록(112일)으로는 최저 15,600원(10/16)·평균 22,029원·최고 34,400원이고, "
    "10/12 18,990 → 10/16 15,600 → 10/26 22,990 → 12/5 15,900처럼 오르내렸어요. "
    "한입에 먹기 좋게 큐브로 썰려 있어 가위질 없이 팬에 바로 부어 굽고, 구운 조각을 하나씩 집어 먹기 좋아요. "
    "평점 4.5·리뷰 5,315개·정육 19위·렛츠커넥트 공식·무료배송·내일 도착 예정이고, "
    "같은 고기중독 8mm 구이용 1kg(100g당 1,299원)보다 100g당 약 27% 싸요. "
    "토스 앱 전용 상품이라 웹에서는 가격이 안 보여 쉐어링크 어드민 값으로 확인해요. "
    "급하면 오늘 안에 18,990원에 사고, 급하지 않으면 다음 특가를 기다리는 편이 싸요."
)


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    p = next(x for x in data["products"] if x["id"] == PID)

    p["price"] = 18990
    p["listPrice"] = LIST_PRICE
    p["discountPct"] = DISCOUNT_PCT
    p["lowest30d"] = LOWEST_30D
    p["priceHistoryDays"] = 1
    p["priceCheckedAt"] = CHECKED
    p["priceCheckedLabel"] = CHECKED_LABEL
    p["note"] = NOTE
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    hist = json.loads(HIST.read_text(encoding="utf-8"))
    hp = hist["products"][PID]
    hp["cardPrice"] = 18990
    hp["cardPriceCheckedAt"] = CHECKED
    hp["cardListPrice"] = LIST_PRICE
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

    html = INDEX.read_text(encoding="utf-8")
    html = html.replace(BUILD_OLD, BUILD_NEW)
    INDEX.write_text(html, encoding="utf-8")

    sw = SW.read_text(encoding="utf-8")
    sw = sw.replace('const SW_BUILD = "20261206r75";', 'const SW_BUILD = "20261206r76";')
    SW.write_text(sw, encoding="utf-8")

    print("price", p["price"], "listPrice", p["listPrice"], "discountPct", p["discountPct"],
          "lowest30d", p["lowest30d"], "checked", p["priceCheckedAt"])
    print("index build:", BUILD_NEW, "count:", html.count(BUILD_NEW))


if __name__ == "__main__":
    main()
