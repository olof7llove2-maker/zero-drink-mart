#!/usr/bin/env python3
"""r75 — 토스 쉐어링크 '고기중독 한입삼겹살, 500g, 4개' 신규 등록 (2026-12-06).

재영 님 요청(2026-12-06 00:2x): "고기중독 한입삼겹살, 500g, 4개 https://toss.shopping/t/2475941963
이거 만들어서 띠니올리고 나한테 링크보내줘 사게"

확인 경로
  · 링크 발급: work/toss-sharelink/sharelink.py link product 2475941963
      → https://toss.shopping/_m/tNZUeSPC (tacaItemId 2463826413, 수수료 5%, 상태 활성, 발급일 2026.12.06.)
      (발급 전 Open API가 SHARELINK_OPENAPI_ACCESS_DENIED → 출발지 IP 등록(35.92.189.246) 후 SUCCESS)
  · 판매가 18,990원: 아버님(신승용, ssy7199@naver.com / 리암승용) 토스쇼핑 쉐어링크
      어드민 링크 관리(sharelink.toss.im/links/manage) '판매가' 열 — 2026-12-06 00:25 확인
  · 상품 정보: 토스쇼핑 상품 페이지(toss.shopping/t/2475941963)
      평점 4.5 · 리뷰 5,315개 · 정육 19위 · 내일 도착 예정 · 판매자 주식회사 렛츠커넥트(공식)
      토스 앱 전용 상품이라 웹 페이지에는 가격이 없고(QR 안내만), 정가(할인 전 가격)는 확인되지 않아
      listPrice·discountPct는 null로 둔다(값을 지어내지 않음).

계산
  · 18,990원 ÷ 2,000g = 100g당 949.5원 → 100g당 950원
  · 18,990원 ÷ 4팩 = 4,747.5원 → 1팩(500g)당 4,748원
  · 띠니 돼지고기 100g 단가: 파파네 통삼겹살(수육용) 941원 · 수입 냉동 대패삼겹 945원 → 이 상품 950원
  · 같은 브랜드 고기중독 8mm 구이용 1kg 100g당 1,299원 대비 약 27% 낮음

출력: data/products.json, data/price-history.json, js/products.js, index.html, sw.js, images/og-image-r75.png
사용법: python3 scripts/r75_toss_hanip_samgyeop_20261206.py
"""
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "products.json"
HIST = ROOT / "data" / "price-history.json"
JS = ROOT / "js" / "products.js"
INDEX = ROOT / "index.html"
SW = ROOT / "sw.js"

CHECKED = "2026-12-06 00:25"
CHECKED_LABEL = "12/6 00:25 토스쉐어링크 판매가 기준"
TS = "2026-12-06T00:25:00+09:00"
TODAY = "2026-12-06"
BUILD = "20261206r75"

PID = "toss-gogijungdok-hanip-samgyeop-500g-4"
LINK = "https://toss.shopping/_m/tNZUeSPC"

