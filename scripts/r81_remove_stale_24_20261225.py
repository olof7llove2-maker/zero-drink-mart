#!/usr/bin/env python3
"""r81 — 18일 이상 지난 상품 24종 제거 · 빈 카테고리 3곳 숨김 · 캐시 r81 (2026-12-25).

기준: priceCheckedAt < "2026-12-07" (2026-12-25 기준 18일 이상 지난 확인 시각)
 - 제거 24종: 쿠팡 12 · 토스 12 → 남는 상품 58종 (전부 쿠팡)
 - 비게 되는 카테고리 3곳(shake·bar·bagel)을 categories·parts.filters[].cats 에서 제거
 - data/price-history.json 에서 제거 24종의 이력 삭제 (58종 1:1 정합)
 - 제거 24종만 쓰던 고유 이미지 24개 삭제 (남는 58종과 공유 없음 확인 후)
 - index.html 82종→58종 · 캐시 20261225r80→20261225r81 · og-image-r80→r81
 - sw.js SW_BUILD 20261225r81

사용법: python3 scripts/r81_remove_stale_24_20261225.py
        python3 scripts/r81_remove_stale_24_20261225.py --dry-run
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

CUTOFF = "2026-12-07"
BUILD = "20261225r81"
OLD_BUILD = "20261225r80"
TODAY = "2026-12-25"
EMPTY_CATS = ["shake", "bar", "bagel"]

# 브리프 지정 제거 대상 (교차 검증용)
EXPECTED_REMOVE = {
    # 쿠팡 12
    "bsn-synta-6-2-27kg-choco",
    "optimum-gold-standard-whey-899g-choco",
    "kalobai-peopekteu-pawosweikeu-beulrende-choko-1-8kg",
    "meat-beef-au-buchaesal-steak-600g",
    "post-proteinbar-mini-231g-2",
    "gomgom-handon-apdari-1kg",
    "deodanbaek-deuringkeu-karamel-250ml-18gae",
    "teikeupit-maekseu-4jong-honhap-250ml-12pae",
    "selrekseu-peuropit-moka-chokolrit-250ml-18gae",
    "haimyun-peurotin-baelreonseu-aektibeu-orijineol-250ml-18gae",
    "teikeupit-maekseu-chokomat-peurotin-250ml-24gae",
    "dryou-proteinbar-crunch-560g",
    # 토스 12
    "toss-daepae-samgyeop-2kg",
    "toss-gogijungdok-hanip-samgyeop-500g-4",
    "toss-pepsi-jero-syugeo-raimhyang-355ml-24gae",
    "toss-seupakeul-saengsu-murabel-2l-30gae",
    "toss-woongjin-aesabi-orijineol-500ml-24",
    "toss-ggogida-stick-chicken-breast-100g-30",
    "toss-hanwoo-tupeul-sohanmari-moum-400g",
    "toss-papane-tongsamgyeop-suyuk-1kg-2",
    "toss-gogijungdok-samgyeop-8mm-1kg",
    "toss-gogijungdok-maeun-dwaejigalbi-jjim-800g-2",
    "toss-neoldam-godanbaek-baekkop-baegel-10",
    "toss-benetin-plant-protein-isolate-choco-2kg",
}


def write_js(doc):
    text = JS.read_text(encoding="utf-8")
    header = text[: text.index("const SITE = ")]

    def block(name, value):
        return "const " + name + " = " + json.dumps(value, ensure_ascii=False, indent=2) + ";\n"

    js = header
    js += block("SITE", doc["site"]) + "\n"
    js += block("CATEGORIES", doc["categories"]) + "\n"
    js += block("PARTS", doc["parts"]) + "\n"
    js += block("SORTS", doc["sorts"]) + "\n"
    js += block("CONTAINERS", doc["containers"]) + "\n"
    js += block("INGREDIENT_FILTERS", doc["ingredientFilters"]) + "\n"
    js += block("PRODUCTS", doc["products"])
    JS.write_text(js, encoding="utf-8")


def main():
    dry = "--dry-run" in sys.argv
    doc = json.loads(DATA.read_text(encoding="utf-8"))
    hist = json.loads(HIST.read_text(encoding="utf-8"))

    prods = doc["products"]
    computed = {p["id"] for p in prods if (p.get("priceCheckedAt") or "") < CUTOFF}
    if computed != EXPECTED_REMOVE:
        raise SystemExit(
            "제거 대상 불일치\n  기대에 없음: %s\n  계산에서 없음: %s"
            % (sorted(computed - EXPECTED_REMOVE), sorted(EXPECTED_REMOVE - computed))
        )
    removed = [p for p in prods if p["id"] in computed]
    kept = [p for p in prods if p["id"] not in computed]
    assert len(removed) == 24 and len(kept) == 58

    # 1) 상품 제거
    doc["products"] = kept
    doc["site"]["updatedAt"] = TODAY

    # 2) 빈 카테고리 3곳 제거
    cats_before = len(doc["categories"])
    doc["categories"] = [c for c in doc["categories"] if c["id"] not in EMPTY_CATS]
    for part in doc["parts"]:
        filters = []
        for f in part.get("filters", []):
            if f["id"] in EMPTY_CATS:
                continue
            if "cats" in f:
                f["cats"] = [c for c in f["cats"] if c not in EMPTY_CATS]
            filters.append(f)
        if "filters" in part:
            part["filters"] = filters

    # 검증: 남는 상품의 카테고리·파트가 모두 남아 있고, 빈 카테고리 0곳
    remaining_cat_ids = {c["id"] for c in doc["categories"]}
    used_cats = {p["category"] for p in kept}
    missing = used_cats - remaining_cat_ids
    if missing:
        raise SystemExit(f"상품이 쓰는데 남은 categories에 없는 카테고리: {sorted(missing)}")
    empty_left = sorted(
        c["id"] for c in doc["categories"] if c["id"] != "all" and c["id"] not in used_cats
    )
    if empty_left:
        raise SystemExit(f"여전히 빈 카테고리: {empty_left}")
    used_parts = {p["part"] for p in kept}
    if used_parts != {p["id"] for p in doc["parts"] if p["id"] != "all"}:
        raise SystemExit(f"파트 불일치: 상품 사용 {sorted(used_parts)}")
    filter_cats = {c for p in doc["parts"] for f in p.get("filters", []) for c in f.get("cats", [])}
    if filter_cats != used_cats:
        raise SystemExit(f"필터 cats 불일치: {sorted(filter_cats ^ used_cats)}")

    # 3) 가격 이력 정리
    hp = hist["products"]
    removed_hist = [pid for pid in computed if pid in hp]
    for pid in computed:
        hp.pop(pid, None)
    if len(hp) != 58 or any(k not in {p["id"] for p in kept} for k in hp):
        raise SystemExit("price-history 정합성 오류")
    hist["meta"]["note"] = (
        f"r81({TODAY}) — 18일 이상 지난(priceCheckedAt < {CUTOFF}) 상품 24종(쿠팡 12·토스 12)과 "
        "그 가격 이력을 함께 제거(82→58종). 빈 카테고리 3곳(shake·bar·bagel) 숨김."
    )

    # 4) 이미지 확인 (남는 58종과 공유 없는지)
    kept_imgs = {p.get("image") for p in kept if p.get("image")}
    rem_imgs = [p.get("image") for p in removed if p.get("image")]
    if len(rem_imgs) != 24 or len(set(rem_imgs)) != 24:
        raise SystemExit(f"제거 이미지 목록 이상: {len(rem_imgs)} / 고유 {len(set(rem_imgs))}")
    shared = set(rem_imgs) & kept_imgs
    if shared:
        raise SystemExit(f"남는 상품과 공유하는 이미지: {sorted(shared)}")
    for rel in rem_imgs:
        if not (ROOT / rel).exists():
            raise SystemExit(f"이미지 파일 없음: {rel}")

    print(f"제거 {len(removed)}종 (쿠팡 {sum(p['platform']=='coupang' for p in removed)} · 토스 {sum(p['platform']=='toss' for p in removed)}) → 남는 {len(kept)}종")
    from collections import Counter
    print("  파트 분포:", dict(Counter(p["part"] for p in kept)))
    print("  카테고리 분포:", dict(Counter(p["category"] for p in kept)))
    print(f"categories {cats_before} → {len(doc['categories'])} (제거: {EMPTY_CATS})")
    print("  parts 필터:", {p["id"]: [f["id"] for f in p.get("filters", [])] for p in doc["parts"] if p.get("filters")})
    print(f"price-history 제거 {len(removed_hist)}건 → {len(hp)}건")
    print(f"이미지 삭제 대상 {len(rem_imgs)}개")

    if dry:
        print("[dry-run] 파일 쓰지 않음")
        return

    DATA.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    HIST.write_text(json.dumps(hist, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    write_js(doc)

    for rel in rem_imgs:
        (ROOT / rel).unlink()

    idx = INDEX.read_text(encoding="utf-8")
    if "82종" not in idx:
        raise SystemExit("index.html에 82종 표기가 없음")
    idx = idx.replace("82종", "58종")
    idx = idx.replace(OLD_BUILD, BUILD)
    idx = idx.replace("og-image-r80.png", "og-image-r81.png")
    INDEX.write_text(idx, encoding="utf-8")

    sw = SW.read_text(encoding="utf-8")
    sw2 = re.sub(r'const SW_BUILD = "[^"]+"', f'const SW_BUILD = "{BUILD}"', sw)
    if sw2 == sw:
        raise SystemExit("sw.js SW_BUILD 갱신 실패")
    SW.write_text(sw2, encoding="utf-8")

    print(f"반영 완료 · 상품 {len(doc['products'])}종 · 캐시 {BUILD} · 이미지 {len(rem_imgs)}개 삭제")


if __name__ == "__main__":
    main()
