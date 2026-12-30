# -*- coding: utf-8 -*-
"""2026-12-29 travel-code-hub data/deals.json 즉시 최신화
- 정정: 56518 6개 언어(1인 ₩33,000·최소 2인·2인 ₩66,000 — 12/29 KR 실측), ko-trip-winter-half(12/29 공식 페이지 재확인)
- 신규 ko 9건: 클룩 제휴 포털 공개 코드 7종 + 트립닷컴 eSIM 40017785 + 클룩 난바 오리엔탈 호텔 439653
- 신규 zh 1건: 클룩 오크밸리 스키 6257 (12/28 HK 실측)
"""
import json
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "deals.json"

d = json.loads(DATA.read_text(encoding="utf-8"))
deals = d["deals"]
by_id = {x["id"]: x for x in deals}

# ---------- 56518 정정 (6개 언어) ----------
by_id["ko-klook-56518"].update({
    "title": "스튜디오시티 실내 워터파크 — [1+1] 윈터 시즌 실내 구역 1인 33,000원 (최소 2인)",
    "price": "₩33,000~/1인 (2인 ₩66,000)",
    "was": "₩66,000",
    "discount": 50,
    "period": "기간·수량 한정 1+1 · 최소 2인 구매 · 지정 날짜 유효 · 취소 불가 · 예약 즉시 확정",
    "note": "4.7(2.3K) · 100K+ 명의 선택 · [1+1 프로모션] 윈터 시즌 티켓(실내 구역) 일반가 ₩66,000 → 1인 ₩33,000, 인원수 최소 2명 구매 필수(2인 총 ₩66,000 · 12/29 실측) · 스탠다드 티켓(실내+실외, 30% 플래시) ₩65,900 → ₩46,100 · 겨울 시즌 티켓(실내 구역) 단품 ₩42,800 · 실내 연중 30° · 1+1 예약 가능일 12/30·31, 1/1·2·3·16(₩33,000) · 12/30(수) 영업 확인 · 운영 시각은 페이지 미표기",
    "verified": "2026-12-29 09:52 KST",
})
by_id["en-klook-56518"].update({
    "title": "Studio City Water Park, Macau — [1+1] Winter Season Indoor Ticket (₩33,000/person, min. 2)",
    "period": "Limited-time & limited-quantity 1+1 · Minimum 2 people · Fixed date · Non-refundable · Instant confirmation",
    "note": "4.7 (2.3K reviews) · 100K+ booked · Klook KR page (checked 29 Dec 2026): [1+1 Winter Season – Indoor Area] list price ₩66,000 → ₩33,000 per person; minimum 2 people per booking (2 people = ₩66,000 total) · Standard ticket (indoor + outdoor, 30% flash sale) ₩65,900 → ₩46,100 · Winter indoor-only single ticket ₩42,800 · Space-themed indoor area kept at 30°C all year round · 1+1 bookable dates: 30–31 Dec, 1–3 Jan, 16 Jan · Open on 30 Dec 2026 (Wed) · Opening hours not listed on the page · Check the English page for live price",
    "verified": "2026-12-29 09:52 KST · Klook KR page",
})
by_id["zh-klook-56518"].update({
    "title": "澳門新濠影滙水上樂園 — [1+1] 冬季室內區門票（每人 ₩33,000・最少 2 人）",
    "period": "期間及數量限定 1+1 · 最少購買 2 人 · 指定日期有效 · 不可取消 · 即時確認",
    "note": "4.7（2.3K 則評價）· 100K+ 人參加過 · 韓國站標價（2026-12-29 查核）：[1+1 冬季門票－室內區] 原價 ₩66,000 → 每人 ₩33,000，最少購買 2 人（2 人共 ₩66,000）· 標準門票（室內＋室外，30% 快閃）₩65,900 → ₩46,100 · 冬季室內區單票 ₩42,800 · 太空主題室內區全年維持 30°C · 1+1 可預約日期：12/30–31、1/1–3、1/16 · 12/30（三）確認開放 · 營運時間頁面未標示 · 實際價格請於繁體中文頁面查看",
    "verified": "2026-12-29 09:52 KST · Klook 韓國站",
})
by_id["ja-klook-56518"].update({
    "title": "スタジオ・シティ・ウォーターパーク（マカオ）—【1+1】ウィンターシーズン屋内エリア（1人 ₩33,000・最低2人）",
    "period": "期間・数量限定 1+1 · 最低2人から購入 · 指定日のみ有効 · 返金不可 · 即時確定",
    "note": "4.7（2.3K件）· 100K+ 件の予約 · 韓国ページ表示（2026-12-29 確認）：【1+1 プロモーション】ウィンターシーズンチケット（屋内エリア）通常 ₩66,000 → 1人 ₩33,000、最低2人購入必須（2人で計 ₩66,000）· スタンダードチケット（屋内＋屋外、30%フラッシュセール）₩65,900 → ₩46,100 · ウィンターシーズン屋内単券 ₩42,800 · 屋内エリアは年中30度 · 1+1 予約可能日：12/30・31、1/1〜3、1/16 · 12/30（水）営業確認 · 営業時間はページに記載なし · 料金は日本語ページで確認",
    "verified": "2026-12-29 09:52 KST · Klook 韓国ページ",
})
by_id["th-klook-56518"].update({
    "title": "สตูดิโอ ซิตี้ วอเตอร์พาร์ก มาเก๊า — ตั๋ว [1+1] ฤดูหนาว โซนในร่ม (₩33,000/คน · ขั้นต่ำ 2 คน)",
    "period": "1+1 จำกัดเวลาและจำนวน · ซื้อขั้นต่ำ 2 คน · ระบุวันที่ · ไม่คืนเงิน · ยืนยันทันที",
    "note": "4.7 (2.3K รีวิว) · 100K+ จองแล้ว · หน้าเว็บเกาหลี (ตรวจ 29 ธ.ค. 2026): [1+1 โปรโมชัน] ตั๋วฤดูหนาว โซนในร่ม ราคาปกติ ₩66,000 → ₩33,000 ต่อคน ต้องซื้อขั้นต่ำ 2 คน (2 คนรวม ₩66,000) · ตั๋วสแตนดาร์ด (โซนในร่ม+กลางแจ้ง ลด 30% แฟลชเซล) ₩65,900 → ₩46,100 · ตั๋วฤดูหนาวโซนในร่มแบบเดี่ยว ₩42,800 · โซนในร่มควบคุมอุณหภูมิ 30°C ตลอดปี · วันที่จองได้ 1+1: 30–31 ธ.ค., 1–3 ม.ค., 16 ม.ค. · เปิด 30 ธ.ค. (พุธ) · หน้าเว็บไม่ระบุเวลาเปิดทำการ · โปรดตรวจราคาในหน้าเว็บภาษาไทย",
    "verified": "2026-12-29 09:52 KST · Klook KR page",
})
by_id["pt-klook-56518"].update({
    "title": "Studio City Water Park, Macau — ingresso [1+1] Winter (área interna) — ₩33.000/pessoa (mín. 2)",
    "period": "1+1 por tempo e quantidade limitados · Mínimo de 2 pessoas · Data fixa · Sem reembolso · Confirmação imediata",
    "note": "4,7 (2,3 mil avaliações) · 100 mil+ reservas · Página coreana (verificado em 29/12/2026): [1+1 Winter Season – área interna] preço de tabela ₩66.000 → ₩33.000 por pessoa; mínimo de 2 pessoas por reserva (2 pessoas = ₩66.000 no total) · Ingresso Standard (interno + externo, flash sale de 30%) ₩65.900 → ₩46.100 · Ingresso individual de inverno (área interna) ₩42.800 · A área interna mantém 30°C o ano todo · Datas disponíveis no 1+1: 30–31/12, 1–3/01, 16/01 · Funciona em 30/12/2026 (quarta) · Horário não indicado na página · Confira o preço na página em inglês",
    "verified": "2026-12-29 09:52 KST · página Klook KR",
})

