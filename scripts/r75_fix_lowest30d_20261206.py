#!/usr/bin/env python3
"""r75 fix — '고기중독 한입삼겹살' lowest30d를 null로 (2026-12-06).

r75에서 신규 등록하며 lowest30d를 18,990원(=첫 관측가)으로 넣었더니 카드가
'🟡 아쉬워요 — 30일 최저와 같은 수준'으로 떴습니다. 관측이 하루뿐이라 30일 최저를
말할 근거가 없고, 정가·할인 정보도 확인되지 않은 상품입니다.
띠니의 다른 할인 정보 없는 15종(웰치스·테이크핏·닥터유·셀렉스·홍두깨 등)은 모두
lowest30d가 null이고 카드에 '기록 중'으로 표시됩니다 — 그 관례에 맞춥니다.

출력: data/products.json, js/products.js
사용법: python3 scripts/r75_fix_lowest30d_20261206.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "products.json"
JS = ROOT / "js" / "products.js"

PID = "toss-gogijungdok-hanip-samgyeop-500g-4"
EXTRA = (
    " 가격 기록을 12/6부터 시작해서 아직 판정할 이력이 없고(카드에 '기록 중'), "
    "정가도 확인되지 않아 할인율이 없어요."
)


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    p = next(x for x in data["products"] if x["id"] == PID)
    p["lowest30d"] = None
    p["priceHistoryDays"] = 1
    if EXTRA.strip() not in p["note"]:
        p["note"] = p["note"].rstrip() + EXTRA
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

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
    print("lowest30d:", p["lowest30d"], "· note tail:", p["note"][-60:])


if __name__ == "__main__":
    main()
