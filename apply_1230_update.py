# -*- coding: utf-8 -*-
"""2026-12-30 travel-code-hub data/deals.json 오전 9시 최신화
- 신규 ko 8건 (2026-12-30 09:10~09:25 KST 공식 페이지 실측·캡처):
  클룩 118469 엘리시안 스키 · 41323 도쿄 조이폴리스 · 4099 USH 1일 구매 시 2일째 무료
  트립 트리니티항공 얼리버드(KR-58409) · 조선호텔앤리조트 브랜드위크(KR-61524) · 위클리 숙소 대전 전라·충청(KR-24628) · 신규회원 코드 3종
  NOL World SAFE STAY(한국관광공사, 12/11~1/31)
- 만료(deadline < 2026-12-30) 항목 0건 → 삭제 없음. 132 → 140건.
"""
import json
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "deals.json"
TRIP_AFF = "Allianceid=11539907&SID=337265951&trip_sub3=D21686016"

d = json.loads(DATA.read_text(encoding="utf-8"))
deals = d["deals"]
ids = {x["id"] for x in deals}

NEW = [
    {
        "id": "ko-klook-118469",
        "lang": "ko", "brand": "klook", "cat": "tour", "region": "kr",
        "title": "서울 출발 엘리시안 스키·스노보드 & 썰매 당일 투어 — ₩54,400부터 (지정 옵션 50%↓)",
        "price": "₩54,400 부터", "discount": 50, "deadline": None,
        "period": "투어 12/30부터 · 24시간 전 무료 취소 · 예약 즉시 확정 · 50% 할인 종료일 미표기",
        "note": "4.8/5(3.8K) · 40K+ 명의 선택 · 클룩 초이스 · 서울 3곳 픽업(홍대 08:00·신세계 본점 08:30·동대문역사문화공원 08:50) · 약 12시간 · 스키복·장비·왕복 버스·보험·영어/중국어 직원 포함 · 베이직(무빙워크)·플러스+(리프트)·라이트·셔틀만 선택 · 지정 옵션 50% 할인(12/30 실측, 12/29 ₩56,900 → 12/30 ₩54,400) · 가격은 옵션·날짜별",
        "url": "https://www.klook.com/ko/activity/118469-elysian-ski-snowboard-day-tour-from-seoul/?aid=145590",
        "verified": "2026-12-30 09:13 KST",
    },
    {
        "id": "ko-klook-41323",
        "lang": "ko", "brand": "klook", "cat": "ticket", "region": "jp",
        "title": "도쿄 조이폴리스 1일 패스포트 — ₩25,800 (₩32,300에서 20%↓)",
        "price": "₩25,800", "was": "₩32,300", "discount": 20, "deadline": "2027-03-31",
        "period": "2027-03-31까지 유효 · 바우처 교환 전 무료 취소 · 예약 즉시 확정",
        "note": "4.4/5(4.2K) · 200K+ 명의 선택 · 오다이바 DECKS 도쿄 비치 3~5F 실내 테마파크 · ₩6,500 할인(12/30 실측) · 2027-01-21(목) 휴무 안내 · 6세 미만 무료(FAQ) · 유리카모메 다이바·텔레포트역 도보 5분",
        "url": "https://www.klook.com/ko/activity/41323-tokyo-joypolis/?aid=145590",
        "verified": "2026-12-30 09:15 KST",
    },
    {
        "id": "ko-klook-4099",
        "lang": "ko", "brand": "klook", "cat": "ticket", "region": "global",
        "title": "유니버설 스튜디오 할리우드 — 1일 구매 시 2일째 무료 (₩116,700)",
        "price": "₩116,700 (2일 입장)", "discount": None, "deadline": None,
        "period": "지정일 유효 · 액티비티 날짜 전 무료 취소 · 예약 즉시 확정",
        "note": "4.8/5(6.1K) · 300K+ 명의 선택 · 1일 일반 입장권 ₩116,700, '1일 구매 시 추가 1일 무료' 2일 입장도 ₩116,700(12/30 실측) · 슈퍼 닌텐도 월드·해리 포터·스튜디오 투어 · 12/31 EVE(새벽 02:00까지) 별도 · 익스프레스 ₩230,600~",
        "url": "https://www.klook.com/ko/activity/4099-universal-studios-hollywood-ticket-los-angeles/?aid=145590",
        "verified": "2026-12-30 09:16 KST",
    },
    {
        "id": "ko-trip-trinity-earlybird",
        "lang": "ko", "brand": "trip", "cat": "flight", "region": "global",
        "title": "트리니티항공 얼리버드 단독특가 라이브 — 항공 50%·항공+호텔 50%·호텔 20% 선착순 (12/28~1/3)",
        "price": "최대 50% 할인 (최대 10만원)", "discount": 50, "deadline": "2027-01-03",
        "period": "프로모션 2026-12-28~2027-01-03 · 쿠폰 ~2027-01-03 23:59 · 탑승 ~2027-10-30 · 앱·KRW 결제",
        "note": "공식 약관 KR-58409 실측(12/30) · 11시부터 순차 오픈: 항공 50%(최대 10만원)·항공+호텔 50%(최대 10만원)·라이브 호텔 20%(최대 5만원)·일본 eSIM 50%(최대 2,000원)·국내 렌터카 50%(최대 18,000원) · 상시 쿠폰: 항공 10%(최대 5만원)·항공 8%(최대 2만원)·호텔 10%(최대 5만원)·소노호텔 20%(최대 5만원)·항공+호텔 10%(최대 5만원) · 회원 ID당 1회·선착순 소진 시 마감 · 한국 출발 국제선",
        "url": f"https://kr.trip.com/sale/w/tohcpwz8pbucm15l/26winterbrandingtw.html?locale=ko-KR&{TRIP_AFF}",
        "verified": "2026-12-30 09:18 KST",
    },
    {
        "id": "ko-trip-josun-brandweek",
        "lang": "ko", "brand": "trip", "cat": "stay", "region": "kr",
        "title": "조선호텔앤리조트 브랜드위크 — 최대 30% + 2만·3만원 앱 쿠폰 (12/21~1/3)",
        "price": "최대 30% 할인", "discount": 30, "deadline": "2027-01-03",
        "period": "프로모션 2026-12-21~2027-01-03 · 숙박 ~2027-04-30 · 앱 예약·KRW 결제",
        "code": "WGTNLASKNGH · GZBNYAGVHCV",
        "code_note": "[App] 15만원↑ 2만원 · 30만원↑ 3만원",
        "note": "공식 약관 KR-61524 실측(12/30) · 웨스틴조선 서울·레스케이프 서울 명동·조선 팰리스 서울 강남·그랜드 조선 부산 등 · [App] 15만원↑ 2만원 쿠폰(WGTNLASKNGH) · [App] 30만원↑ 3만원 쿠폰(GZBNYAGVHCV) · 선착순 쿠폰 놓치면 최대 10% 즉시 할인 · 수영장 추가 이용 특전 · 쿠폰은 첫 예약·선착순 조기 마감",
        "url": f"https://kr.trip.com/sale/w/rnih7exgozajsnqy/brand-hotel-josun.html?locale=ko-KR&{TRIP_AFF}",
        "verified": "2026-12-30 09:19 KST",
    },
    {
        "id": "ko-trip-weekly-jeonla",
        "lang": "ko", "brand": "trip", "cat": "stay", "region": "kr",
        "title": "위클리 숙소 대전 — 전라·충청 지역 호텔 최대 30% (12/28~1/3)",
        "price": "최대 30% 할인", "discount": 30, "deadline": "2027-01-03",
        "period": "프로모션 2026-12-28~2027-01-03 · 숙박 ~2027-06-30 · 호텔별 상이",
        "note": "공식 약관 KR-24628 실측(12/30) · 전라·충청 인기 호텔·리조트·펜션·티켓 · 호텔 3박 이상 5%(최대 18,500원)·첫 예약 10%(최대 13,000원) 쿠폰 즉시 발급 · 앱 예약·KRW 결제 · 선착순 조기 마감",
        "url": f"https://kr.trip.com/sale/w/24628/2025weeklyhealingchance.html?locale=ko-KR&{TRIP_AFF}",
        "verified": "2026-12-30 09:22 KST",
    },
    {
        "id": "ko-trip-newmember-codes",
        "lang": "ko", "brand": "trip", "cat": "flight", "region": "global",
        "title": "트립닷컴 신규회원 할인코드 — 항공 최대 22,000원·렌터카 8%·투어 6%",
        "price": "최대 22,000원 할인", "discount": None, "deadline": "2026-12-31",
        "period": "항공 코드 ~2026-12-31 · 렌터카·투어 코드 기간 미표기 · 앱·KRW 결제",
        "code": "TRIPFLIGHT26KR · TRIPCAR8 · TRIPNAVER",
        "code_note": "항공 22만원↑ 5,000원 / 55만원↑ 22,000원",
        "note": "트립닷컴 공식 할인코드 페이지 실측(12/30) · TRIPFLIGHT26KR 항공 첫 예약 22만원↑ 5,000원 / 55만원↑ 22,000원(~12/31) · TRIPCAR8 렌터카 첫 예약 최대 8% · TRIPNAVER 투어·티켓 최대 6%(신규 5% 최대 4,000원 병기) · 공항픽업 10%는 앱 전용 자동 발급 · 결제창 적용 여부는 미확인",
        "url": f"https://kr.trip.com/hot/promotions/Trip.com+%ED%95%A0%EC%9D%B8.html?locale=ko-KR&{TRIP_AFF}",
        "verified": "2026-12-30 09:24 KST",
    },
    {
        "id": "ko-nol-safestay",
        "lang": "ko", "brand": "nol", "cat": "stay", "region": "kr",
        "title": "한국관광공사 SAFE STAY — 부산·경남·여수·남원 숙소 50%, 서울·경기 20% (자동 적용)",
        "price": "숙박 최대 50% 할인", "discount": 50, "deadline": "2027-01-31",
        "period": "2026-12-11~2027-01-31 (쿠폰 소진 시 종료) · 숙박 ~2027-01-31 · 코드 없이 자동 적용",
        "note": "KTO×NOL World 공식 페이지 실측(12/30) · 전국 20개 SAFE STAY 숙소 · 부산·경남·여수·남원 50%(부산 광안리 샌드스테이 4.9 USD 51.81~·브로시스 호텔 남포동 USD 25.15~) · 서울·경기 20%(로얄스퀘어 서울 4.8 USD 92.52~·용인 에버랜드 홈브리지 4.8) · 결제 시 자동 할인 · NOL World 전용 쿠폰 표기",
        "url": "https://world.nol.com/en/articles/14188d14-ce50-48ed-a518-26e87e5a594e",
        "verified": "2026-12-30 09:21 KST",
    },
]

new_ids = {n["id"] for n in NEW}
assert not (new_ids & ids), new_ids & ids

# 새 ko 항목은 ko 블록 맨 앞(홈 첫 카드는 build가 GLP 유지) → deals 배열 맨 앞에 삽입
d["deals"] = NEW + deals
d["updated"] = "2026-12-30"
DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")

from collections import Counter
c = Counter(x["lang"] for x in d["deals"])
print("ok", len(d["deals"]), "deals", dict(c))
print("expired (deadline < 2026-12-30):", [x["id"] for x in d["deals"] if x.get("deadline") and x["deadline"] < "2026-12-30"])
