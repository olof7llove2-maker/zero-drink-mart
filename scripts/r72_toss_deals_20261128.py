#!/usr/bin/env python3
"""r72 — 토스 하루특가 식단템 3종 신규 + 베네틴 토스 쉐어링크(_m/) 교체 (2026-11-28).

확인 경로: 아버님(신승용, ssy7199@naver.com / 리암승용) 토스쇼핑 쉐어링크 어드민
  · 홈(sharelink.toss.im/home) 하루특가·BEST 목록 — 2026-11-28 23:05~23:08
  · 상품 상세(/links/products/{tacaItemId})에서 정가·할인율·100g 단가·평점·판매자 확인
  · 링크 관리(sharelink.toss.im/links/manage) 판매가 열로 기존 토스 상품 오늘 값 확인
  · 링크 발급은 work/toss-sharelink/sharelink.py (POST /links, landingType PRODUCT, tacaItemId)

신규 3종 (73종 → 76종)
1. 꼬기다 스틱 닭가슴살, 5종혼합, 100g, 30개 — 32,000원 (정가 99,000원, 67%)
   · _m/JKMS2EJg · 1팩(100g)당 1,067원 · 평점 4.8(208) · (주)브레이브컴퍼니 · 내일 도착
   · 닭가슴살 간편식 중 100g 단가 최저(기존 1,690~2,070원) — 원물(750~985원)에 이어 두 번째로 낮은 축
2. 고기중독 매운 돼지갈비찜, 800g, 2개 — 12,900원 (정가 47,000원, 72%)
   · _m/XxWxQQZ2 · 100g당 806원 · 평점 4.2(3,436) · 렛츠커넥트 공식 · 기타냉장냉동요리 3위
   · 오늘 목록에서 할인율이 가장 큰 상품. 양념·조리 완료 제품이라 원육 100g 단가와 1:1 비교는 무리라는 점을 카드 tip·note에 적었다.
3. 1++한우 투뿔 소한마리 모둠, 400g, 1세트 — 31,610원 (정가 69,900원, 54%)
   · _m/rPNex5Zh · 100g당 7,903원 · 평점 4.4(1,478) · 주식회사 선택 · 한우혼합세트 5위 · 12/1 도착 예정

베네틴 플랜트 프로틴 2kg — 일반 링크(/t/1786959705) → 아버님 쉐어링크 _m/5i4EMLkf 로 교체
   (tacaId 1786959705 → tacaItemId 1776162009 자동 선택, 링크 관리 발급일 2026.11.28 · 수수료 5% · 활성)

기존 토스 6종(파파네·고기중독 삼겹·널담·스파클·애사비·베네틴)의 오늘 판매가를 링크 관리에서 확인 —
   전부 11/23~25에 반영한 값과 같아 가격은 그대로 두고 확인 시각만 11/28로 올렸다.

출력: data/products.json, data/price-history.json, js/products.js
사용법: python3 scripts/r72_toss_deals_20261128.py
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "products.json"
HIST = ROOT / "data" / "price-history.json"
JS = ROOT / "js" / "products.js"

CHECKED = "2026-11-28 23:10"
CHECKED_LABEL = "11/28 23:10 토스쉐어링크 판매가 기준"
TS = "2026-11-28T23:10:00+09:00"
TODAY = "2026-11-28"

# ── 신규 3종 ──────────────────────────────────────────────
NEW = [
    {
        "id": "toss-ggogida-stick-chicken-breast-100g-30",
        "part": "chicken",
        "category": "chicken-meal",
        "categoryId": "chicken-meal",
        "group": "닭가슴살·안심",
        "brand": "꼬기다",
        "name": "꼬기다 스틱 닭가슴살, 5종혼합, 100g, 30개",
        "kind": "닭가슴살 스틱 · 5종혼합",
        "flavor": "5종혼합",
        "price": 32000,
        "listPrice": 99000,
        "discountPct": 67,
        "previousPrice": None,
        "lowest30d": 32000,
        "priceHistoryDays": 1,
        "platform": "toss",
        "shareLink": "https://toss.shopping/_m/JKMS2EJg",
        "url": "https://toss.shopping/_m/JKMS2EJg",
        "affiliateUrl": "https://toss.shopping/_m/JKMS2EJg",
        "image": "images/toss-ggogida-stick-chicken-breast-100g-30.jpg",
        "weightG": 3000,
        "packCount": 30,
        "eachLabel": "팩",
        "measure": "per100g",
        "per100g": 1067,
        "perValue": 1066.7,
        "unitPrice": "100g당 1,067원",
        "eachPrice": 1067,
        "unitEach": "1팩(100g)당 1,067원",
        "storage": "냉동",
        "rating": 4.8,
        "reviewCount": 208,
        "tip": "닭가슴살 스틱 30팩, 1팩(100g)당 1,067원",
        "shipNote": "무료배송 · 내일 도착 예정 · (주)브레이브컴퍼니",
        "note": (
            "아버님 토스 쉐어링크예요. 오늘(11/28) 토스 하루특가로 100g짜리 스틱 30팩을 32,000원에 팔아요 — "
            "정가 99,000원에서 67% 빠진 값이고 1팩(100g)당 1,067원이에요. 띠니 닭가슴살 간편식 중 100g 단가가 가장 낮아요"
            "(맛있닭 스테이크 1,848원·잇메이트 소시지 1,690원·허닭 큐브 1,800원) — 원물 닭가슴살(750~985원)에 이어 두 번째로 싼 축이에요. "
            "5가지 맛(숯불데리야끼·갈릭·불갈비·블랙페퍼·소이갈릭)이 섞여 있고, 하나 뜯어 데우면 되는 100g 낱팩이라 "
            "한 끼 단백질 간식으로 들고 다니기 좋아요. 평점 4.8·리뷰 208개·내일 도착 예정이에요. "
            "단백질 g은 포장 이미지 라벨에만 있고 맛마다 달라서 20g당 가격은 계산하지 않았어요. "
            "토스 표시는 '지금 30일 내 최저가'이고, 하루특가는 오늘 밤 12시까지예요."
        ),
        "priceCheckedAt": CHECKED,
        "priceCheckedLabel": CHECKED_LABEL,
    },
    {
        "id": "toss-gogijungdok-maeun-dwaejigalbi-jjim-800g-2",
        "part": "meat",
        "category": "pork",
        "categoryId": "pork",
        "group": "소·돼지고기",
        "meatType": "돼지고기",
        "brand": "고기중독",
        "name": "고기중독 매운 돼지갈비찜, 800g, 2개",
        "kind": "돼지고기 · 매운 갈비찜(양념·조리 완료)",
        "flavor": "매운맛",
        "price": 12900,
        "listPrice": 47000,
        "discountPct": 72,
        "previousPrice": None,
        "lowest30d": 12900,
        "priceHistoryDays": 1,
        "platform": "toss",
        "shareLink": "https://toss.shopping/_m/XxWxQQZ2",
        "url": "https://toss.shopping/_m/XxWxQQZ2",
        "affiliateUrl": "https://toss.shopping/_m/XxWxQQZ2",
        "image": "images/toss-gogijungdok-maeun-dwaejigalbi-jjim-800g-2.jpg",
        "weightG": 1600,
        "packCount": 2,
        "eachLabel": "팩",
        "measure": "per100g",
        "per100g": 806,
        "perValue": 806.3,
        "unitPrice": "100g당 806원",
        "eachPrice": 6450,
        "unitEach": "1팩(800g)당 6,450원",
        "storage": "냉장",
        "rating": 4.2,
        "reviewCount": 3436,
        "tip": "매운 돼지갈비찜 800g×2, 100g당 806원(양념·조리 완료)",
        "shipNote": "무료배송 · 내일 도착 예정 · 렛츠커넥트 공식",
        "note": (
            "아버님 토스 쉐어링크예요. 오늘(11/28) 토스 하루특가로 800g 두 팩(1.6kg)을 12,900원에 팔아요 — "
            "정가 47,000원에서 72% 빠진, 오늘 목록에서 할인율이 가장 큰 상품이에요. 100g당 806원, 한 팩에 6,450원이에요. "
            "데워서 바로 먹는 매운 갈비찜이라 밥 한 공기랑 먹으면 한 끼 단백질 반찬이 되고, "
            "평점 4.2·리뷰 3,436개·기타냉장냉동요리 3위·내일 도착 예정이에요. "
            "다만 양념과 조리된 무게가 섞여 있어서 삼겹살·목살 같은 원육 100g 단가와 1:1로 견주기는 무리예요 — "
            "원육 최저가는 파파네 통삼겹 100g당 941원이에요. 토스 표시는 '지금 30일 내 최저가'이고 하루특가는 오늘 밤 12시까지예요."
        ),
        "priceCheckedAt": CHECKED,
        "priceCheckedLabel": CHECKED_LABEL,
    },
    {
        "id": "toss-hanwoo-tupeul-sohanmari-moum-400g",
        "part": "meat",
        "category": "beef",
        "categoryId": "beef",
        "group": "소·돼지고기",
        "meatType": "소고기",
        "cut": "모둠",
        "cutGroup": "등심·채끝·부채 모둠",
        "brand": "1++한우",
        "name": "1++한우 투뿔 소한마리 모둠, 400g, 1세트",
        "kind": "한우 모둠 · 구이용",
        "flavor": "모둠",
        "price": 31610,
        "listPrice": 69900,
        "discountPct": 54,
        "previousPrice": None,
        "lowest30d": 31610,
        "priceHistoryDays": 1,
        "platform": "toss",
        "shareLink": "https://toss.shopping/_m/rPNex5Zh",
        "url": "https://toss.shopping/_m/rPNex5Zh",
        "affiliateUrl": "https://toss.shopping/_m/rPNex5Zh",
        "image": "images/toss-hanwoo-tupeul-sohanmari-moum-400g.jpg",
        "weightG": 400,
        "packCount": 1,
        "eachLabel": "세트",
        "measure": "per100g",
        "per100g": 7903,
        "perValue": 7902.5,
        "unitPrice": "100g당 7,903원",
        "eachPrice": 31610,
        "unitEach": "1세트(400g)당 31,610원",
        "storage": "냉장",
        "rating": 4.4,
        "reviewCount": 1478,
        "tip": "1++ 한우 등심·채끝 모둠 400g, 100g당 7,903원",
        "shipNote": "무료배송 · 12/1(화) 도착 예정 · 주식회사 선택",
        "note": (
            "아버님 토스 쉐어링크예요. 오늘(11/28) 토스 하루특가로 1++ 한우 모둠 400g을 31,610원에 팔아요 — "
            "정가 69,900원에서 54% 빠진 값, 100g당 7,903원이에요. 사진처럼 등심·채끝·부채처럼 지방이 고르게 오른 "
            "1++ 등급 부위를 모둠으로 잘라 담은 세트예요. 띠니 소고기 중에서는 단가가 가장 높지만, "
            "수입 부채살·우삼겹(100g당 1,575~3,817원)과는 등급이 다른 한우 구이용이라 데일리 식단보다는 "
            "주말 구이나 기념일에 맞는 특가예요. 평점 4.4·리뷰 1,478개·한우혼합세트 5위이고, "
            "다른 상품과 달리 내일이 아니라 12/1(화) 도착 예정이에요. 토스 표시는 '지금 30일 내 최저가'이고 하루특가는 오늘 밤 12시까지예요."
        ),
        "priceCheckedAt": CHECKED,
        "priceCheckedLabel": CHECKED_LABEL,
    },
]

# ── 기존 토스 상품: 오늘 판매가 재확인(값 변동 없음 → 확인 시각만 갱신) ──
VERIFIED_UNCHANGED = [
    "toss-papane-tongsamgyeop-suyuk-1kg-2",
    "toss-gogijungdok-samgyeop-8mm-1kg",
    "toss-neoldam-godanbaek-baekkop-baegel-10",
    "toss-seupakeul-saengsu-murabel-2l-30gae",
    "toss-woongjin-aesabi-orijineol-500ml-24",
]

BENETIN_ID = "toss-benetin-plant-protein-isolate-choco-2kg"
BENETIN_LINK = "https://toss.shopping/_m/5i4EMLkf"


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
    by_id = {p["id"]: p for p in data["products"]}

    # ── 1) 베네틴: _m/ 제휴 링크 교체 + 노트 정리
    ben = by_id[BENETIN_ID]
    ben["shareLink"] = BENETIN_LINK
    ben["url"] = BENETIN_LINK
    ben["affiliateUrl"] = BENETIN_LINK
    ben["price"] = 24800
    ben["priceCheckedAt"] = CHECKED
    ben["priceCheckedLabel"] = CHECKED_LABEL
    ben["note"] = (
        "식물성(분리대두단백) 단백질 파우더예요 — 유청(우유) 단백이 아닙니다. 2kg에 24,800원, 100g당 1,240원으로 "
        "띠니 파우더 중 100g 단가가 가장 낮아요(칼로바이 퍼펙트 파워쉐이크 1.8kg 100g당 2,328원, 신타6 3,916원). "
        "복합 프로틴 파우더 2위·리뷰 1,018개·평점 4.8. 11/23 하루특가가 끝난 뒤에도 11/28까지 24,800원이 유지되고 있어요. "
        "단백질 1회 섭취량·함량은 제품 상세 이미지에만 있어 확인하지 못했고, 그래서 단백질 20g당 단가는 계산하지 않았어요. "
        "11/28에 아버님 토스 쉐어링크 상품 링크(_m/5i4EMLkf)로 바꿔서 이제 클릭·판매가 띠니 채널로 잡혀요(수수료 5%). "
        "정가·할인율은 11/23 집계 사이트 교차확인값이에요."
    )

    # ── 2) 기존 토스 5종 확인 시각만 갱신
    for pid in VERIFIED_UNCHANGED:
        by_id[pid]["priceCheckedAt"] = CHECKED
        by_id[pid]["priceCheckedLabel"] = CHECKED_LABEL

    # ── 3) 신규 3종 삽입 (같은 축 안에서 붙여 둔다)
    order_after = {
        "toss-ggogida-stick-chicken-breast-100g-30": "heodak-cube-5jong-100g-20",
        "toss-hanwoo-tupeul-sohanmari-moum-400g": "meat-beef-gomgom-au-buchaesal-gui-600g",
        "toss-gogijungdok-maeun-dwaejigalbi-jjim-800g-2": "toss-gogijungdok-samgyeop-8mm-1kg",
    }
    added = []
    for prod_src in NEW:
        prod = dict(prod_src)
        if prod["id"] in by_id:
            by_id[prod["id"]].update(prod)
            continue
        prod["popularScore"] = popular_score(prod)
        ids = [p["id"] for p in data["products"]]
        pos = ids.index(order_after[prod["id"]]) + 1
        data["products"].insert(pos, prod)
        by_id[prod["id"]] = prod
        added.append(prod["id"])

    data["site"]["updatedAt"] = TODAY
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # ── 4) 가격 이력: 신규 상품은 오늘 관측점 1개로 시작
    hist = json.loads(HIST.read_text(encoding="utf-8"))
    hprod = hist["products"]
    for pid in added:
        p = by_id[pid]
        if pid in hprod:
            continue
        hprod[pid] = {
            "id": pid,
            "name": p["name"],
            "platform": p["platform"],
            "cardPrice": p["price"],
            "cardPriceCheckedAt": CHECKED,
            "cardListPrice": p["listPrice"],
            "source": "mart",
            "status": "tracking-started",
            "statusDetail": "not-tracked",
            "series": [{"date": TODAY, "price": p["price"], "ts": TS, "src": "mart"}],
            "stats": {
                "min": p["price"],
                "minDate": TODAY,
                "max": p["price"],
                "maxDate": TODAY,
                "avg": p["price"],
                "latest": p["price"],
                "latestDate": TODAY,
                "observations": 1,
                "days": 1,
            },
            "lastObservedAt": TS,
        }
    HIST.write_text(json.dumps(hist, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # ── 5) js/products.js 다시 만들기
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

    for pid in added:
        p = by_id[pid]
        print(f"신규 {pid}: {p['price']:,}원 · {p['discountPct']}% · {p['unitPrice']}")
    print("베네틴 링크:", ben["affiliateUrl"])
    print("상품", len(data["products"]), "종 · updatedAt", data["site"]["updatedAt"])


if __name__ == "__main__":
    main()
