# -*- coding: utf-8 -*-
"""2027-01-02 09:00 KST travel-code-hub data/deals.json 갱신

[신규 ko 4건] 2027-01-02 09:14~09:22 KST 클룩 KR 프로모션 페이지 실측(비로그인, ?aid 제거 URL)
1. ko-klook-welcome2027  : 2027 신년 캠페인 [Welcome 2027] 전상품 쿠폰 3종 — 20만↑5천 · 30만↑1만 · 50만↑3만 (~1/31)
2. ko-klook-hotelfesta   : 클룩 호텔 페스타 — 세뱃돈 뽑기 · 일본 호텔 4만/7만/15만 · 홍콩 3만(HKHOLICHOTEL3) · 대만 1.5만 · 카카오페이 5% · 카드사 할인 (~1/31)
3. ko-klook-switchtosummer: 한겨울 필리핀 여름 — 필리핀 호텔 10% SWITCHTOSUMMERHT10 (최소 25만·최대 2만, ~1/15)
4. ko-klook-eutour20-2027: 유럽 투어 20% 쿠폰 27KLKEUTOUR20% (~1/31, 최대 1만원 · 전세계 투어 10% 자동 지급 · 제휴 메일 기준)

[갱신]
- ko-klook-46604 + en/zh/ja/th/pt-klook-46604 : USJ 1+1 (1/2 실측 — 1+1 2장 ₩97,700 · 1+1+익스프레스 패스 1 ₩114,200 판매 중 · 무료 익스프레스 1 포함 ₩69,000)
- ko/en/zh/ja/th/pt-klook-4914 : 파리지앵 에펠탑 전망대 — 12/26~1/1 폐쇄 종료, 1/2 예약 재개 확인 (1/2~3 당일권 ₩19,800 · 1/4~ 한정 6% ₩15,100~)
"""
import json
import shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "deals.json"
BAK = ROOT / "data" / "deals.json.bak-pre-0102"

if not BAK.exists():
    shutil.copy2(DATA, BAK)

d = json.loads(DATA.read_text(encoding="utf-8"))
deals = d["deals"]
by_id = {x["id"]: x for x in deals}