NEW = {
    "id": PID,
    "part": "meat",
    "category": "pork",
    "categoryId": "pork",
    "group": "소·돼지고기",
    "meatType": "돼지고기",
    "brand": "고기중독",
    "name": "고기중독 한입삼겹살, 500g, 4개",
    "kind": "돼지고기 · 삼겹살 한입 썰기(구이용)",
    "flavor": "삼겹살(한입)",
    "price": 18990,
    "listPrice": None,
    "discountPct": None,
    "previousPrice": None,
    "lowest30d": 18990,
    "priceHistoryDays": 1,
    "platform": "toss",
    "shareLink": LINK,
    "url": LINK,
    "affiliateUrl": LINK,
    "image": "images/toss-gogijungdok-hanip-samgyeop-500g-4.jpg",
    "weightG": 2000,
    "packCount": 4,
    "eachLabel": "팩",
    "measure": "per100g",
    "per100g": 950,
    "perValue": 949.5,
    "unitPrice": "100g당 950원",
    "eachPrice": 4748,
    "unitEach": "1팩(500g)당 4,748원",
    "rating": 4.5,
    "reviewCount": 5315,
    "tip": "한입 큐브 삼겹살 500g×4, 100g당 950원",
    "shipNote": "무료배송 · 내일 도착 예정 · 렛츠커넥트 공식",
    "note": (
        "아버님 토스 쉐어링크예요. 12/6 쉐어링크 판매가가 18,990원이에요 — 500g 네 팩(총 2kg)에 "
        "100g당 950원, 한 팩에 4,748원이에요. 한입에 먹기 좋게 큐브로 썰려 있어서 가위질 없이 팬에 바로 부어 굽고, "
        "구운 조각을 하나씩 집어 먹기 좋아요. 평점 4.5·리뷰 5,315개·정육 19위·렛츠커넥트 공식·무료배송·내일 도착 예정이에요. "
        "같은 고기중독 8mm 구이용 1kg(100g당 1,299원)보다 100g당 약 27% 싸고, "
        "띠니 돼지고기 가운데서도 파파네 통삼겹살(수육용, 941원)·수입 냉동 대패삼겹(945원) 다음으로 낮은 단가예요. "
        "다만 8mm는 도톰하게 썬 구이용, 이건 한입 큐브라 굽는 방식이 달라요. "
        "토스 앱 전용 상품이라 웹에서는 가격이 보이지 않아 쉐어링크 판매가로 확인했고, "
        "정가(할인 전 가격)는 확인되지 않아 할인율은 적지 않았어요."
    ),
    "priceCheckedAt": CHECKED,
    "priceCheckedLabel": CHECKED_LABEL,
}


def popular_score(p):
    score = 6
    rc = p.get("reviewCount") or 0
    if rc:
        score += min(30, math.log10(rc + 1) * 7)
        if rc >= 1000:
            score += 4
    if p.get("discountPct"):
        score += min(26, p["discountPct"] * 0.7)
    if p.get("rating") and p["rating"] >= 4.8 and rc > 500:
        score += 2
    return round(score, 2)


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    ids = [p["id"] for p in data["products"]]
    assert PID not in ids, "이미 등록된 상품"

    prod = dict(NEW)
    prod["popularScore"] = popular_score(prod)
    pos = ids.index("toss-gogijungdok-samgyeop-8mm-1kg") + 1
    data["products"].insert(pos, prod)
    data["site"]["updatedAt"] = TODAY
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # ── 가격 이력: 오늘 관측점 1개로 추적 시작
    hist = json.loads(HIST.read_text(encoding="utf-8"))
    hprod = hist["products"]
    hprod[PID] = {
        "id": PID,
        "name": prod["name"],
        "platform": prod["platform"],
        "cardPrice": prod["price"],
        "cardPriceCheckedAt": CHECKED,
        "cardListPrice": prod["listPrice"],
        "source": "mart",
        "status": "tracking-started",
        "statusDetail": "not-tracked",
        "series": [{"date": TODAY, "price": prod["price"], "ts": TS, "src": "mart"}],
        "stats": {
            "min": prod["price"],
            "minDate": TODAY,
            "max": prod["price"],
            "maxDate": TODAY,
            "avg": prod["price"],
            "latest": prod["price"],
            "latestDate": TODAY,
            "observations": 1,
            "days": 1,
        },
        "lastObservedAt": TS,
    }
    hist["meta"]["note"] = (
        "r75(2026-12-06) — 토스 쉐어링크 '고기중독 한입삼겹살, 500g, 4개'(18,990원) 추적 시작."
    )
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

    # ── index.html: 상품 수 76→77종, OG 이미지 r75, 캐시 문자열
    idx = INDEX.read_text(encoding="utf-8")
    idx = idx.replace("76종", "77종")
    idx = idx.replace("og-image-r72.png", "og-image-r75.png")
    idx = re.sub(r"20261129r74", BUILD, idx)
    INDEX.write_text(idx, encoding="utf-8")

    sw = SW.read_text(encoding="utf-8")
    sw = re.sub(r'const SW_BUILD = "[^"]+"', f'const SW_BUILD = "{BUILD}"', sw)
    SW.write_text(sw, encoding="utf-8")

    print(f"신규 {PID}: {prod['price']:,}원 · {prod['unitPrice']} · {prod['unitEach']}")
    print("상품", len(data["products"]), "종 · updatedAt", data["site"]["updatedAt"], "· 캐시", BUILD)


if __name__ == "__main__":
    main()
