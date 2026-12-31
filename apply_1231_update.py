# -*- coding: utf-8 -*-
"""2026-12-31 09:00 KST travel-code-hub data/deals.json 갱신
- 신규 ko 1건: ko-3ha-minda-3hours — 세시간전 프로모션 469 [민다] 한인민박 세시간전 전용 시크릿 할인쿠폰 (코드 3hours, 3% 할인, ~2027-02-28)
- 제휴 링크: https://3ha.in/r/1216051 (2026-12-31 09:18 KST 세시간전 스튜디오에서 Travel Archive AID 165840으로 생성 · 라벨 '3hours 한인민박 쿠폰 1231')
- 위치: ko-glp-mastercard-2plus1(홈 첫 카드) · ko-trip-winter-half(2번째) 바로 뒤 3번째
- 건수 140 → 141 유지 외 변화 없음
"""
import json
import shutil
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "deals.json"
BAK = ROOT / "data" / "deals.json.bak-pre-1231"

if not BAK.exists():
    shutil.copy2(DATA, BAK)

d = json.loads(DATA.read_text(encoding="utf-8"))
deals = d["deals"]

NEW_ID = "ko-3ha-minda-3hours"
assert NEW_ID not in {x["id"] for x in deals}, "already added"

item = {
    "id": NEW_ID,
    "lang": "ko",
    "brand": "3hours",
    "cat": "stay",
    "region": "global",
    "title": "민다 한인민박 세시간전 전용 시크릿 할인쿠폰 — 코드 3hours, 한인민박 3% 할인 (~2027-02-28)",
    "price": "한인민박 3% 할인",
    "discount": 3,
    "deadline": "2027-02-28",
    "period": "사용 기간 2026-12-30~2027-02-28 · 체크인 기간 제한 없음 · 최소 결제·최대 할인 제한 없음",
    "code": "3hours",
    "code_note": "민다 로그인 → 마이민다 → 나의 쿠폰 → 쿠폰 등록하기 → 3hours 입력 후 사용",
    "note": "세시간전 스튜디오 프로모션 469 실측(12/31 09:12) · 한인민박 3% 할인 · 최소 결제·최대 할인 제한 없어 100만원 예약 시 3만원 할인 · 일부 숙소 쿠폰 적용 불가 · 타 쿠폰 중복 불가 · 쿠폰 사용 기간 내 예약 시 체크인 날짜 무관 · 세시간전 제휴링크와 함께 소개 필수 · 링크는 민다 장기숙박 추천 숙소 페이지",
    "url": "https://3ha.in/r/1216051",
    "verified": "2026-12-31 09:12 KST · 세시간전 스튜디오 실측",
}

first = [x for x in deals if x["id"] == "ko-glp-mastercard-2plus1"]
second = [x for x in deals if x["id"] == "ko-trip-winter-half"]
assert len(first) == 1 and len(second) == 1
rest = [x for x in deals if x["id"] not in (first[0]["id"], second[0]["id"])]
ordered = first + second + [item] + rest
assert len(ordered) == 141, len(ordered)

d["deals"] = ordered
d["updated"] = "2026-12-31"
DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")

c = Counter(x["lang"] for x in d["deals"])
print("ok", len(d["deals"]), "deals", dict(c))
print("position:", [(i, x["id"]) for i, x in enumerate(d["deals"][:5])])