# ── 신규 (ko) ────────────────────────────────────────
NEW = [
    {
        "id": "ko-klook-welcome2027",
        "lang": "ko", "brand": "klook", "cat": "tour", "region": "global",
        "title": "2027 신년 캠페인 — 전세계 전상품 20만·30만·50만원 이상 결제 시 5천·1만·3만원 할인 (~1/31)",
        "price": "최대 3만원 할인",
        "discount": None,
        "deadline": "2027-01-31",
        "period": "쿠폰 등록·사용 2027-01-31 23:59까지 · [Welcome 2027] 쿠폰 3종 · 예산 소진 시 조기 종료",
        "note": "2027-01-02 09:17 KST 클룩 KR 페이지 실측 · [Welcome 2027] 쿠폰 3종 — 20만원 이상 구매 시 5,000원 · 30만원 이상 10,000원 · 50만원 이상 30,000원 할인 · 페이지에서 '등록하기'로 쿠폰 등록 · 타 쿠폰 중복 불가 · 상품 취소·환불 시 쿠폰 반환 불가 · 유효기간 2027-01-31 23:59(등록도 같은 시각까지) · 3만원 쿠폰 이용약관 문구에 '2026년 12월 31일까지' 오기 있음(유효기간란은 2027-01-31) · 클룩 제휴 메일(1/1)에는 20만원↑ 3천원으로 안내됐지만 페이지 실측은 5천원",
        "url": "https://www.klook.com/ko/tetris/promo/dealhighlights/?aid=145590",
        "verified": "2027-01-02 09:17 KST",
    },
    {
        "id": "ko-klook-hotelfesta",
        "lang": "ko", "brand": "klook", "cat": "stay", "region": "global",
        "title": "클룩 호텔 페스타 — 세뱃돈 뽑기·일본 호텔 최대 15만원·홍콩 3만·대만 1.5만원 할인 (~1/31)",
        "price": "호텔 최대 15만원 할인",
        "discount": None,
        "deadline": "2027-01-31",
        "period": "쿠폰 등록·사용 2027-01-31 23:59까지 · 세뱃돈 뽑기 진행 중 · 쿠폰별 최소 결제 금액 상이",
        "code": "HKHOLICHOTEL3 · WNNWKKP27HOTJAN",
        "code_note": "홍콩 호텔 3만원 쿠폰 HKHOLICHOTEL3(40만원↑) · 카카오페이 결제 호텔 5% WNNWKKP27HOTJAN(5만원↑) · 그 외 쿠폰은 페이지에서 '등록하기'",
        "note": "2027-01-02 09:18~09:20 KST 클룩 KR 페이지 실측 · 일본 호텔 4만원(60만원↑)·7만원(100만원↑)·15만원(200만원↑) · 홍콩 호텔 3만원 쿠폰 HKHOLICHOTEL3(40만원↑)와 3만원(50만원↑) · 대만 호텔 1.5만원(25만원↑) · 카카오페이 결제 고객 호텔 5% 할인 WNNWKKP27HOTJAN(5만원↑) · 세뱃돈 뽑기 '당첨 시 전 세계 50만원 호텔 쿠폰 증정' · 카드사 할인도 별도(삼성 Visa SSVISAHOT20·SSVISAATT10·SSVISAALL1015, 신한 SOL트립앤샵 VISASHINHANHT100·VISASHINHANHT50, KB국민 트래블러스 KOOKMINALL10·KOOKMINHOTEL15·KOOKMINHKMCHOT10·KOOKMINHKMCALL10) · 쿠폰별 최소 결제 금액·중복 불가 조건 상이 · 쿠폰 등록 후 결제 시 사용",
        "url": "https://www.klook.com/ko/tetris/promo/klkhotelfesta/?aid=145590",
        "verified": "2027-01-02 09:19 KST",
    },
    {
        "id": "ko-klook-switchtosummer",
        "lang": "ko", "brand": "klook", "cat": "stay", "region": "sea",
        "title": "한겨울 필리핀 여름 — 필리핀 호텔 10% 할인쿠폰 SWITCHTOSUMMERHT10 (~1/15)",
        "price": "10% 할인 (최대 2만원)",
        "discount": 10,
        "deadline": "2027-01-15",
        "period": "프로모션·쿠폰 유효 2026-11-16~2027-01-15 · 최소 결제 25만원 · 최대 2만원 할인 · 호텔 쿠폰은 2027-03-31까지 체크인·체크아웃 예약까지 적용",
        "code": "SWITCHTOSUMMERHT10",
        "code_note": "필리핀 호텔 10% 할인 · 최소 결제 25만원 · 최대 2만원 · 쿠폰 등록 후 결제 시 적용(결제창 적용 미확인)",
        "note": "2027-01-02 09:20 KST 클룩 KR 페이지 실측(비로그인) · 필리핀 세부·보라카이·보홀 등 호텔 대상 · 페이지 이용약관: 프로모션 2026-11-16~2027-01-15, 쿠폰 유효 2027-01-15까지, '필리핀 호텔' 쿠폰은 2027-03-31까지 체크인·체크아웃하는 호텔 예약에 한해 사용 가능 · 클룩 제휴 메일(1/1)에 있던 전상품 5% 코드 SWITCHTOSUMMERALL5는 1/2 페이지에 노출되지 않아 미포함",
        "url": "https://www.klook.com/ko/tetris/promo/switchtosummer/?aid=145590",
        "verified": "2027-01-02 09:20 KST",
    },
    {
        "id": "ko-klook-eutour20-2027",
        "lang": "ko", "brand": "klook", "cat": "tour", "region": "eu",
        "title": "유럽 투어 20% 할인쿠폰 — 코드 27KLKEUTOUR20% (~1/31, 최대 1만원)",
        "price": "20% 할인 (최대 1만원)",
        "discount": 20,
        "deadline": "2027-01-31",
        "period": "쿠폰 기간 ~2027-01-31 · 유럽 투어 상품 대상(일부 제외) · 최대 1만원 할인 · 사용 시 전세계 투어 10% 쿠폰 자동 지급",
        "code": "27KLKEUTOUR20%",
        "code_note": "유럽 투어 20% 할인(최대 1만원) · 쿠폰 등록 후 결제 시 적용(결제창 적용 미확인 · 쿠폰센터 목록 미노출)",
        "note": "2027-01-01 15:00 KST 수신 클룩 제휴사 공식 메일 기준(1/2 클룩 KR 쿠폰센터 '프랑스' 탭 목록에는 미노출 · 결제창 적용 미확인) · 유럽 투어 상품 대상 일부 제외 · 20% 할인 최대 1만원 · 유럽 어트랙션 구매 시에도 유럽 투어 20% 쿠폰 지급 · 유럽 투어 구매 시 전세계 투어 10% 쿠폰 자동 지급 · 쿠폰 기간 ~2027-01-31",
        "url": "https://www.klook.com/ko/deals/?coureg=1033&city_id=&category_id=0&aid=145590",
        "verified": "2027-01-02 09:26 KST · 클룩 제휴사 공식 메일(1/1) 기준",
    },
]