# ---------- 요즘은 다 트립이야: 12/29 공식 페이지 재확인 ----------
by_id["ko-trip-winter-half"].update({
    "title": "요즘은 다 트립이야, 할인도 다 반값이야 — 반값 항공·호텔 (매일 11시 선착순)",
    "note": "공식 페이지 확인(12/29): 프로모션 2026-11-16~2027-01-24 · 회원 대상 · 항공·호텔 할인쿠폰 선착순 소진 시 마감 · 항공 탑승 ~2027-08-31 · KRW 결제 · 시크릿 쿠폰 호텔 20%(최대 5만원, 최근 15일 항공 예약자·매일 11시·~12/31) · 보도 기준 매일 11시 국제선 최대 50%(최대 10만원)·인기 호텔 최대 50%(최대 10만원)·전 세계 호텔 10%(최대 3만원)",
    "verified": "2026-12-29 09:50 KST · 공식 페이지",
})

# ---------- 신규 ko 9건 ----------
NEW_KO = [
    {
        "id": "ko-klook-hotelonapp", "lang": "ko", "brand": "klook", "cat": "stay", "region": "global",
        "title": "클룩 앱 첫 숙소 예약 5% 할인 — 상시 코드 HOTELONAPP",
        "price": "5% 할인", "discount": 5,
        "period": "상시 (기간 미표기) · 앱 전용 · 첫 숙소 예약",
        "code": "HOTELONAPP",
        "code_note": "앱에서 첫 숙소 예약 시 5% 할인 · 앱 전용 · 클룩 제휴 포털 공개 코드 · 결제창 적용 미확인",
        "note": "클룩 제휴 포털 공개 쿠폰 코드(대한민국 필터 · 12/29 확인) · 앱 전용 · 코드 등록 후 결제 시 적용 · 1계정 1회 여부·결제창 적용 미확인 · 링크는 호텔 예시 페이지(갤럭시 마카오)",
        "url": "https://www.klook.com/ko/hotels/detail/490967-galaxy-hotel/?aid=145590",
        "verified": "2026-12-29 10:00 KST",
    },
    {
        "id": "ko-klook-buslaunch5", "lang": "ko", "brand": "klook", "cat": "stay", "region": "jp",
        "title": "일본 고속·관광버스 5% 할인쿠폰 — BUSLAUNCH5 (~2027-01-31)",
        "price": "5% 할인", "discount": 5, "deadline": "2027-01-31",
        "period": "쿠폰 ~2027-01-31 · 등록 후 결제 시 적용",
        "code": "BUSLAUNCH5",
        "code_note": "일본 버스 티켓 5% 할인 · 클룩 제휴 포털 공개 코드 · 결제창 적용 미확인",
        "note": "클룩 제휴 포털 공개 쿠폰 코드(대한민국 필터 · 12/29 확인) · 일본 고속·관광·공항버스 5% 할인 · 클룩 일본 버스 페이지(12/29 실측)에서 대상 노선 확인",
        "url": "https://www.klook.com/ko/japan-bus/?aid=145590",
        "verified": "2026-12-29 09:58 KST",
    },
    {
        "id": "ko-klook-takayama2800", "lang": "ko", "brand": "klook", "cat": "stay", "region": "jp",
        "title": "JR 다카야마·호쿠리쿠 패스 + 후쿠이 조이 패스 3,000엔 할인 — TAKAYAMA2800 (~2027-03-31)",
        "price": "3,000엔 할인 (~₩24,689)",
        "deadline": "2027-03-31",
        "period": "쿠폰 ~2027-03-31 · 등록 후 결제 시 적용",
        "code": "TAKAYAMA2800",
        "code_note": "JR 다카야마-호쿠리쿠 투어리스트 패스(5일) + 후쿠이 조이 패스 3,000엔 할인 · 클룩 제휴 포털 공개 코드 · 결제창 적용 미확인",
        "note": "클룩 제휴 포털 공개 쿠폰 코드(대한민국 필터 · 12/29 확인) · 상품 페이지(12/29) 쿠폰 표시 KRW24,689 할인 · 패스 ₩162,900~ · 4.8(4.4K) · 90K+ 명의 선택 · 후쿠이 조이 패스 무료 증정 프로모션 병행(재고 소진 시 종료)",
        "url": "https://www.klook.com/ko/activity/2969-5-day-jr-takayama-hokuriku-area-tourist-pass-jr-pass/?aid=145590",
        "verified": "2026-12-29 10:05 KST",
    },
    {
        "id": "ko-klook-jrbusan26", "lang": "ko", "brand": "klook", "cat": "ticket", "region": "jp",
        "title": "하우스텐보스 1일권 + JR 큐슈 왕복 승차권 5% 할인 — JRBUSAN26 (~2027-03-31)",
        "price": "5% 할인", "discount": 5,
        "deadline": "2027-03-31",
        "period": "쿠폰 ~2027-03-31 · 등록 후 결제 시 적용",
        "code": "JRBUSAN26",
        "code_note": "하우스텐보스 1일권 + JR 큐슈 왕복 승차권 5% 할인 · 클룩 제휴 포털 공개 코드 · 결제창 적용 미확인",
        "note": "클룩 제휴 포털 공개 쿠폰 코드(대한민국 필터 · 12/29 확인) · 후쿠오카 하카타역 출발 · 상품가 ₩91,400~ · 4.6(20) · 3K+ 명의 선택 · 왕복 특급열차(자유석)＋하우스텐보스 1일 패스포트",
        "url": "https://www.klook.com/ko/activity/221924-enjoy-huis-ten-bosch-ticket-round-trip-express-1-day-passport/?aid=145590",
        "verified": "2026-12-29 10:07 KST",
    },
    {
        "id": "ko-klook-jrwdelivery", "lang": "ko", "brand": "klook", "cat": "stay", "region": "jp",
        "title": "신칸센 당일 수하물 배송 6,000엔 할인 — JRWDELIVERY (~2027-03-31)",
        "price": "6,000엔 할인 (~₩49,378)",
        "deadline": "2027-03-31",
        "period": "쿠폰 ~2027-03-31 · 오사카·교토 ↔ 히로시마·하카타",
        "code": "JRWDELIVERY",
        "code_note": "신칸센 당일 수하물 배송 6,000엔 할인 · 클룩 제휴 포털 공개 코드 · 결제창 적용 미확인",
        "note": "클룩 제휴 포털 공개 쿠폰 코드(대한민국 필터 · 12/29 확인) · 상품 페이지(12/29) 쿠폰 표시 KRW49,378 할인 · 상품가 ₩41,122~(정가 ₩90,500) · 4.7(20) · 200+ 명의 선택 · 24시간 전 취소 가능 · 역 카운터 접수 후 목적지 역·호텔 당일 수령",
        "url": "https://www.klook.com/ko/activity/219194-same-day-delivery-west/?aid=145590",
        "verified": "2026-12-29 10:09 KST",
    },
    {
        "id": "ko-klook-hqhotel24", "lang": "ko", "brand": "klook", "cat": "stay", "region": "cn",
        "title": "주하이 헝친 지정 호텔 최대 USD24 할인 — HQHOTEL24 (~2027-02-14)",
        "price": "최대 $24 할인",
        "deadline": "2027-02-14",
        "period": "쿠폰 ~2027-02-14 · 최소 USD120 결제",
        "code": "HQHOTEL24",
        "code_note": "헝친 지정 호텔 최대 USD24 할인 · 클룩 제휴 포털 공개 코드 · 결제창 적용 미확인",
        "note": "클룩 제휴 포털 공개 쿠폰 코드(대한민국 필터 · 12/29 확인) · 헝친섬 페이지(12/29) 상품에 'KRW32,117 할인(최소 구매 KRW160,585)' 표시 확인 · 예시: 주하이 헝친 하얏트 호텔 숙박 패키지 ₩109,127~ · 마카오·홍콩에서 가까운 주하이 헝친",
        "url": "https://www.klook.com/ko/activity/57891-hyatt-regency-zhu-hai/?aid=145590",
        "verified": "2026-12-29 10:12 KST",
    },
    {
        "id": "ko-klook-hqatt24", "lang": "ko", "brand": "klook", "cat": "ticket", "region": "cn",
        "title": "주하이 헝친 지정 액티비티 최대 USD24 할인 — HQATT24 (~2027-02-14)",
        "price": "최대 $24 할인",
        "deadline": "2027-02-14",
        "period": "쿠폰 ~2027-02-14 · 최소 USD120 결제",
        "code": "HQATT24",
        "code_note": "헝친 지정 액티비티 최대 USD24 할인 · 클룩 제휴 포털 공개 코드 · 결제창 적용 미확인",
        "note": "클룩 제휴 포털 공개 쿠폰 코드(대한민국 필터 · 12/29 확인) · 예시: 주하이 창롱 오션 킹덤 입장권 ₩43,671(₩51,700→₩8,029 할인) · 헝친섬 페이지(12/29) 'KRW32,117 할인(최소 구매 KRW160,585)' 표시 확인",
        "url": "https://www.klook.com/ko/activity/8972-chimelong-ocean-kingdom-park-zhu-hai/?aid=145590",
        "verified": "2026-12-29 10:12 KST",
    },
    {
        "id": "ko-trip-40017785", "lang": "ko", "brand": "trip", "cat": "esim", "region": "cn",
        "title": "중국 대륙·홍콩·마카오 5G eSIM — 1일 매일 0.5GB 109원 (50%·~12/31)",
        "price": "109원~", "was": "218원", "discount": 50,
        "deadline": "2026-12-31",
        "period": "타임 특가 ~2026-12-31 · 1일 매일 0.5GB 218원→109원 · 그 외 지정 옵션 5%↓",
        "note": "4.6/5(리뷰 26,072) · 76.8만 명 예약 · 중국 China Mobile·Unicom / 홍콩 CSL·SmarTone / 마카오 CTM 5개 통신사 · IP 마카오 · 핫스팟·QR 코드·24시간 기준 · 예약일부터 90일 유효 · 오늘부터 이용 가능 · 1일 전 00:00까지 무료 취소 · 매일 0.5GB 소진 후 384kbps · 5일 매일 1GB 3,683원 · 7일 매일 1GB 5,111원",
        "url": "https://kr.trip.com/things-to-do/detail/40017785?language=KR&locale=ko_kr&Allianceid=11539907&SID=337265951&trip_sub3=D21686016",
        "verified": "2026-12-29 09:01 KST",
    },
    {
        "id": "ko-klook-439653", "lang": "ko", "brand": "klook", "cat": "stay", "region": "jp",
        "title": "오사카 난바 오리엔탈 호텔 — 오리엔탈 퀸룸 1박 115,825원 (53%↓)",
        "price": "₩115,825~", "was": "₩247,120", "discount": 53,
        "deadline": "2026-12-31",
        "period": "1/7–8 성인 2인 1박 기준 · 월요 반짝 + 연말 세일(~12/31) · 한정 수량",
        "note": "4.6/5(후기 2K+) · 2026년 최고 인기 일본 숙소 · 23㎡ 퀸베드 1개 · 조식 불포함·환불 불가 · 무료 취소 옵션 ₩121,558(1/5 22:00 전) · 웰컴 라운지(사케·스낵)·무료 세탁 · 닛폰바시역 300m·난바역 500m·도톤보리 도보권 · 1월 3일 115,300원·2월 3일 110,700원",
        "url": "https://www.klook.com/ko/hotels/detail/439653-namba-oriental-hotel/?aid=145590",
        "verified": "2026-12-28 21:06 KST",
    },
]

