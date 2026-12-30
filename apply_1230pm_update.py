# -*- coding: utf-8 -*-
"""2026-12-30 13:26 KST travel-code-hub data/deals.json 갱신
- ko-trip-winter-half(트립닷컴 '요즘은 다 트립이야, 할인도 다 반값이야') 공식 페이지·쿠폰 약관 직접 실측으로 내용 업그레이드
- 위치: ko-glp-mastercard-2plus1(홈 첫 카드) 바로 다음으로 이동
- 건수 변화 없음(140건 유지), 만료 삭제 없음
"""
import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "deals.json"

d = json.loads(DATA.read_text(encoding="utf-8"))
deals = d["deals"]
by_id = {x["id"]: x for x in deals}
item = by_id["ko-trip-winter-half"]

item.update({
    "title": "요즘은 다 트립이야, 할인도 다 반값이야 — 매일 11시 50% 쿠폰 3종·10% 쿠폰 4종 선착순 (~1/24)",
    "price": "최대 50% 할인 (최대 10만원)",
    "discount": 50,
    "deadline": "2027-01-24",
    "period": "프로모션 2026-11-16~2027-01-24 · 매일 오전 11시 선착순 · 50%·10% 쿠폰 유효기간 ~12/31 · 탑승·숙박 ~2027-08-31 · 앱·KRW 결제",
    "code": "SNAZPAGWKQJ · GTHPAHKPRW",
    "code_note": "액티비티 10% 최대 12,000원 · 숙소 5,000원 할인(앱 전용·5,001원 이상)",
    "note": "공식 페이지·쿠폰 약관 KR-55511 실측(12/30 13:26) · 매일 11시 선착순 3종(13:26 발급 소진): 항공권 50%(국제선 전용·최대 10만원)·숙소 50%(전 세계 모든 호텔·최대 10만원)·항공+호텔 50%(최대 10만원·~1/24) · 반값 놓쳤을 때 4종: 항공권 10%(최대 3만원)·숙소 10%(최대 3만원)·항공+호텔 10%(10만원 할인)·숙소 만원 할인(10만원 이상 예약·ID당 3회) · 매주 수요일 11시 항공권 10%(최대 5만원) · 지금 바로 쓰는 코드: 액티비티 10% 최대 12,000원(SNAZPAGWKQJ·~2027-01-01 00:59)·숙소 5,000원 할인(GTHPAHKPRW·5,001원 이상·앱 전용·ID당 3회·~1/24) · 시크릿 쿠폰 호텔 20%(최대 5만원·최근 15일 항공 예약자·~12/31) · 회원 ID당 1회(숙소 만원·5천원 코드는 3회)·1주문 1쿠폰 중복 불가·선착순 · USJ 1일권 1+1 99,065원 판매 중",
    "verified": "2026-12-30 13:26 KST · 트립닷컴 실측",
})

first = by_id["ko-glp-mastercard-2plus1"]
rest = [x for x in deals if x["id"] not in (first["id"], item["id"])]
ordered = [first, item] + rest
assert len(ordered) == 140, len(ordered)

d["deals"] = ordered
d["updated"] = "2026-12-30"
DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")

c = Counter(x["lang"] for x in d["deals"])
print("ok", len(d["deals"]), "deals", dict(c))
print("position:", [(i, x["id"]) for i, x in enumerate(d["deals"][:4])])