for it in NEW:
    assert it["id"] not in by_id, it["id"]

# ── 갱신: USJ 46604 ────────────────────────────────────
u = by_id["ko-klook-46604"]
u.update({
    "title": "★1+1★ USJ 유니버설 스튜디오 재팬 1일권 — 2장 97,700원 · 1+1+익스프레스 패스 1 114,200원 (2027년 방문)",
    "price": "₩97,700 / 2장",
    "discount": 50,
    "deadline": "2027-02-14",
    "period": "예약 2027-01-01~02-14 · 방문 1/1~2/28 · 예산 소진 시 조기 종료",
    "note": "2027-01-02 09:21 KST 재실측 · 4.8(92.6K) · 7M+ 선택 · [1+1 프로모션] 1일 스튜디오 패스 2장 ₩97,700(1인 ₩48,850, 2장 구매 시 50%) · [1+1 프로모션] 1일 스튜디오 패스(성인)+익스프레스 패스 1 ₩114,200 판매 중(12/26엔 매진 표기) · 1일 스튜디오 패스(성인)+[무료] 익스프레스 패스 1 ₩69,000 · 1일 스튜디오 패스 ₩69,000부터 · 지정일만·취소 불가·즉시 확정 · 해리 포터 또는 플라잉 다이너소어 대상 익스프레스 1 · 예산 소진 시 조기 종료",
    "verified": "2027-01-02 09:21 KST",
})
u = by_id["en-klook-46604"]
u.update({
    "note": "4.8 (92.6K reviews) · 7M+ booked · 2 passes for the price of 1 (Klook KR page: ₩97,700 for 2) · 1+1 + Express Pass 1 option available again (KR page ₩114,200) · 1-Day Studio Pass (Adult) + free Express Pass 1 (KR page ₩69,000) · Fixed visit date · Non-refundable · Instant confirmation · Can end early when the budget runs out · Verified on the Klook KR page — check the English page for your price",
    "verified": "2027-01-02 09:21 KST · Klook KR page",
})
u = by_id["zh-klook-46604"]
u.update({
    "note": "4.8 (92.6K則評價) · 7M+ 人參加過 · 買2張只需1張價錢（韓國站 ₩97,700／2張，每人 ₩48,850）· 1+1+Express Pass 1 組合重新開賣（韓國站 ₩114,200）· 1日門票（成人）+免費 Express Pass 1（韓國站 ₩69,000）· 使用日期不可更改 · 即時確認 · 預算用完可能提早結束",
    "verified": "2027-01-02 09:21 KST · Klook KR page",
})
u = by_id["ja-klook-46604"]
u.update({
    "note": "4.8 (92.6K件) · 7M+ 件の予約 · Klook 韓国ページ確認：2枚で50%（₩97,700／2枚）· 1+1＋エクスプレス・パス1 のセット再販売中（韓国ページ ₩114,200）· 1デー・スタジオ・パス（大人）＋無料エクスプレス・パス1（韓国ページ ₩69,000）· 指定日のみ・返金不可・即時確定 · 日本語ページの料金・適用可否はページで確認",
    "verified": "2027-01-02 09:21 KST · Klook KR page",
})
u = by_id["th-klook-46604"]
u.update({
    "note": "4.8 (92.6K รีวิว) · 7M+ จองแล้ว · ตรวจสอบที่หน้า Klook ภาษาเกาหลี: 2 ใบลด 50% (₩97,700 / 2 ใบ) · ตัวเลือก 1+1 + Express Pass 1 กลับมาขายอีกครั้ง (หน้า KR ₩114,200) · 1-Day Studio Pass (ผู้ใหญ่) + Express Pass 1 ฟรี (หน้า KR ₩69,000) · ระบุวันเดียวเท่านั้น · ไม่คืนเงิน · ยืนยันทันที · ราคาในหน้าเว็บภาษาไทยโปรดตรวจสอบที่หน้าเว็บ",
    "verified": "2027-01-02 09:21 KST · Klook KR page",
})
u = by_id["pt-klook-46604"]
u.update({
    "note": "4,8 (92,6 mil avaliações) · 7 milhões+ reservas · Verificado na página coreana da Klook: 2 ingressos com 50% (₩97.700 por 2) · A opção 1+1 + Express Pass 1 voltou a ficar disponível (página KR ₩114.200) · Studio Pass de 1 dia (adulto) + Express Pass 1 grátis (página KR ₩69.000) · Data fixa · Sem reembolso · Confirmação imediata · O preço na página em inglês pode ser diferente",
    "verified": "2027-01-02 09:21 KST · página Klook KR",
})

