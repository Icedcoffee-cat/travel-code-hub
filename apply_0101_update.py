# -*- coding: utf-8 -*-
"""2027-01-01 09:00 KST travel-code-hub data/deals.json 갱신 (새해 만료 정리 + 1월 쿠폰 반영)

[만료 삭제 16건] deadline 2026-12-31 이고 공식 연장 확인 불가
- ko 6: ko-trip-newmember-codes · ko-klook-eutour20 · ko-klook-pt-tours ·
        ko-klook-japan-winter5 · ko-klook-jp-hotel7 · ko-nol-ngongping
- en 2: en-klook-eutour20 · en-klook-japan-winter5
- zh 4: zh-klook-6257 · zh-klook-eutour20 · zh-klook-3328 · zh-klook-86237
- ja 2: ja-klook-eutour20 · ja-klook-japan-winter5
- th 1: th-klook-eutour20
- pt 1: pt-klook-eutour20

[갱신 4건] 2027-01-01 실측으로 계속 판매/할인 확인
- ko-trip-40017785 : 109원(50%) → 108원~ (타임 특가 진행 중, 종료일 페이지 미표기) · deadline 해제
- ko-klook-439653  : 115,825원(53%) → 121,637원~ 30일 내 최저가 (연말 세일 종료) · deadline 해제
- ko-klook-8590    : 51,900원(30%) → 73,500원~ (30% 할인 종료, 정상가) · deadline 해제
- ko-klook-2128    : 15% 코드(KLKSHDLDEC) 종료 → 10일 전 예약 시 최대 10% 조기예약 할인 76,600원~ · code 제거

[신규 5건] 2027-01-01 09:05~09:41 KST 클룩 공식 쿠폰센터(klook.com/ko/deals) 실측 + 세시간전 공식 메일/공지
1. ko-klook-3hours-coupons : 세시간전 전용 클룩 쿠폰 3종 세시간전2701/2702/2703 (1/1~3/31 · 월 1회 · 예산 소진 시 종료)
2. ko-klook-10offoap       : 오사카 주유패스 10% 할인 코드 10OFFOAP
3. ko-klook-kr30offeuropcar: 유로카 렌터카 30% 할인 (최대 9만원 · 25만원↑ · 등록·유효 2027-01-08 23:59 · 픽업 12/22~2/28)
4. ko-klook-mc22offhotel   : Mastercard 결제 시 $250↑ 호텔 22% 할인 (최소 KRW 332,833)
5. ko-klook-hertz15        : Hertz 렌터카 15% 할인 (최대 USD 50)
"""
import json
import shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "deals.json"
BAK = ROOT / "data" / "deals.json.bak-pre-0101"

if not BAK.exists():
    shutil.copy2(DATA, BAK)

d = json.loads(DATA.read_text(encoding="utf-8"))
deals = d["deals"]
by_id = {x["id"]: x for x in deals}

REMOVE = [
    "ko-trip-newmember-codes", "ko-klook-eutour20", "ko-klook-pt-tours",
    "ko-klook-japan-winter5", "ko-klook-jp-hotel7", "ko-nol-ngongping",
    "en-klook-eutour20", "en-klook-japan-winter5",
    "zh-klook-6257", "zh-klook-eutour20", "zh-klook-3328", "zh-klook-86237",
    "ja-klook-eutour20", "ja-klook-japan-winter5",
    "th-klook-eutour20",
    "pt-klook-eutour20",
]
missing = [r for r in REMOVE if r not in by_id]
assert not missing, missing
assert all((by_id[r].get("deadline") or "") <= "2026-12-31" for r in REMOVE), "만료 아님"