NEW_ZH = [
    {
        "id": "zh-klook-6257", "lang": "zh", "brand": "klook", "cat": "tour", "region": "kr",
        "title": "橡樹谷度假村雙板滑雪一日遊｜首爾出發（8小時纜車＋裝備＋休息室）",
        "price": "HK$565", "was": "HK$807", "discount": 30,
        "deadline": "2026-12-31",
        "period": "30% 折扣 ~12/31 · 只限平日 · 首爾出發 · 24小時前免費取消",
        "note": "4.8/5(1.2K) · 10K+ 人參加過 · Klook精選 · 8小時纜車票＋雙板裝備＋雪靴＋休息室＋來回接送＋中/英/韓/廣東話導遊 · 06:45 弘大4號出口／07:15 明洞2號出口 · 10:00–16:00 滑雪 · 140分鐘小班課 HK$786 · 1月平日17日・2月平日14日(2/9除外) · 只限平日 · 9歲+ · 南韓護照不適用",
        "url": "https://www.klook.com/zh-HK/activity/6257-oak-valley-ski-day-tour-seoul/?aid=145590",
        "verified": "2026-12-28 21:08 KST",
    },
]

# ---------- 삽입 ----------
assert not (set(x["id"] for x in NEW_KO + NEW_ZH) & set(by_id))
# ko: ko-glp-mastercard-2plus1 바로 뒤에 신규 9건
idx_glp = next(i for i, x in enumerate(deals) if x["id"] == "ko-glp-mastercard-2plus1")
deals[idx_glp + 1:idx_glp + 1] = NEW_KO
# zh: zh 블록 맨 앞에
idx_zh = next(i for i, x in enumerate(deals) if x["lang"] == "zh")
deals[idx_zh:idx_zh] = NEW_ZH

d["updated"] = "2026-12-29"
d["deals"] = deals
DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")

from collections import Counter
c = Counter(x["lang"] for x in deals)
print("ok", len(deals), dict(c), "flights", len(d.get("flights", [])))