# ── 갱신: 파리지앵 에펠탑 전망대 4914 (6개국어) ─────────────────
u = by_id["ko-klook-4914"]
u.update({
    "price": "₩15,100~",
    "was": "₩16,100",
    "discount": 6,
    "period": "2027-01-02 예약 재개 확인 · 운영 12:00–23:00(입장 마감 22:15) · 1/2~1/3 당일권 ₩19,800 · 1/4~ 6% 할인 ₩15,100~",
    "note": "2027-01-02 09:22 KST 재실측 · 4.5(3.0K) · 50K+ 선택 · 6·7·37층 전망대 · [한정 6% 할인] 일반가 ₩16,100 → ₩15,100~ · [당일 사용 가능] ₩16,500~ (1/2~1/3 ₩19,800) · 지정일 유효·취소 불가·예약 즉시 확정 · 12/26~1/1 폐쇄가 끝나고 1/2부터 예약 재개 — 예약 달력에서 1/2~1/3 ₩19,800, 1/4~ ₩16,000대(한정 6% 할인 ₩15,100~) 선택 가능 · 페이지 상단 휴관 안내 문구는 1/2 오전까지 남아 있으나 '오늘 오픈 12:00-23:00' 표시 · 1.2m 이하 어린이 무료(성인 1인당 2명) · 라이트 쇼 매일 18:15–24:00 15분 간격",
    "verified": "2027-01-02 09:22 KST",
})
u = by_id["en-klook-4914"]
u.update({
    "period": "Reopened 2 Jan 2027 — booking open · Open 12:00–23:00 (last entry 22:15) · 2–3 Jan same-day ₩19,800 · from 4 Jan 6% off ₩15,100~",
    "note": "4.5 (3.0K reviews) · 50K+ booked · Klook KR page: ₩16,100 → ₩15,100~ (limited 6% off) · 6F, 7F and 37F observation decks · Same-day ticket ₩16,500~ (2–3 Jan ₩19,800) · Fixed date · Non-refundable · Instant confirmation · The 26 Dec 2026 – 1 Jan 2027 closure has ended and booking reopened on 2 Jan — the calendar lets you pick 2–3 Jan at ₩19,800 and 4 Jan onward from ₩15,100 with the 6% off (the closure notice at the top of the page was still showing on the morning of 2 Jan while 'Open today 12:00–23:00' was shown) · Free for children under 1.2 m (2 per adult) · Light show daily 18:15–24:00, every 15 min · Check the English page for live price",
    "verified": "2027-01-02 09:22 KST · Klook KR page",
})
u = by_id["zh-klook-4914"]
u.update({
    "period": "2027-01-02 恢復預約 · 開放 12:00–23:00（最後入場 22:15）· 1/2~1/3 即日票 ₩19,800 · 1/4 起 6% 折扣 ₩15,100 起",
    "note": "4.5（3.0K 則評價）· 50K+ 人參加過 · 韓國站標價 ₩16,100 → ₩15,100 起（限時 6% 折扣）· 6、7、37 樓觀景台 · 即日票 ₩16,500 起（1/2~1/3 ₩19,800）· 指定日期有效·不可取消·即時確認 · 2026-12-26~2027-01-01 閉館已結束，1/2 起恢復預約 — 日曆可選 1/2~1/3 ₩19,800、1/4 起 6% 折扣 ₩15,100 起（1/2 早上頁面頂部仍留有閉館公告，但顯示「今日開放 12:00–23:00」）· 1.2 公尺以下兒童免費（每位成人限 2 名）· 燈光秀每日 18:15–24:00，每 15 分鐘一場 · 實際價格請於繁體中文頁面查看",
    "verified": "2027-01-02 09:22 KST · Klook KR 頁面",
})
u = by_id["ja-klook-4914"]
u.update({
    "period": "2027-01-02 予約再開 · 営業 12:00–23:00（最終入場 22:15）· 1/2〜3 当日券 ₩19,800 · 1/4〜 6%オフ ₩15,100〜",
    "note": "4.5（3.0K件）· 50K+ 件の予約 · 韓国ページ表示：₩16,100 → ₩15,100〜（期間限定6%オフ）· 6・7・37階の展望台 · 当日券 ₩16,500〜（1/2〜3 ₩19,800）· 指定日のみ有効・返金不可・即時確定 · 2026-12-26〜2027-01-01 の休止は終了し 1/2 から予約再開 — カレンダーで 1/2〜3 ₩19,800、1/4〜 6%オフ ₩15,100〜 が選択可能（1/2 午前時点でページ上部に休館案内が残るものの「本日営業 12:00–23:00」と表示）· 身長1.2m未満の子ども無料（大人1名につき2名）· ライトショーは毎日 18:15–24:00、15分間隔 · 料金は日本語ページで確認",
    "verified": "2027-01-02 09:22 KST · Klook KR ページ",
})
u = by_id["th-klook-4914"]
u.update({
    "period": "เปิดจองอีกครั้ง 2 ม.ค. 2027 · เปิด 12:00–23:00 (เข้าชมสุดท้าย 22:15) · 2–3 ม.ค. ตั๋ววันเดียวกัน ₩19,800 · ตั้งแต่ 4 ม.ค. ลด 6% ₩15,100~",
    "note": "4.5 (3.0K รีวิว) · 50K+ จองแล้ว · หน้าเกาหลี: ₩16,100 → ₩15,100~ (ลด 6% แบบจำกัด) · จุดชมวิวชั้น 6, 7 และ 37 · ตั๋วใช้ได้วันเดียวกัน ₩16,500~ (2–3 ม.ค. ₩19,800) · ระบุวัน · ไม่คืนเงิน · ยืนยันทันที · การปิด 26 ธ.ค. 2026 – 1 ม.ค. 2027 สิ้นสุดแล้วและเปิดจองอีกครั้งวันที่ 2 ม.ค. — ปฏิทินเลือก 2–3 ม.ค. ₩19,800 และตั้งแต่ 4 ม.ค. ลด 6% ₩15,100~ (เช้าวันที่ 2 ม.ค. ยังมีข้อความปิดปรับปรุงด้านบนหน้า แต่แสดง 'วันนี้เปิด 12:00–23:00') · เด็กสูงต่ำกว่า 1.2 ม. ฟรี (ผู้ใหญ่ 1 คนต่อ 2 เด็ก) · โชว์ไฟทุกวัน 18:15–24:00 ทุก 15 นาที · ตรวจสอบราคาที่หน้าเว็บภาษาไทย",
    "verified": "2027-01-02 09:22 KST · หน้า Klook KR",
})
u = by_id["pt-klook-4914"]
u.update({
    "period": "Reaberto em 02/01/2027 · Aberto 12:00–23:00 (última entrada 22:15) · 02–03/01 ingresso no mesmo dia ₩19.800 · a partir de 04/01, 6% off ₩15.100~",
    "note": "4,5 (3,0 mil avaliações) · 50 mil+ reservas · Página coreana: ₩16.100 → ₩15.100~ (6% de desconto por tempo limitado) · Mirantes no 6º, 7º e 37º andares · Ingresso para o mesmo dia ₩16.500~ (02–03/01 ₩19.800) · Data fixa · Sem reembolso · Confirmação imediata · O fechamento de 26/12/2026 a 01/01/2027 terminou e as reservas reabriram em 02/01 — o calendário permite escolher 02–03/01 por ₩19.800 e a partir de 04/01 com 6% off ₩15.100~ (na manhã de 02/01 o aviso de fechamento ainda aparecia no topo da página, mas constava 'Aberto hoje 12:00–23:00') · Grátis para crianças com menos de 1,2 m (2 por adulto) · Show de luzes todos os dias 18:15–24:00, a cada 15 minutos · Confira o preço na página em inglês",
    "verified": "2027-01-02 09:22 KST · página Klook KR",
})