# ── 갱신 ─────────────────────────────────────────────
u = by_id["ko-trip-40017785"]
u.update({
    "title": "중국 대륙·홍콩·마카오 5G eSIM — 1일 매일 0.5GB 108원~ (타임 특가 진행 중)",
    "price": "108원~",
    "was": "218원",
    "discount": 50,
    "deadline": None,
    "period": "타임 특가 진행 중(1/1 실측 · 종료일 페이지 미표기) · 1일 매일 0.5GB 108원 · 지정 패키지 예약 시 50% 할인 · 지정 옵션 5%↓",
    "note": "2027-01-01 09:14 KST 재실측 · 4.6/5(리뷰 8.4만) · 중국 China Mobile·Unicom / 홍콩 CSL·SmarTone / 마카오 CTM 5개 통신사 · IP 마카오 · 핫스팟·QR 코드·24시간 기준 · 예약일부터 90일 유효 · 오늘부터 이용 가능 · 1일 전 00:00까지 무료 취소 · 매일 0.5GB 소진 후 384kbps · 페이지 상단 '지정된 패키지 예약 시 50% 할인·5% 할인' 문구 유지",
    "verified": "2027-01-01 09:14 KST",
})

u = by_id["ko-klook-439653"]
u.update({
    "title": "오사카 난바 오리엔탈 호텔 — 1박 121,637원~ (30일 내 최저가)",
    "price": "₩121,637~",
    "was": None,
    "discount": None,
    "deadline": None,
    "period": "1/1 실측 30일 내 최저가 · 1/25 1박 기준 · 잔여 객실에 따라 변동",
    "note": "2027-01-01 09:22 KST 재실측 · 4.6/5(후기 2K+) · 23㎡ 퀸베드 1개 · 조식 불포함·환불 불가 · 웰컴 라운지(사케·스낵)·무료 세탁 · 닛폰바시역 300m·난바역 500m·도톤보리 도보권 · 연말 53% 특가(115,825원)는 12/31 종료되어 정상 요금으로 갱신",
    "verified": "2027-01-01 09:22 KST",
})

u = by_id["ko-klook-8590"]
u.update({
    "title": "오사카 스트리트 고카트 60분 체험 · 신세카이점 — ₩73,500~",
    "price": "₩73,500~",
    "was": None,
    "discount": None,
    "deadline": None,
    "period": "1/1 실측 정상가 · 이용 1/1~1/31 · 16:30 이후 출발은 요금 상이",
    "note": "2027-01-01 09:20 KST 재실측 · 4.8(2.4K) · 50K+ 선택 · 예약 즉시 확정 · 24h 전 무료 취소 · 국제운전면허증(제네바 협약) 필수 · 30% 할인은 12/31 종료 · 삼성 Visa 결제 쿠폰(SSVISAACTR20 · ₩133,133 이상 ₩26,627 할인)으로 추가 할인 가능",
    "verified": "2027-01-01 09:20 KST",
})

u = by_id["ko-klook-2128"]
u.update({
    "title": "상하이 디즈니랜드 1일 티켓 — 10일 전 예약 시 최대 10% 할인 76,600원~",
    "price": "₩76,600~",
    "was": "₩78,000",
    "discount": 10,
    "deadline": None,
    "period": "1/1 실측 · 10일 전 예약 시 최대 10% 할인(일반가 ₩78,000) · 1일권 1장 기준",
    "note": "2027-01-01 09:21 KST 재실측 · 4.8(25.8K) · 1M+ 선택 · 즉시 확정 · 10주년·주토피아 랜드 · 취소 불가 · 12/31 만료된 15% 코드(KLKSHDLDEC)는 삭제하고 현재 조기예약 할인으로 갱신 · 2일권 ₩141,500~ · 1/1부터 클룩 쿠폰센터에 상하이·홍콩·마카오 호텔 할인 쿠폰 별도 게시",
    "verified": "2027-01-01 09:21 KST",
})
u.pop("code", None)
u.pop("code_note", None)

# 파리지앵 에펠탑: 1/1까지 휴무 → 1/2 재개 예정 문구 유지 + 재확인 필요 표기
for lid in ("ko-klook-4914", "en-klook-4914", "zh-klook-4914", "ja-klook-4914", "th-klook-4914", "pt-klook-4914"):
    it = by_id[lid]
    it["verified"] = "2027-01-01 KST · 클룩 KR 페이지 재확인(폐쇄 기간)"
    it["note"] = it["note"].rstrip(" ·") + " · 2027-01-02 예약 재개 여부는 1/2 재확인 필요"