# ── 배치 ─────────────────────────────────────────────
head = [x for x in deals if x["id"] == "ko-glp-mastercard-2plus1"]
assert len(head) == 1
moved_ids = {"ko-glp-mastercard-2plus1", "ko-trip-winter-half", "ko-klook-3hours-coupons",
             "ko-3ha-minda-3hours", "ko-klook-46604"}
used = moved_ids | {it["id"] for it in NEW}
rest = [x for x in deals if x["id"] not in used]
ordered = (
    head
    + NEW
    + [by_id["ko-trip-winter-half"]]
    + [by_id["ko-klook-3hours-coupons"], by_id["ko-3ha-minda-3hours"], by_id["ko-klook-46604"]]
    + rest
)

assert len(ordered) == len(deals) + len(NEW), len(ordered)
assert len({x["id"] for x in ordered}) == len(ordered)
assert len({x["url"] for x in ordered if x["lang"] == "ko"}) == len([x for x in ordered if x["lang"] == "ko"])

d["deals"] = ordered
d["updated"] = "2027-01-02"
DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")

print("ok", len(ordered), "deals", dict(Counter(x["lang"] for x in ordered)))
print("top10:", [(i, x["id"]) for i, x in enumerate(ordered[:10])])
print("new ids:", [x["id"] for x in NEW])