# ── 신규 (ko) ────────────────────────────────────────
NEW = [
    {
        "id": "ko-klook-3hours-coupons",
        "lang": "ko", "brand": "klook", "cat": "tour", "region": "global",
        "title": "클룩 전용 할인쿠폰 3종 — 5만·10만·20만원 이상 결제 시 2천·3천·7천원 할인 (1/1~3/31)",
        "price": "최대 7,000원 할인",
        "discount": 7,
        "deadline": "2027-03-31",
        "period": "사용 2027-01-01 00:00~2027-03-31 23:59 · 1계정 월 1회 · 예산 소진 시 조기 종료",
        "code": "세시간전2701 · 세시간전2702 · 세시간전2703",
        "code_note": "2701 5만원↑ 2천원 · 2702 10만원↑ 3천원 · 2703 20만원↑ 7천원 · 클룩 쿠폰 등록 후 결제 시 적용",
        "note": "세시간전 공지(프로모션 470)·1/1 15:20 세시간전 메일 실측 · 클룩 전 상품 대상 금액권 쿠폰 3종 · 세시간전 제휴링크를 거쳐야 적용되는 전용 코드(이 허브 링크는 클룩 공식 쿠폰 페이지로 연결 — 세시간전 경유 링크는 스튜디오 로그인 세션 만료로 1/1 미생성, 1/2 생성 예정) · 타 쿠폰과 중복 불가 · 코드별 잔여 예산 소진 시 종료 · 4/1부터 세시간전 클룩 수익률 상향(투어&관람 6.5%·유럽 14%)도 진행",
        "url": "https://www.klook.com/ko/deals/?aid=145590",
        "verified": "2027-01-01 09:05 KST · 세시간전 공지·메일 실측",
    },
    {
        "id": "ko-klook-10offoap",
        "lang": "ko", "brand": "klook", "cat": "ticket", "region": "jp",
        "title": "오사카 주유패스 10% 할인쿠폰 — 코드 10OFFOAP",
        "price": "10% 할인",
        "discount": 10,
        "deadline": None,
        "period": "클룩 쿠폰센터 게시(1/1 확인) · 최소 구매 금액 없음 · 유효기간은 등록 후 쿠폰함에서 확인",
        "code": "10OFFOAP",
        "code_note": "오사카 주유패스(Osaka Amazing Pass) 10% 할인 · 쿠폰 등록 후 결제 시 적용 · 결제창 적용 미확인",
        "note": "2027-01-01 09:09 KST 클룩 공식 쿠폰센터(일본 상품 쿠폰코드 목록) 실측 · 오사카 주유패스 전용 코드 · 무료 입장 시설 40곳 이상 포함 상품 · 쿠폰 등록 후 결제 화면에서 할인 적용 여부 확인 필요",
        "url": "https://www.klook.com/ko/activity/82312-amazing-pass-osaka/?aid=145590",
        "verified": "2027-01-01 09:09 KST",
    },
    {
        "id": "ko-klook-kr30offeuropcar",
        "lang": "ko", "brand": "klook", "cat": "stay", "region": "eu",
        "title": "유로카(Europcar) 렌터카 30% 할인 — 코드 KR30OFFEUROPCAR (최대 9만원)",
        "price": "30% 할인 (최대 9만원)",
        "discount": 30,
        "deadline": "2027-01-08",
        "period": "쿠폰 등록·유효 2027-01-08 23:59까지 · 픽업·반납 2026-12-22~2027-02-28 · 최소 결제 ₩250,000",
        "code": "KR30OFFEUROPCAR",
        "code_note": "유로카 렌터카 30% 할인 · 최대 9만원 · 최소 결제 25만원 · 결제창 적용 미확인",
        "note": "2027-01-01 09:09 KST 클룩 쿠폰센터 '사용방법' 팝업 실측(유효기간·적용 상품·이용약관 직접 확인) · 유럽 렌터카 전용 · 쿠폰은 2027-01-08 23:59까지 등록·사용, 대여 기간은 2026-12-22~2027-02-28 사이 픽업·반납분 · 최대 할인 9만원",
        "url": "https://www.klook.com/ko/deals/?coureg=1033&aid=145590",
        "verified": "2027-01-01 09:09 KST",
    },
    {
        "id": "ko-klook-mc22offhotel",
        "lang": "ko", "brand": "klook", "cat": "stay", "region": "global",
        "title": "Mastercard 결제 시 호텔 22% 할인 — 코드 MC22OFFHOTEL (5만원 상당 이상)",
        "price": "22% 할인",
        "discount": 22,
        "deadline": None,
        "period": "클룩 쿠폰센터 게시(1/1 확인) · 최소 결제 ₩332,833(약 $250) · 기간은 등록 후 쿠폰함에서 확인",
        "code": "MC22OFFHOTEL",
        "code_note": "Mastercard 결제 전용 결제수단 쿠폰 · 결제창 적용 미확인",
        "note": "2027-01-01 09:09 KST 클룩 쿠폰센터 결제수단 쿠폰 목록 실측 · Mastercard로 결제해야 적용 · 최소 결제 금액 ₩332,833 · 호텔 예약 전용 · 타 쿠폰 중복 불가",
        "url": "https://www.klook.com/ko/hotels/?aid=145590",
        "verified": "2027-01-01 09:09 KST",
    },
    {
        "id": "ko-klook-hertz15",
        "lang": "ko", "brand": "klook", "cat": "stay", "region": "global",
        "title": "Hertz 렌터카 15% 할인 — 코드 CARRENTALHERTZ (최대 USD 50)",
        "price": "15% 할인 (최대 USD 50)",
        "discount": 15,
        "deadline": None,
        "period": "클룩 쿠폰센터 게시(1/1 확인) · 최소 구매 금액 없음 · 기간은 등록 후 쿠폰함에서 확인",
        "code": "CARRENTALHERTZ",
        "code_note": "Hertz 렌터카 15% 할인 · 최대 USD 50 · 결제창 적용 미확인",
        "note": "2027-01-01 09:09 KST 클룩 쿠폰센터 렌터카 쿠폰 목록 실측 · Hertz 전 지점 대상 · 최대 50달러까지 할인 · 쿠폰 등록 후 결제 시 적용",
        "url": "https://www.klook.com/ko/deals/?coureg=1004&aid=145590",
        "verified": "2027-01-01 09:09 KST",
    },
]

for it in NEW:
    assert it["id"] not in by_id, it["id"]

head = [x for x in deals if x["id"] == "ko-glp-mastercard-2plus1"]
second = [x for x in deals if x["id"] == "ko-trip-winter-half"]
minda = [x for x in deals if x["id"] == "ko-3ha-minda-3hours"]
assert len(head) == 1 and len(second) == 1 and len(minda) == 1
used = {head[0]["id"], second[0]["id"], minda[0]["id"]} | set(REMOVE)
rest = [x for x in deals if x["id"] not in used]
ordered = head + second + [NEW[0]] + minda + NEW[1:] + rest

assert len(ordered) == 130, len(ordered)
assert len({x["id"] for x in ordered}) == 130
assert len({x["url"] for x in ordered if x["lang"] == "ko"}) == len([x for x in ordered if x["lang"] == "ko"])

d["deals"] = ordered
d["updated"] = "2027-01-01"
DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")

print("ok", len(ordered), "deals", dict(Counter(x["lang"] for x in ordered)))
print("removed", len(REMOVE), "added", len(NEW))
print("top6:", [(i, x["id"]) for i, x in enumerate(ordered[:6])])
print("remaining deadline<=2026-12-31:", [x["id"] for x in ordered if (x.get("deadline") or "") <= "2026-12-31"])
