#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
travel-code-hub  정적 사이트 빌더
  python3 build.py  ->  data/deals.json + 이 파일의 템플릿/문구로 정적 HTML 전체 생성

배포 전에 바꿀 곳은 아래 BASE_URL 한 줄뿐입니다.
"""
from __future__ import annotations

import html
import json
import posixpath
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, quote, urlencode, urlsplit, urlunsplit

# ─────────────────────────────────────────────────────────────
# 배포 주소 (Cloudflare Pages 도메인을 바꾸면 이 한 줄만 수정)
BASE_URL = "https://travel-code-hub.pages.dev"
# ─────────────────────────────────────────────────────────────

# Google Search Console 소유권 확인 태그 (HTML 태그 방식)
GSC_VERIFICATION = '<meta name="google-site-verification" content="C6HcuB38795-fy4LFLiHCwSodiB9dHZJFsgSxZ6HBmQ" />'
NAVER_VERIFICATION = '<meta name="naver-site-verification" content="997ca0a24d06fa1803117f531a2ddafd60631dbb" />'

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "deals.json"
UPDATED = "2027-01-02"
NEW_WINDOW = ("2027-01-01", "2027-01-02")  # 이 날짜들에 확인된 항목 = NEW
URGENT_DAYS = 7

# ── Klook 채널 라벨(2026-12-28 사용자 승인) ─────────────────
# 클룩 제휴 포털 '링크 변환기'에서 라벨 hub_ko/hub_en/hub_zh/hub_ja/hub_th/hub_pt 로
# 광고를 1개씩 만든 뒤 받은 ADID(aff_adid). 라벨은 URL 파라미터가 아니라 광고(ADID)에 붙고,
# 포털이 발급한 형식은 https://affiliate.klook.com/redirect?aid=145590&aff_adid=<ADID>&k_site=<encoded clean URL>.
# 실측: 같은 aff_adid 에 k_site 만 바꿔 넣어도 해당 목적지로 302 리다이렉트됨(2026-12-28).
KLOOK_AID = "145590"
KLOOK_HUB_ADID = {"ko": "1714593", "en": "1714594", "zh": "1714597", "ja": "1714599", "th": "1714603", "pt": "1714604"}

# ── 페이지 그룹: 그룹 -> {언어: 경로} ─────────────────────────
PAGES = {
    "home": {"ko": "", "en": "en/", "zh": "zh/", "ja": "ja/", "th": "th/", "pt": "pt/"},
    "klook": {"ko": "klook/", "en": "en/klook/", "zh": "zh/klook/", "ja": "ja/klook/", "th": "th/klook/", "pt": "pt/klook/"},
    "trip": {"ko": "trip/", "en": "en/trip/", "zh": "zh/trip/", "ja": "ja/trip/", "th": "th/trip/", "pt": "pt/trip/"},
    "nolmate": {"ko": "nolmate/"},
    "3hours": {"ko": "3hours/"},
    "flights": {"ko": "flights/", "en": "en/flights/", "zh": "zh/flights/", "ja": "ja/flights/", "th": "th/flights/", "pt": "pt/flights/"},
}
LOCALE_ORDER = ["ko", "en", "zh", "ja", "th", "pt"]
HOME = {"ko": "", "en": "en/", "zh": "zh/", "ja": "ja/", "th": "th/", "pt": "pt/"}

L = {
    "ko": {
        "html_lang": "ko", "hreflang": "ko", "native": "한국어", "short": "KO", "og_locale": "ko_KR",
        "site": "여행 코드 허브",
        "site_desc": "클룩·트립닷컴·NOL mate·세시간전 여행 할인코드와 특가, 항공권 최저가를 한곳에.",
        "h1": {"home": "여행 코드 허브", "klook": "클룩 할인코드·특가", "trip": "트립닷컴 특가·eSIM",
               "nolmate": "NOL mate 특가", "3hours": "세시간전 특가", "flights": "항공권 최저가·특가"},
        "sub": {"home": "클룩 · 트립닷컴 · NOL mate · 세시간전의 여행 할인코드와 특가를 직접 확인한 대로만 정리했습니다.",
                "klook": "클룩 공식 페이지에서 확인한 투어·입장권·패스 특가와 쿠폰 코드.",
                "trip": "트립닷컴 공식 페이지에서 확인한 eSIM·액티비티 특가.",
                "nolmate": "NOL mate 공식 링크에서 확인한 항공·교통·투어·eSIM 특가.",
                "3hours": "세시간전 링크로 연결되는 USJ 등 여행 입장권.",
                "flights": "트립닷컴 기준 최저가 항공권과 진행 중인 항공 프로모션. 요금은 실시간 변동합니다."},
        "nav": {"home": "전체", "klook": "클룩", "trip": "트립닷컴", "nolmate": "NOL mate", "3hours": "세시간전", "flights": "항공권 특가"},
        "brand_label": {"klook": "클룩", "trip": "트립닷컴", "nolmate": "NOL mate", "3hours": "세시간전", "glp": "그랜드 리스보아 팰리스"},
        "cat_label": {"tour": "투어", "ticket": "입장권·패스", "stay": "교통·숙소", "esim": "eSIM", "flight": "항공권"},
        "updated": "기준일", "count_pre": "", "count_post": "개 표시",
        "search_ph": "도시·상품·브랜드 검색 (예: 오사카, eSIM, USJ)",
        "chip_all": "전체", "chip_urgent": "마감임박", "chip_new": "신규 (NEW)", "chip_code": "쿠폰코드 있음",
        "chip_discount": "할인율순", "chip_flights": "항공권 특가",
        "tab_best": "베스트", "tab_region": "지역별", "tab_cat": "카테고리",
        "sec_lang": "언어별", "sec_region": "지역별", "sec_best": "베스트별",
        "sec_lang_note": "다른 언어 페이지로 바로 이동", "sec_region_note": "지역을 누르면 아래 목록이 걸러져요",
        "sec_cat_note": "카테고리를 누르면 아래 목록이 걸러져요",
        "sec_best_note": "베스트 TOP 3 — 누르면 해당 카드로 이동",
        "sort_label": "정렬", "sort_deadline": "마감임박순", "sort_new": "최신순", "sort_discount": "할인율순",
        "best_caption": "베스트 기준: 검증일 · 할인율 · 마감 임박순", "close": "닫기",
        "copy": "복사", "copied": "복사됨", "code": "쿠폰코드", "go": "예약하러 가기",
        "ends": "마감", "no_deadline": "기간 미표기", "verified": "확인", "new_badge": "NEW", "urgent_badge": "마감임박",
        "empty": "조건에 맞는 특가가 없어요. 검색어나 필터를 바꿔 보세요.",
        "disclosure": "이 페이지에는 제휴 링크가 포함되어 있으며, 예약·구매 시 일정액의 수수료를 제공받습니다. 가격은 표시된 확인일 기준이며 결제 시점에 달라질 수 있습니다.",
        "flight_disclaimer": "항공권 요금은 실시간으로 변동합니다. 아래 요금은 트립닷컴 페이지에서 확인한 최저가(확인일 2026-12-25)이며, 출발일·항공사·좌석 상황에 따라 결제 시 달라질 수 있습니다. 표시 가격은 세금 포함 기준입니다.",
        "footer_note": "각 카드의 가격·할인·마감일은 카드에 적힌 확인 시점의 값입니다. 예약 전 상품 페이지에서 최종 금액과 조건을 확인하세요.",
        "region": {"kr": "한국", "jp": "일본", "tw": "대만", "th": "태국", "vn": "베트남", "cn": "중국",
                   "hk": "홍콩", "mo": "마카오", "eu": "유럽", "asia": "아시아", "global": "글로벌"},
        "faq": [
            ["이 사이트의 할인 코드와 특가는 어디서 확인한 건가요?",
             "클룩·트립닷컴·NOL mate·세시간전과 그랜드 리스보아 팰리스 공식 페이지에서 직접 확인한 내용만 정리하고, 각 카드에 확인 날짜를 적어 두었습니다. 가격과 재고는 결제 시점에 달라질 수 있습니다."],
            ["쿠폰 코드는 어느 사이트에서 쓸 수 있나요?",
             "각 카드에 적은 확인 경로 그대로입니다. 2027-01-02 기준으로 살아 있는 코드만 남겼어요 — 세시간전 전용 클룩 쿠폰 3종(세시간전2701~2703, ~3/31), 유럽 투어 20%(27KLKEUTOUR20%, ~1/31 · 제휴 메일 기준), 필리핀 호텔 10%(SWITCHTOSUMMERHT10, ~1/15), 호텔 페스타 홍콩 호텔 3만원(HKHOLICHOTEL3)·카카오페이 호텔 5%(WNNWKKP27HOTJAN, ~1/31), 오사카 주유패스 10%(10OFFOAP), 유로카 렌터카 30%(KR30OFFEUROPCAR, ~1/8), 마스터카드 호텔 22%(MC22OFFHOTEL), Hertz 15%(CARRENTALHERTZ), 상시 코드 HOTELONAPP·TAKAYAMA2800·JRBUSAN26·JRWDELIVERY·HQHOTEL24·HQATT24입니다. 12/31에 끝난 유럽 투어 20%(KLKEUTOUR20%)·일본 겨울 5%(TNA5223128)·일본 호텔 7%·상하이 디즈니 15%는 삭제했고, 결제창에서 적용 여부를 꼭 확인하세요."],
            ["항공권 최저가는 어디서 보나요?",
             "상단 메뉴의 '항공권 특가'에서 트립닷컴 기준 최저가와 프로모션을 확인할 수 있습니다."],
        ],
    },
    "en": {
        "html_lang": "en", "hreflang": "en", "native": "English", "short": "EN", "og_locale": "en_US",
        "site": "Travel Code Hub",
        "site_desc": "Verified Klook and Trip.com travel promo codes, deals and flight fares.",
        "h1": {"home": "Travel Code Hub", "klook": "Klook promo codes & deals", "trip": "Trip.com deals & eSIM",
               "nolmate": "NOL mate deals", "3hours": "3hours deals", "flights": "Flight deals & lowest fares"},
        "sub": {"home": "Klook and Trip.com travel promo codes and deals, listed only as verified on official pages.",
                "klook": "Tours, tickets and passes from Klook official pages (English site).",
                "trip": "eSIM and activity deals from Trip.com official pages.",
                "nolmate": "NOL mate deals.", "3hours": "3hours deals.",
                "flights": "Trip.com lowest fares and live flight promotions. Fares change in real time."},
        "nav": {"home": "All", "klook": "Klook", "trip": "Trip.com", "nolmate": "NOL mate", "3hours": "3hours", "flights": "Flight deals"},
        "brand_label": {"klook": "Klook", "trip": "Trip.com", "nolmate": "NOL mate", "3hours": "3hours"},
        "cat_label": {"tour": "Tour", "ticket": "Ticket · Pass", "stay": "Transport · Stay", "esim": "eSIM", "flight": "Flight"},
        "updated": "Checked", "count_pre": "", "count_post": " deals shown",
        "search_ph": "Search city, activity, brand (e.g. Osaka, eSIM, USJ)",
        "chip_all": "All", "chip_urgent": "Ending soon", "chip_new": "New", "chip_code": "Has promo code",
        "chip_discount": "Biggest discount", "chip_flights": "Flight deals",
        "tab_best": "Best", "tab_region": "Regions", "tab_cat": "Categories",
        "sec_lang": "By language", "sec_region": "By region", "sec_best": "Best of",
        "sec_lang_note": "Jump to another language", "sec_region_note": "Tap a region to filter the list below",
        "sec_cat_note": "Tap a category to filter the list below",
        "sec_best_note": "Best 3 picks — tap to jump to the card",
        "sort_label": "Sort", "sort_deadline": "Deadline first", "sort_new": "Newest", "sort_discount": "Biggest discount",
        "best_caption": "Best criteria: verified date · discount · ending soon", "close": "Close",
        "copy": "Copy", "copied": "Copied", "code": "Promo code", "go": "View deal",
        "ends": "Ends", "no_deadline": "No end date listed", "verified": "Checked", "new_badge": "NEW", "urgent_badge": "Ending soon",
        "empty": "No deals match. Try a different search or filter.",
        "disclosure": "This page contains affiliate links. We may earn a commission if you book or buy through them, at no extra cost to you. Prices were checked on the date shown and may change at checkout.",
        "flight_disclaimer": "Flight fares change in real time. Fares below are the lowest found on Trip.com pages when checked on 2026-12-25; the final price can differ by date, airline and availability. Prices shown include taxes.",
        "footer_note": "Prices, discounts and end dates are as checked at the time noted on each card. Confirm the final amount and terms on the provider page before booking.",
        "region": {"kr": "South Korea", "jp": "Japan", "tw": "Taiwan", "th": "Thailand", "vn": "Vietnam", "cn": "China",
                   "hk": "Hong Kong", "mo": "Macau", "eu": "Europe", "asia": "Asia", "global": "Global"},
        "faq": [
            ["Where do these deals come from?",
             "Only from official Klook and Trip.com pages, checked on the date shown on each card. Prices and availability can change at checkout."],
            ["Can I use the coupon codes listed on this page?",
             "Only codes still live on 2 Jan 2027 are listed: the three 3hours-only Klook coupons (세시간전2701–2703, until 31 Mar), Europe tours 20% (27KLKEUTOUR20%, until 31 Jan — from the Klook affiliate email), Philippine hotels 10% (SWITCHTOSUMMERHT10, until 15 Jan), Hotel Festa Hong Kong hotels KRW 30,000 off (HKHOLICHOTEL3) and KakaoPay hotels 5% (WNNWKKP27HOTJAN, until 31 Jan), Osaka Amazing Pass 10% (10OFFOAP), Europcar 30% (KR30OFFEUROPCAR, until 8 Jan), Mastercard hotels 22% (MC22OFFHOTEL), Hertz 15% (CARRENTALHERTZ), and the always-on HOTELONAPP, TAKAYAMA2800, JRBUSAN26, JRWDELIVERY, HQHOTEL24 and HQATT24. Europe tours 20% (KLKEUTOUR20%), Japan winter 5% (TNA5223128), Japan hotels 7% and Shanghai Disney 15% ended on 31 Dec and were removed. Checkout application is not yet verified — please confirm at checkout."],
            ["Where are the flight deals?",
             "Open 'Flight deals' in the menu — lowest fares and promotions from Trip.com."],
        ],
    },
    "zh": {
        "html_lang": "zh-Hant", "hreflang": "zh-Hant", "native": "繁體中文", "short": "繁中", "og_locale": "zh_HK",
        "site": "旅遊優惠代碼館",
        "site_desc": "Klook・Trip.com 旅遊優惠代碼、特價與機票優惠。",
        "h1": {"home": "旅遊優惠代碼館", "klook": "Klook 優惠代碼與特價", "trip": "Trip.com 特價與 eSIM",
               "nolmate": "NOL mate 特價", "3hours": "3hours 特價", "flights": "機票優惠與最低票價"},
        "sub": {"home": "只整理 Klook 與 Trip.com 官方頁面確認到的旅遊優惠代碼與特價。",
                "klook": "Klook 官方頁面（香港站）確認的行程、門票與通行證特價。",
                "trip": "Trip.com 官方頁面確認的 eSIM 與體驗特價。",
                "nolmate": "NOL mate 特價。", "3hours": "3hours 特價。",
                "flights": "Trip.com 最低票價與進行中的機票活動。票價會即時變動。"},
        "nav": {"home": "全部", "klook": "Klook", "trip": "Trip.com", "nolmate": "NOL mate", "3hours": "3hours", "flights": "機票優惠"},
        "brand_label": {"klook": "Klook", "trip": "Trip.com", "nolmate": "NOL mate", "3hours": "3hours"},
        "cat_label": {"tour": "一日遊", "ticket": "門票・通行證", "stay": "交通・住宿", "esim": "eSIM", "flight": "機票"},
        "updated": "查核日", "count_pre": "顯示 ", "count_post": " 項",
        "search_ph": "搜尋城市、行程、品牌（例：大阪、eSIM、USJ）",
        "chip_all": "全部", "chip_urgent": "即將截止", "chip_new": "最新（NEW）", "chip_code": "有優惠代碼",
        "chip_discount": "折扣最多", "chip_flights": "機票優惠",
        "tab_best": "精選", "tab_region": "地區", "tab_cat": "類別",
        "sec_lang": "語言別", "sec_region": "地區別", "sec_best": "精選排行",
        "sec_lang_note": "切換其他語言", "sec_region_note": "點選地區即可篩選下方清單",
        "sec_cat_note": "點選類別即可篩選下方清單",
        "sec_best_note": "精選前 3 名 — 點選即可跳到該卡片",
        "sort_label": "排序", "sort_deadline": "截止優先", "sort_new": "最新優先", "sort_discount": "折扣最多",
        "best_caption": "精選標準：查核日 · 折扣 · 即將截止", "close": "關閉",
        "copy": "複製", "copied": "已複製", "code": "優惠代碼", "go": "前往預訂",
        "ends": "截止", "no_deadline": "未標示期限", "verified": "查核", "new_badge": "NEW", "urgent_badge": "即將截止",
        "empty": "沒有符合的優惠，請更改搜尋字或篩選條件。",
        "disclosure": "本頁含有聯盟連結，透過連結預訂或購買時我們可能獲得佣金（不會增加你的費用）。價格以所列查核日期為準，結帳時可能變動。",
        "flight_disclaimer": "機票價格會即時變動。以下為 2026-12-25 在 Trip.com 頁面查核的最低票價，實際金額會因出發日期、航空公司與機位而異。顯示價格已含稅。",
        "footer_note": "各卡片的價格、折扣與截止日以卡片上標示的查核時間為準，預訂前請於供應商頁面確認最終金額與條款。",
        "region": {"kr": "韓國", "jp": "日本", "tw": "台灣", "th": "泰國", "vn": "越南", "cn": "中國",
                   "hk": "香港", "mo": "澳門", "eu": "歐洲", "asia": "亞洲", "global": "全球"},
        "faq": [
            ["這裡的優惠代碼從哪裡來？",
             "只整理 Klook、Trip.com 官方頁面確認到的內容，每張卡片都標示查核日期。價格與庫存以結帳時為準。"],
            ["本頁的優惠代碼可以用嗎？",
             "只保留 2027-01-02 仍有效的代碼：三小時前專屬 Klook 優惠券（세시간전2701–2703，至 3/31）、歐洲團 20%（27KLKEUTOUR20%，至 1/31，依 Klook 聯盟郵件）、菲律賓飯店 10%（SWITCHTOSUMMERHT10，至 1/15）、香港飯店 3 萬韓元（HKHOLICHOTEL3，至 1/31）與 KakaoPay 飯店 5%（WNNWKKP27HOTJAN，至 1/31）、大阪周遊卡 10%（10OFFOAP）、Europcar 租車 30%（KR30OFFEUROPCAR，至 1/8）、Mastercard 飯店 22%（MC22OFFHOTEL）、Hertz 15%（CARRENTALHERTZ），以及常設代碼 HOTELONAPP、TAKAYAMA2800、JR BUSAN26、JRWDELIVERY、HQHOTEL24、HQATT24。已於 12/31 結束的歐洲團 20%（KLKEUTOUR20%）、日本冬季 5%（TNA5223128）、日本飯店 7%、上海迪士尼 15% 已移除，結帳頁是否適用請於結帳時確認。"],
            ["機票優惠在哪裡？",
             "點選上方「機票優惠」即可查看 Trip.com 的最低票價與活動。"],
        ],
    },
    "ja": {
        "html_lang": "ja", "hreflang": "ja", "native": "日本語", "short": "JA", "og_locale": "ja_JP",
        "site": "旅行コードハブ",
        "site_desc": "Klook・Trip.com の旅行クーポンコード・セール・航空券情報。",
        "h1": {"home": "旅行コードハブ", "klook": "Klook クーポンコード・セール", "trip": "Trip.com セール・eSIM",
               "nolmate": "NOL mate セール", "3hours": "3hours セール", "flights": "航空券セール・最安値"},
        "sub": {"home": "Klook と Trip.com の公式ページで確認できた旅行クーポンコードとセールだけをまとめています。",
                "klook": "Klook 公式ページ（日本語サイト）で確認したツアー・チケット・パスのセール。",
                "trip": "Trip.com 公式ページで確認した eSIM・体験のセール。",
                "nolmate": "NOL mate セール。", "3hours": "3hours セール。",
                "flights": "Trip.com の最安値航空券と開催中のフライトキャンペーン。運賃はリアルタイムで変動します。"},
        "nav": {"home": "すべて", "klook": "Klook", "trip": "Trip.com", "nolmate": "NOL mate", "3hours": "3hours", "flights": "航空券セール"},
        "brand_label": {"klook": "Klook", "trip": "Trip.com", "nolmate": "NOL mate", "3hours": "3hours"},
        "cat_label": {"tour": "ツアー", "ticket": "チケット・パス", "stay": "交通・宿泊", "esim": "eSIM", "flight": "航空券"},
        "updated": "確認日", "count_pre": "", "count_post": "件を表示",
        "search_ph": "都市・体験・ブランドで検索（例：大阪、eSIM、USJ）",
        "chip_all": "すべて", "chip_urgent": "締切間近", "chip_new": "新着（NEW）", "chip_code": "クーポンコードあり",
        "chip_discount": "割引率順", "chip_flights": "航空券セール",
        "tab_best": "ベスト", "tab_region": "地域", "tab_cat": "カテゴリ",
        "sec_lang": "言語別", "sec_region": "地域別", "sec_best": "ベスト別",
        "sec_lang_note": "他の言語ページへ移動", "sec_region_note": "地域をタップすると下の一覧が絞り込まれます",
        "sec_cat_note": "カテゴリをタップすると下の一覧が絞り込まれます",
        "sec_best_note": "ベスト TOP 3 — タップすると該当カードへ移動",
        "sort_label": "並び替え", "sort_deadline": "締切が近い順", "sort_new": "新着順", "sort_discount": "割引率順",
        "best_caption": "ベスト基準：確認日・割引率・締切間近", "close": "閉じる",
        "copy": "コピー", "copied": "コピーしました", "code": "クーポンコード", "go": "予約・購入へ",
        "ends": "まで", "no_deadline": "期限表記なし", "verified": "確認", "new_badge": "NEW", "urgent_badge": "締切間近",
        "empty": "条件に合うセールはありません。検索語やフィルターを変えてください。",
        "disclosure": "このページにはアフィリエイトリンクが含まれており、リンク経由の予約・購入で当方に手数料が入る場合があります。価格は確認日時点のもので、決済時に変動する場合があります。",
        "flight_disclaimer": "航空券の運賃はリアルタイムで変動します。下記は 2026-12-25 に Trip.com ページで確認した最安値で、出発日・航空会社・空席状況により決済額が変わります。表示価格は税込です。",
        "footer_note": "価格・割引・期限は各カードに記載の確認時点のものです。予約前に販売ページで最終金額と条件をご確認ください。",
        "region": {"kr": "韓国", "jp": "日本", "tw": "台湾", "th": "タイ", "vn": "ベトナム", "cn": "中国",
                   "hk": "香港", "mo": "マカオ", "eu": "ヨーロッパ", "asia": "アジア", "global": "グローバル"},
        "faq": [
            ["このサイトのクーポンコードはどこで確認したものですか？",
             "Klook・Trip.com の公式ページで確認できた内容だけを掲載し、各カードに確認日を記載しています。価格・在庫は決済時に変わる場合があります。"],
            ["このページのクーポンコードは使えますか？",
             "2027-01-02 時点で有効なコードのみ掲載しています：3hours 専用 Klook クーポン3種（세시간전2701〜2703・3/31まで）、ヨーロッパツアー20%（27KLKEUTOUR20%・1/31まで・Klook アフィリエイトメール基準）、フィリピンホテル10%（SWITCHTOSUMMERHT10・1/15まで）、ホテルフェスタ香港ホテル3万ウォン（HKHOLICHOTEL3）・KakaoPayホテル5%（WNNWKKP27HOTJAN・1/31まで）、大阪周遊パス10%（10OFFOAP）、Europcar レンタカー30%（KR30OFFEUROPCAR・1/8まで）、Mastercard ホテル22%（MC22OFFHOTEL）、Hertz 15%（CARRENTALHERTZ）、常設の HOTELONAPP・TAKAYAMA2800・JR BUSAN26・JRWDELIVERY・HQHOTEL24・HQATT24 です。12/31 に終了したヨーロッパツアー20%（KLKEUTOUR20%）、日本冬5%（TNA5223128）、日本ホテル7%、上海ディズニー15% は削除しました。決済画面での適用は未確認なので決済時にご確認ください。"],
            ["航空券のセールはどこですか？",
             "上部の「航空券セール」から Trip.com の最安値・キャンペーンを確認できます。"],
        ],
    },
    "th": {
        "html_lang": "th", "hreflang": "th", "native": "ภาษาไทย", "short": "TH", "og_locale": "th_TH",
        "site": "ศูนย์รวมโค้ดท่องเที่ยว",
        "site_desc": "โค้ดส่วนลด ดีลท่องเที่ยว และตั๋วเครื่องบินราคาถูกจาก Klook และ Trip.com",
        "h1": {"home": "ศูนย์รวมโค้ดท่องเที่ยว", "klook": "โค้ดและดีล Klook", "trip": "ดีลและ eSIM Trip.com",
               "nolmate": "ดีล NOL mate", "3hours": "ดีล 3hours", "flights": "ดีลตั๋วเครื่องบินและราคาถูกสุด"},
        "sub": {"home": "รวบรวมเฉพาะโค้ดส่วนลดและดีลท่องเที่ยวจากหน้าเว็บทางการของ Klook และ Trip.com ที่ตรวจสอบแล้ว",
                "klook": "ทัวร์ ตั๋ว และบัตรผ่านจากหน้าเว็บทางการ Klook (หน้าเว็บภาษาไทย)",
                "trip": "ดีล eSIM และกิจกรรมจากหน้าเว็บทางการ Trip.com",
                "nolmate": "ดีล NOL mate", "3hours": "ดีล 3hours",
                "flights": "ราคาตั๋วเครื่องบินถูกสุดและโปรโมชั่นจาก Trip.com ราคาเปลี่ยนแปลงได้ตลอดเวลา"},
        "nav": {"home": "ทั้งหมด", "klook": "Klook", "trip": "Trip.com", "nolmate": "NOL mate", "3hours": "3hours", "flights": "ดีลตั๋วเครื่องบิน"},
        "brand_label": {"klook": "Klook", "trip": "Trip.com", "nolmate": "NOL mate", "3hours": "3hours"},
        "cat_label": {"tour": "ทัวร์", "ticket": "ตั๋ว・บัตรผ่าน", "stay": "การเดินทาง・ที่พัก", "esim": "eSIM", "flight": "ตั๋วเครื่องบิน"},
        "updated": "ตรวจสอบ", "count_pre": "แสดง ", "count_post": " รายการ",
        "search_ph": "ค้นหาเมือง กิจกรรม แบรนด์ (เช่น โอซาก้า, eSIM, USJ)",
        "chip_all": "ทั้งหมด", "chip_urgent": "ใกล้หมดเวลา", "chip_new": "ใหม่ (NEW)", "chip_code": "มีโค้ดส่วนลด",
        "chip_discount": "ลดมากสุด", "chip_flights": "ดีลตั๋วเครื่องบิน",
        "tab_best": "ยอดนิยม", "tab_region": "ภูมิภาค", "tab_cat": "หมวดหมู่",
        "sec_lang": "ตามภาษา", "sec_region": "ตามภูมิภาค", "sec_best": "ยอดเยี่ยม",
        "sec_lang_note": "ไปยังภาษาอื่น", "sec_region_note": "แตะภูมิภาคเพื่อกรองรายการด้านล่าง",
        "sec_cat_note": "แตะหมวดหมู่เพื่อกรองรายการด้านล่าง",
        "sec_best_note": "3 อันดับยอดนิยม — แตะเพื่อไปยังการ์ดนั้น",
        "sort_label": "เรียงตาม", "sort_deadline": "ใกล้สุดก่อน", "sort_new": "ล่าสุด", "sort_discount": "ลดมากสุด",
        "best_caption": "เกณฑ์ยอดนิยม: วันที่ตรวจสอบ · ส่วนลด · ใกล้หมดเวลา", "close": "ปิด",
        "copy": "คัดลอก", "copied": "คัดลอกแล้ว", "code": "โค้ดส่วนลด", "go": "ไปที่ข้อเสนอ",
        "ends": "ถึง", "no_deadline": "ไม่ระบุวันสิ้นสุด", "verified": "ตรวจสอบ", "new_badge": "NEW", "urgent_badge": "ใกล้หมดเวลา",
        "empty": "ไม่พบดีลที่ตรงเงื่อนไข ลองเปลี่ยนคำค้นหรือตัวกรอง",
        "disclosure": "หน้านี้มีลิงก์พันธมิตร หากคุณจองหรือซื้อผ่านลิงก์ เราอาจได้รับค่าคอมมิชชันโดยไม่มีค่าใช้จ่ายเพิ่มเติม ราคาตรวจสอบ ณ วันที่ระบุและอาจเปลี่ยนแปลงได้ตอนชำระเงิน",
        "flight_disclaimer": "ราคาตั๋วเครื่องบินเปลี่ยนแปลงตลอดเวลา ราคาด้านล่างเป็นราคาถูกสุดที่ตรวจพบบนหน้า Trip.com เมื่อ 25 ธ.ค. 2026 ราคาตอนชำระอาจต่างกันตามวันเดินทาง สายการบิน และที่นั่ง ราคารวมภาษีแล้ว",
        "footer_note": "ราคา ส่วนลด และวันสิ้นสุดเป็นข้อมูล ณ เวลาที่ตรวจสอบตามที่ระบุบนการ์ด โปรดตรวจสอบราคาสุดท้ายและเงื่อนไขในหน้าผู้ให้บริการก่อนจอง",
        "region": {"kr": "เกาหลีใต้", "jp": "ญี่ปุ่น", "tw": "ไต้หวัน", "th": "ไทย", "vn": "เวียดนาม", "cn": "จีน",
                   "hk": "ฮ่องกง", "mo": "มาเก๊า", "eu": "ยุโรป", "asia": "เอเชีย", "global": "ทั่วโลก"},
        "faq": [
            ["โค้ดในหน้านี้ตรวจสอบจากที่ไหน?",
             "เฉพาะข้อมูลที่ตรวจสอบจากหน้าเว็บทางการของ Klook และ Trip.com โดยระบุวันที่ตรวจสอบในแต่ละการ์ด ราคาและสถานะอาจเปลี่ยนตอนชำระเงิน"],
            ["โค้ดส่วนลดในหน้านี้ใช้ได้ไหม?",
             "แสดงเฉพาะโค้ดที่ยังใช้ได้ ณ 2 ม.ค. 2027 ได้แก่ คูปอง Klook เฉพาะ 3hours 3 ใบ (세시간전2701–2703 ถึง 31 มี.ค.), ทัวร์ยุโรป 20% (27KLKEUTOUR20% ถึง 31 ม.ค. ตามอีเมลพันธมิตร Klook), โรงแรมฟิลิปปินส์ 10% (SWITCHTOSUMMERHT10 ถึง 15 ม.ค.), โรงแรมฮ่องกง 30,000 วอน (HKHOLICHOTEL3) และโรงแรมจ่ายผ่าน KakaoPay 5% (WNNWKKP27HOTJAN ถึง 31 ม.ค.), Osaka Amazing Pass 10% (10OFFOAP), Europcar 30% (KR30OFFEUROPCAR ถึง 8 ม.ค.), โรงแรม Mastercard 22% (MC22OFFHOTEL), Hertz 15% (CARRENTALHERTZ) และโค้ดประจำ HOTELONAPP, TAKAYAMA2800, JRBUSAN26, JRWDELIVERY, HQHOTEL24, HQATT24 ส่วนโค้ดที่สิ้นสุด 31 ธ.ค. (ทัวร์ยุโรป 20% KLKEUTOUR20%, ญี่ปุ่นฤดูหนาว 5% TNA5223128, โรงแรมญี่ปุ่น 7%, Shanghai Disney 15%) ถูกลบแล้ว โปรดตรวจสอบการใช้งานตอนชำระเงิน"],
            ["ดีลตั๋วเครื่องบินอยู่ที่ไหน?",
             "เมนู 'ดีลตั๋วเครื่องบิน' ด้านบน รวมราคาถูกสุดและโปรโมชันจาก Trip.com"],
        ],
    },
    "pt": {
        "html_lang": "pt", "hreflang": "pt", "native": "Português", "short": "PT", "og_locale": "pt_BR",
        "site": "Central de Códigos de Viagem",
        "site_desc": "Códigos promocionais, ofertas de viagem e passagens baratas da Klook e Trip.com.",
        "h1": {"home": "Central de Códigos de Viagem", "klook": "Códigos e ofertas Klook", "trip": "Ofertas e eSIM Trip.com",
               "nolmate": "Ofertas NOL mate", "3hours": "Ofertas 3hours", "flights": "Passagens em promoção e tarifas baixas"},
        "sub": {"home": "Códigos promocionais e ofertas de viagem da Klook e Trip.com, apenas o que foi verificado nas páginas oficiais.",
                "klook": "Tours, ingressos e passes das páginas oficiais da Klook (em inglês).",
                "trip": "Ofertas de eSIM e atividades das páginas oficiais da Trip.com.",
                "nolmate": "Ofertas NOL mate.", "3hours": "Ofertas 3hours.",
                "flights": "Tarifas mais baixas e promoções da Trip.com. Os preços mudam em tempo real."},
        "nav": {"home": "Tudo", "klook": "Klook", "trip": "Trip.com", "nolmate": "NOL mate", "3hours": "3hours", "flights": "Passagens"},
        "brand_label": {"klook": "Klook", "trip": "Trip.com", "nolmate": "NOL mate", "3hours": "3hours"},
        "cat_label": {"tour": "Tour", "ticket": "Ingresso · Passe", "stay": "Transporte · Hospedagem", "esim": "eSIM", "flight": "Passagem"},
        "updated": "Verificado", "count_pre": "", "count_post": " ofertas exibidas",
        "search_ph": "Buscar cidade, atividade, marca (ex.: Osaka, eSIM, USJ)",
        "chip_all": "Tudo", "chip_urgent": "Termina em breve", "chip_new": "Novo", "chip_code": "Com código promocional",
        "chip_discount": "Maior desconto", "chip_flights": "Passagens",
        "tab_best": "Destaques", "tab_region": "Regiões", "tab_cat": "Categorias",
        "sec_lang": "Por idioma", "sec_region": "Por região", "sec_best": "Destaques",
        "sec_lang_note": "Ir para outro idioma", "sec_region_note": "Toque na região para filtrar a lista abaixo",
        "sec_cat_note": "Toque em uma categoria para filtrar a lista abaixo",
        "sec_best_note": "Top 3 destaques — toque para ir ao cartão",
        "sort_label": "Ordenar", "sort_deadline": "Por prazo", "sort_new": "Mais recentes", "sort_discount": "Maior desconto",
        "best_caption": "Critérios de destaque: verificado · desconto · termina em breve", "close": "Fechar",
        "copy": "Copiar", "copied": "Copiado", "code": "Código promocional", "go": "Ver oferta",
        "ends": "Até", "no_deadline": "Sem data final listada", "verified": "Verificado", "new_badge": "NOVO", "urgent_badge": "Termina em breve",
        "empty": "Nenhuma oferta encontrada. Tente outra busca ou filtro.",
        "disclosure": "Esta página contém links de afiliados. Podemos receber uma comissão se você reservar ou comprar por eles, sem custo extra. Os preços foram verificados na data indicada e podem mudar no checkout.",
        "flight_disclaimer": "Os preços das passagens mudam em tempo real. Os valores abaixo são as tarifas mais baixas encontradas nas páginas da Trip.com em 25/12/2026; o preço final pode variar conforme a data, a companhia e a disponibilidade. Valores com impostos incluídos.",
        "footer_note": "Preços, descontos e prazos são os verificados no momento indicado em cada cartão. Confirme o valor e as condições finais na página do fornecedor antes de reservar.",
        "region": {"kr": "Coreia do Sul", "jp": "Japão", "tw": "Taiwan", "th": "Tailândia", "vn": "Vietnã", "cn": "China",
                   "hk": "Hong Kong", "mo": "Macau", "eu": "Europa", "asia": "Ásia", "global": "Global"},
        "faq": [
            ["De onde vêm estas ofertas?",
             "Apenas de páginas oficiais da Klook e Trip.com, verificadas na data indicada em cada cartão. Preços e disponibilidade podem mudar no checkout."],
            ["Posso usar os códigos promocionais desta página?",
             "Só ficam os códigos válidos em 02/01/2027: os três cupons Klook exclusivos da 3hours (세시간전2701–2703, até 31/03), tours na Europa 20% (27KLKEUTOUR20%, até 31/01 — conforme o e-mail de parceiros da Klook), hotéis nas Filipinas 10% (SWITCHTOSUMMERHT10, até 15/01), hotéis em Hong Kong 30.000 won (HKHOLICHOTEL3) e hotéis com KakaoPay 5% (WNNWKKP27HOTJAN, até 31/01), Osaka Amazing Pass 10% (10OFFOAP), Europcar 30% (KR30OFFEUROPCAR, até 08/01), hotéis Mastercard 22% (MC22OFFHOTEL), Hertz 15% (CARRENTALHERTZ) e os permanentes HOTELONAPP, TAKAYAMA2800, JRBUSAN26, JRWDELIVERY, HQHOTEL24 e HQATT24. Os códigos encerrados em 31/12 (tours na Europa 20% KLKEUTOUR20%, Japão inverno 5% TNA5223128, hotéis no Japão 7%, Shanghai Disney 15%) foram removidos. A aplicação no checkout ainda não foi verificada; confira no checkout."],
            ["Onde estão as ofertas de passagens?",
             "No menu 'Passagens' — tarifas mais baixas e promoções da Trip.com."],
        ],
    },
}


# ─────────────────────────────────────────────────────────────
# 최상단 핀 섹션 — 최신 쇼츠 주제 3개 (홈 페이지만 · 6개국어)
#   링크는 모두 2026-12-25 실측·검증된 제휴 링크만 사용한다.
#   · 상하이 디즈니 15% 코드(15% 쿠폰)는 12/31 만료 → 2027-01-01 조기예약 할인으로 교체.
#   · 갤럭시 마카오 그랜드 리조트 덱: 2026-11-16~2027-03-25 정비 휴장, 2027-03-26 재개장 예정.
#   · 알펜시아: 기존 리프트권 링크 판매종료(12/17) → 트립닷컴 호텔 2080807(홀리데이 인 리조트 알펜시아).
# ─────────────────────────────────────────────────────────────
def klook_channel_url(url: str, lang: str) -> str:
    """클룩 제휴 URL(?aid=145590)을 채널 라벨 aff_adid 리다이렉트 URL 로 바꾼다.
    k_site 에는 ?aid=145590 을 뗀 www.klook.com 목적지 URL 을 퍼센트 인코딩해 넣는다."""
    if not isinstance(url, str) or "www.klook.com/" not in url or "aid=145590" not in url:
        return url
    u = urlsplit(url)
    q = [(k, v) for k, v in parse_qsl(u.query, keep_blank_values=True) if k.lower() != "aid"]
    clean = urlunsplit((u.scheme, u.netloc, u.path, urlencode(q), ""))
    adid = KLOOK_HUB_ADID[lang]
    return f"https://affiliate.klook.com/redirect?aid={KLOOK_AID}&aff_adid={adid}&k_site={quote(clean, safe='')}"


_GALAXY_KL = {
    "ko": "https://www.klook.com/ko/hotels/detail/490967-galaxy-hotel/?aid=145590",
    "en": "https://www.klook.com/en-US/hotels/detail/490967-galaxy-hotel/?aid=145590",
    "zh": "https://www.klook.com/zh-HK/hotels/detail/490967-galaxy-hotel/?aid=145590",
    "ja": "https://www.klook.com/ja/hotels/detail/490967-galaxy-hotel/?aid=145590",
    "th": "https://www.klook.com/th/hotels/detail/490967-galaxy-hotel/?aid=145590",
    "pt": "https://www.klook.com/en-US/hotels/detail/490967-galaxy-hotel/?aid=145590",
}
_GALAXY_TR = {
    "ko": "https://kr.trip.com/hotels/macau-hotel-detail-344983/galaxy-hotel/?Allianceid=11539907&SID=337265951&trip_sub3=D21686016",
    "en": "https://www.trip.com/hotels/macau-hotel-detail-344983/galaxy-hotel/?Allianceid=11539907&SID=337265951&trip_sub3=D21686016",
    "zh": "https://hk.trip.com/hotels/macau-hotel-detail-344983/galaxy-hotel/?Allianceid=11539907&SID=337265951&trip_sub3=D21686016",
    "ja": "https://jp.trip.com/hotels/macau-hotel-detail-344983/galaxy-hotel/?Allianceid=11539907&SID=337265951&trip_sub3=D21686016",
    "th": "https://th.trip.com/hotels/macau-hotel-detail-344983/galaxy-hotel/?Allianceid=11539907&SID=337265951&trip_sub3=D21686016",
    "pt": "https://br.trip.com/hotels/macau-hotel-detail-344983/galaxy-hotel/?Allianceid=11539907&SID=337265951&trip_sub3=D21686016",
}
_ALP_TR = {
    "ko": "https://kr.trip.com/hotels/pyeongchang-gun-hotel-detail-2080807/holiday-inn-resort-alpensia-pyeongchang-by-ihg/?Allianceid=11539907&SID=337265951&trip_sub3=D21686016",
    "en": "https://www.trip.com/hotels/pyeongchang-gun-hotel-detail-2080807/holiday-inn-resort-alpensia-pyeongchang-by-ihg/?Allianceid=11539907&SID=337265951&trip_sub3=D21686016",
    "zh": "https://hk.trip.com/hotels/pyeongchang-gun-hotel-detail-2080807/holiday-inn-resort-alpensia-pyeongchang-by-ihg/?Allianceid=11539907&SID=337265951&trip_sub3=D21686016",
    "ja": "https://jp.trip.com/hotels/pyeongchang-gun-hotel-detail-2080807/holiday-inn-resort-alpensia-pyeongchang-by-ihg/?Allianceid=11539907&SID=337265951&trip_sub3=D21686016",
    "th": "https://th.trip.com/hotels/pyeongchang-gun-hotel-detail-2080807/holiday-inn-resort-alpensia-pyeongchang-by-ihg/?Allianceid=11539907&SID=337265951&trip_sub3=D21686016",
    "pt": "https://br.trip.com/hotels/pyeongchang-gun-hotel-detail-2080807/holiday-inn-resort-alpensia-pyeongchang-by-ihg/?Allianceid=11539907&SID=337265951&trip_sub3=D21686016",
}
_SD_KL = {
    "ko": "https://www.klook.com/ko/activity/2128-disney-resort-shang-hai/?aid=145590",
    "en": "https://www.klook.com/en-US/activity/2128-disney-resort-shang-hai/?aid=145590",
    "zh": "https://www.klook.com/zh-HK/activity/2128-disney-resort-shang-hai/?aid=145590",
    "ja": "https://www.klook.com/ja/activity/2128-disney-resort-shang-hai/?aid=145590",
    "th": "https://www.klook.com/th/activity/2128-disney-resort-shang-hai/?aid=145590",
    "pt": "https://www.klook.com/en-US/activity/2128-disney-resort-shang-hai/?aid=145590",
}

# 2026-12-28: 최상단 핀 카드의 클룩 링크도 언어별 hub_{lang} 라벨로 변환
_GALAXY_KL = {l: klook_channel_url(u, l) for l, u in _GALAXY_KL.items()}
_SD_KL = {l: klook_channel_url(u, l) for l, u in _SD_KL.items()}

PINS = {
    "ko": {
        "kicker": "최신 쇼츠 주제",
        "title": "쇼츠에서 다룬 여행 3곳",
        "note": "유튜브·스레드 최신 쇼츠에서 소개한 주제를 바로 예약할 수 있게 모았습니다.",
        "foot": "가격·운영 정보는 카드별 확인일(2026-12-25~2027-01-02) 기준이며 결제 시점에 달라질 수 있어요. 이 섹션에는 제휴 링크가 포함되어 있습니다.",
        "cards": [
            {
                "kicker": "마카오 · 호텔", "title": "갤럭시 마카오 — 그랜드 리조트 덱",
                "price": "클룩 1박 ₩245,156~ · 트립닷컴 1박 ₩225,295~",
                "sub": "클룩 1/11 요금 기준 30일 내 최저가 · ★4.9(1K+) / 트립닷컴 2027-01-11~12 시티 디럭스룸 킹 · 9.5/10(1,386)",
                "caveat": "그랜드 리조트 덱은 연례 정비로 2026-11-16~2027-03-25 휴장, 2027-03-26 재개장 예정 · 야외 온수 수영장·자쿠지는 정상 운영",
                "links": [
                    {"label": "클룩에서 보기", "href": _GALAXY_KL["ko"]},
                    {"label": "트립닷컴에서 보기", "href": _GALAXY_TR["ko"]},
                ],
            },
            {
                "kicker": "평창 · 스키 리조트", "title": "홀리데이 인 리조트 알펜시아 평창 (IHG)",
                "price": "트립닷컴에서 객실 예약",
                "sub": "쇼츠 '평창 알펜시아 겨울 기록' 주제 · 날짜별 요금은 트립닷컴 달력에서 확인",
                "caveat": "기존 리프트권 특가는 12/17 판매종료 — 호텔 객실 예약 페이지로 연결합니다.",
                "links": [{"label": "트립닷컴에서 보기", "href": _ALP_TR["ko"]}],
            },
            {
                "kicker": "상하이 · 입장권", "title": "상하이 디즈니랜드 1일 티켓 — 10일 전 예약 시 최대 10% 할인",
                "price": "1일 ₩76,600~ (일반가 ₩78,000) · 2일 ₩141,200~",
                "sub": "4.8(25.8K) · 1M+ 선택 · 즉시 확정 · 10주년·주토피아 랜드 · 2027-01-01 실측",
                "caveat": "12/31까지 적용되던 15% 쿠폰은 종료 — 지금은 10일 전 예약 시 최대 10% 할인으로 판매 중입니다.",
                "links": [
                    {"label": "클룩에서 보기", "href": _SD_KL["ko"]},
                    {"label": "상세 카드 보기", "href": "#ko-klook-2128", "internal": True},
                ],
            },
        ],
    },
    "en": {
        "kicker": "Latest Shorts",
        "title": "Three trips from our latest Shorts",
        "note": "The places and deals from our latest YouTube and Threads Shorts — book them straight from here.",
        "foot": "Prices and operating details are as checked on the date shown on each card (25 Dec 2026 – 2 Jan 2027, KST) and may change at checkout. This section includes affiliate links.",
        "cards": [
            {
                "kicker": "Macau · Hotel", "title": "Galaxy Macau — Grand Resort Deck",
                "price": "Check live prices on Klook and Trip.com",
                "sub": "Klook ★4.9 (1K+ reviews) · Trip.com 9.5/10 (1,386 reviews) — rates vary by date; pick your dates on the calendar",
                "caveat": "The Grand Resort Deck is closed for annual maintenance from 16 Nov 2026 through 25 Mar 2027 (reopening 26 Mar 2027). The outdoor heated pool and jacuzzi stay open.",
                "links": [
                    {"label": "View on Klook", "href": _GALAXY_KL["en"]},
                    {"label": "View on Trip.com", "href": _GALAXY_TR["en"]},
                ],
            },
            {
                "kicker": "Pyeongchang · Ski resort", "title": "Holiday Inn Resort Alpensia Pyeongchang by IHG",
                "price": "Book rooms on Trip.com",
                "sub": "From our Shorts 'Pyeongchang Alpensia winter diary' — rates vary by date; check the calendar",
                "caveat": "The old lift-pass link ended on 17 Dec — this goes to the official hotel booking page.",
                "links": [{"label": "View on Trip.com", "href": _ALP_TR["en"]}],
            },
            {
                "kicker": "Shanghai · Ticket", "title": "Shanghai Disneyland 1-Day Ticket",
                "price": "See live price on Klook",
                "sub": "Klook ★4.8 (25.8K reviews) · 1M+ booked · instant confirmation · 10th anniversary & Zootopia land",
                "caveat": "The 15% code that ran until 31 Dec has ended — the Korean site now sells it with up to 10% off for bookings made 10+ days ahead.",
                "links": [{"label": "View on Klook", "href": _SD_KL["en"]}],
            },
        ],
    },
    "zh": {
        "kicker": "最新 Shorts 主題",
        "title": "最新 Shorts 介紹的 3 個行程",
        "note": "把最新 YouTube・Threads Shorts 介紹的主題整理出來，可以直接點連結預訂。",
        "foot": "價格與營業資訊以各卡片確認日（2026-12-25～2027-01-02，KST）為準，結帳時可能變動。本區含有聯盟連結。",
        "cards": [
            {
                "kicker": "澳門 · 酒店", "title": "澳門銀河酒店 — 天浪淘園",
                "price": "Klook HK$1,440.8 起／晚（1月11日價格・30日內最低價）",
                "sub": "Klook 評分 4.9（1K+ 則評價）· 亦可到 Trip.com 比較其他日期",
                "caveat": "天浪淘園年度維修：2026-11-16 至 2027-03-25 暫停開放，2027-03-26 重新開放 · 戶外恆溫泳池及按摩池照常開放",
                "links": [
                    {"label": "在 Klook 查看", "href": _GALAXY_KL["zh"]},
                    {"label": "在 Trip.com 查看", "href": _GALAXY_TR["zh"]},
                ],
            },
            {
                "kicker": "平昌 · 滑雪度假村", "title": "平昌阿爾卑西亞假日度假酒店（IHG）",
                "price": "在 Trip.com 預訂客房",
                "sub": "Shorts「平昌阿爾卑西亞冬季紀錄」主題 · 房價依日期變動，請於日曆查看",
                "caveat": "舊的纜車票連結已於 12/17 停售 — 改為官方酒店預訂頁。",
                "links": [{"label": "在 Trip.com 查看", "href": _ALP_TR["zh"]}],
            },
            {
                "kicker": "上海 · 門票", "title": "上海迪士尼樂園 1 日門票",
                "price": "價格請於 Klook 頁面查看",
                "sub": "Klook 評分 4.8（25.8K 則評價）· 1M+ 人預訂 · 即時確認 · 10 週年・動物方城市園區",
                "caveat": "原本至 12/31 的 15% 代碼已結束 — 韓國站現以「10 天前預訂最高 10% 折扣」販售中。",
                "links": [{"label": "在 Klook 查看", "href": _SD_KL["zh"]}],
            },
        ],
    },
    "ja": {
        "kicker": "最新ショート",
        "title": "最新ショートで紹介した3つの旅",
        "note": "YouTube・Threads の最新ショートで紹介したテーマを、そのまま予約できるようにまとめました。",
        "foot": "価格・営業情報は各カードの確認日（2026-12-25〜2027-01-02・KST）時点のもので、決済時に変わる場合があります。このセクションにはアフィリエイトリンクが含まれます。",
        "cards": [
            {
                "kicker": "マカオ · ホテル", "title": "ギャラクシー・マカオ — グランド・リゾート・デッキ",
                "price": "料金は Klook・Trip.com のページで確認",
                "sub": "Klook 評価 4.9（1K+ 件）· Trip.com 9.5/10（1,386 件）· 料金は日付により変動",
                "caveat": "グランド・リゾート・デッキは年次メンテナンスのため 2026-11-16〜2027-03-25 休業、2027-03-26 再開予定 · 屋外温水プールとジャグジーは営業中",
                "links": [
                    {"label": "Klook で見る", "href": _GALAXY_KL["ja"]},
                    {"label": "Trip.com で見る", "href": _GALAXY_TR["ja"]},
                ],
            },
            {
                "kicker": "平昌 · スキーリゾート", "title": "ホリデイ・イン・リゾート・アルペンシア平昌（IHG）",
                "price": "Trip.com で客室を予約",
                "sub": "ショート「平昌アルペンシア 冬の記録」のテーマ · 料金は日付により変動します",
                "caveat": "リフト券の旧リンクは 12/17 に販売終了 — 公式ホテル予約ページにしています。",
                "links": [{"label": "Trip.com で見る", "href": _ALP_TR["ja"]}],
            },
            {
                "kicker": "上海 · チケット", "title": "上海ディズニーランド 1デー・チケット",
                "price": "料金は Klook ページで確認",
                "sub": "Klook 評価 4.8（25.8K 件）· 1M+ 予約 · 即時確定 · 10周年・ズートピアランド",
                "caveat": "12/31 までの15%クーポンコードは終了 — 韓国サイトでは現在「10日前予約で最大10%オフ」で販売中です。",
                "links": [{"label": "Klook で見る", "href": _SD_KL["ja"]}],
            },
        ],
    },
    "th": {
        "kicker": "Shorts ล่าสุด",
        "title": "3 ทริปจาก Shorts ล่าสุดของเรา",
        "note": "หัวข้อจาก YouTube และ Threads Shorts ล่าสุด กดจองได้ทันทีจากหน้านี้",
        "foot": "ราคาและข้อมูลการให้บริการอ้างอิงวันที่ตรวจสอบบนแต่ละการ์ด (25 ธ.ค. 2026 – 2 ม.ค. 2027, KST) และอาจเปลี่ยนตอนชำระเงิน ส่วนนี้มีลิงก์พันธมิตร",
        "cards": [
            {
                "kicker": "มาเก๊า · โรงแรม", "title": "Galaxy Macau — Grand Resort Deck",
                "price": "ดูราคาล่าสุดที่ Klook และ Trip.com",
                "sub": "Klook คะแนน 4.9 (1K+) · Trip.com 9.5/10 (1,386 รีวิว) · ราคาเปลี่ยนตามวันที่เลือก",
                "caveat": "Grand Resort Deck ปิดปรับปรุงประจำปี 16 พ.ย. 2026 – 25 มี.ค. 2027 (เปิดอีกครั้ง 26 มี.ค. 2027) · สระว่ายน้ำระบบทำความร้อนกลางแจ้งและจากุซซี่ยังเปิดให้บริการ",
                "links": [
                    {"label": "ดูที่ Klook", "href": _GALAXY_KL["th"]},
                    {"label": "ดูที่ Trip.com", "href": _GALAXY_TR["th"]},
                ],
            },
            {
                "kicker": "พยองชาง · สกีรีสอร์ต", "title": "Holiday Inn Resort Alpensia Pyeongchang by IHG",
                "price": "จองห้องพักที่ Trip.com",
                "sub": "จาก Shorts 'พยองชาง อัลเพนเซีย บันทึกฤดูหนาว' · ราคาเปลี่ยนตามวันที่เลือก",
                "caveat": "ลิงก์ตั๋วลิฟต์เดิมสิ้นสุดการขายเมื่อ 17 ธ.ค. — ลิงก์นี้ไปที่หน้าจองโรงแรมอย่างเป็นทางการ",
                "links": [{"label": "ดูที่ Trip.com", "href": _ALP_TR["th"]}],
            },
            {
                "kicker": "เซี่ยงไฮ้ · ตั๋ว", "title": "ตั๋ว Shanghai Disneyland 1 วัน",
                "price": "ดูราคาที่หน้า Klook",
                "sub": "Klook คะแนน 4.8 (25.8K) · จองแล้ว 1M+ · ยืนยันทันที · โซน 10 ปีและ Zootopia",
                "caveat": "โค้ดส่วนลด 15% ที่ใช้ได้ถึง 31 ธ.ค. สิ้นสุดแล้ว — ตอนนี้เว็บเกาหลีขายแบบจองล่วงหน้า 10 วันขึ้นไป ลดสูงสุด 10%",
                "links": [{"label": "ดูที่ Klook", "href": _SD_KL["th"]}],
            },
        ],
    },
    "pt": {
        "kicker": "Shorts recentes",
        "title": "Três viagens dos nossos Shorts recentes",
        "note": "Temas dos nossos Shorts mais recentes no YouTube e no Threads — reserve direto por aqui.",
        "foot": "Preços e informações conforme a data de verificação de cada card (25/12/2026 – 02/01/2027, KST) e podem mudar no checkout. Esta seção contém links de afiliados.",
        "cards": [
            {
                "kicker": "Macau · Hotel", "title": "Galaxy Hotel Macau — Grand Resort Deck",
                "price": "Veja o preço atual na Klook e na Trip.com",
                "sub": "Klook 4.9 (1K+ avaliações) · Trip.com 9.5/10 (1.386 avaliações) · preços variam por data",
                "caveat": "O Grand Resort Deck fica fechado para manutenção anual de 16/11/2026 a 25/03/2027 (reabre em 26/03/2027). A piscina aquecida externa e o jacuzzi continuam abertos.",
                "links": [
                    {"label": "Ver na Klook (página em inglês)", "href": _GALAXY_KL["pt"]},
                    {"label": "Ver na Trip.com", "href": _GALAXY_TR["pt"]},
                ],
            },
            {
                "kicker": "Pyeongchang · Estância de esqui", "title": "Holiday Inn Resort Alpensia Pyeongchang by IHG",
                "price": "Reserve quartos na Trip.com",
                "sub": "Do Shorts 'Pyeongchang Alpensia — diário de inverno' · preços variam por data",
                "caveat": "O link antigo do passe de esqui foi encerrado em 17/12 — este é o link oficial de reserva do hotel.",
                "links": [{"label": "Ver na Trip.com", "href": _ALP_TR["pt"]}],
            },
            {
                "kicker": "Xangai · Ingresso", "title": "Ingresso Shanghai Disneyland — 1 dia",
                "price": "Veja o preço na Klook",
                "sub": "Klook 4.8 (25,8K avaliações) · 1M+ reservas · confirmação imediata · 10º aniversário e Zootopia (página em inglês)",
                "caveat": "O código de 15% que valia até 31/12 terminou — o site coreano agora vende com até 10% de desconto para reservas feitas com 10 dias ou mais de antecedência.",
                "links": [{"label": "Ver na Klook", "href": _SD_KL["pt"]}],
            },
        ],
    },
}


def pin_card(c):
    out = ['<article class="pin">', '<div class="pin-top">',
           f'<p class="pin-kicker">{esc(c["kicker"])}</p>',
           '<span class="pin-badge">Shorts</span>', '</div>',
           f'<h3>{esc(c["title"])}</h3>']
    if c.get("price"):
        out.append(f'<p class="pin-price">{esc(c["price"])}</p>')
    if c.get("sub"):
        out.append(f'<p class="pin-sub">{esc(c["sub"])}</p>')
    if c.get("code"):
        out.append('<p class="codebox">'
                   f'<span class="k">{esc(c.get("code_label", "code"))}</span><b>{esc(c["code"])}</b>'
                   f'<button type="button" class="copy" data-code="{esc(c["code"])}">{esc(c.get("copy_label", "Copy"))}</button>'
                   '</p>')
        if c.get("code_note"):
            out.append(f'<p class="codenote">{esc(c["code_note"])}</p>')
    if c.get("caveat"):
        out.append(f'<p class="pin-caveat">{esc(c["caveat"])}</p>')
    if c.get("links"):
        ls = []
        for i, l in enumerate(c["links"]):
            cls = "pin-link" if i == 0 else "pin-link alt"
            if l.get("internal"):
                ls.append(f'<a class="{cls}" href="{esc(l["href"])}">{esc(l["label"])}</a>')
            else:
                ls.append(f'<a class="{cls}" href="{esc(l["href"])}" target="_blank" rel="noopener sponsored">{esc(l["label"])}</a>')
        out.append('<div class="pin-links">' + "".join(ls) + '</div>')
    out.append('</article>')
    return "".join(out)


def pins_section(lang):
    p = PINS.get(lang)
    if not p:
        return ""
    cards = "".join(pin_card(c) for c in p["cards"])
    return (
        f'<section class="pins" aria-label="{esc(p["kicker"])}">'
        '<div class="pins-head">'
        f'<p class="pins-kicker">{esc(p["kicker"])}</p>'
        f'<h2 class="pins-title">{esc(p["title"])}</h2>'
        f'<p class="pins-note">{esc(p["note"])}</p>'
        '</div>'
        f'<div class="pin-grid">{cards}</div>'
        f'<p class="pins-foot">{esc(p["foot"])}</p>'
        '</section>'
    )


CSS = """
:root{
  --bg:#FAF8F4; --surface:#FFFFFF; --text:#222220; --muted:#76746E;
  --border:#D1D5DB; --badge-bg:#222220; --badge-txt:#FAF8F4;
  --discount-bg:#FFEBEE; --discount-txt:#C62828;
  --subtle:#F3F4F6; --soft:#F9FAFB; --faint:#9CA3AF; --max:1200px;
  --radius:16px; --shadow:0 1px 2px rgba(34,34,32,.05);
}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;padding:0}
html{scroll-behavior:smooth;scroll-padding-top:76px}
body{background:var(--bg);color:var(--text);font-size:15px;line-height:1.55;word-break:keep-all;overflow-wrap:anywhere;
  font-family:"Pretendard","Noto Sans KR","Apple SD Gothic Neo","Noto Sans TC","PingFang TC","Noto Sans JP","Hiragino Sans","Yu Gothic","Noto Sans Thai","Leelawadee UI","Thonburi","Sukhumvit Set",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
  font-variant-numeric:tabular-nums;-webkit-text-size-adjust:100%}
@media (min-width:768px){body{font-size:16px}}
html[lang="th"] body{line-height:1.6;word-break:normal;font-family:"Noto Sans Thai","Leelawadee UI","Thonburi","Sukhumvit Set","Noto Sans KR","Noto Sans TC","Noto Sans JP",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
html[lang="en"] body,html[lang="pt"] body{word-break:normal}
html[lang="th"] h1,html[lang="th"] h3,html[lang="th"] .price{line-height:1.5}
html[lang="th"] .mainnav a,html[lang="th"] .langs a,html[lang="th"] .tab,html[lang="th"] .chip,html[lang="th"] .sortchip,html[lang="th"] .b,html[lang="th"] .go,html[lang="th"] .copy,html[lang="th"] .bestlist .bt{line-height:1.6}
a{color:inherit}
:focus-visible{outline:2px solid var(--text);outline-offset:2px}
.wrap{max-width:var(--max);margin:0 auto;padding:0 16px 56px}
.topbar{position:sticky;top:0;z-index:40;background:var(--bg);border-bottom:1px solid var(--border)}
.topbar-inner{max-width:var(--max);margin:0 auto;padding:8px 16px;display:flex;align-items:center;gap:12px;min-width:0}
.mark{flex:0 0 auto;font-weight:800;font-size:17px;letter-spacing:-.02em;line-height:1.3;text-decoration:none;white-space:nowrap}
.langwrap{position:relative;flex:1 1 auto;min-width:0}
.langs{display:flex;flex-wrap:nowrap;align-items:center;gap:6px;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch;white-space:nowrap;font-size:13px;padding:2px 24px 2px 0;padding-right:24px;scroll-padding-right:24px;min-width:0}
.langs::-webkit-scrollbar{display:none}
.langs a{flex:0 0 auto;flex-shrink:0;display:inline-flex;align-items:center;min-height:34px;padding:0 12px;border:1px solid var(--border);border-radius:999px;background:var(--surface);color:var(--muted);font-size:13px;font-weight:600;line-height:1.3;text-decoration:none;white-space:nowrap}
.langs a[aria-current="true"]{background:var(--badge-bg);border-color:var(--badge-bg);color:var(--badge-txt)}
.scrollwrap{position:relative;min-width:0}
.langfade,.scrollfade{position:absolute;top:0;right:0;bottom:0;width:28px;pointer-events:none;background:linear-gradient(to right,rgba(250,248,244,0),var(--bg) 95%);opacity:1;transition:opacity .15s ease}
.scrollwrap:not(.has-overflow) .scrollfade,.scrollwrap.at-end .scrollfade,.langwrap.at-end .langfade{opacity:0}
.mainnav{display:flex;gap:8px;overflow-x:auto;padding:12px 24px 2px 0;padding-right:24px;scroll-padding-right:24px;scrollbar-width:none;-webkit-overflow-scrolling:touch;min-width:0;white-space:nowrap}
.mainnav::-webkit-scrollbar{display:none}
.mainnav a{flex:0 0 auto;display:inline-flex;align-items:center;min-height:40px;padding:0 16px;border-radius:999px;background:var(--surface);border:1px solid var(--border);color:var(--muted);font-size:14px;font-weight:700;line-height:1.35;text-decoration:none;white-space:nowrap}
.mainnav a[aria-current="page"]{background:var(--badge-bg);border-color:var(--badge-bg);color:var(--badge-txt)}
.head{display:grid;gap:10px;padding:12px 0 2px}
.head-top{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 14px;min-width:0}
.hero{padding:18px 2px 4px;display:grid;gap:8px}
.kicker{margin:0;font-size:12.5px;letter-spacing:.04em;color:var(--muted);text-transform:uppercase;font-weight:600}
h1{margin:0;font-size:clamp(26px,5.4vw,36px);line-height:1.18;letter-spacing:-.03em;font-weight:800;text-wrap:balance}
.tagline{margin:0;color:var(--muted);font-size:15px;line-height:1.55;max-width:64ch}
.disc{margin:8px 0 0;padding:10px 12px;border:1px solid var(--border);border-radius:12px;background:var(--soft);color:var(--muted);font-size:12.5px;line-height:1.6}
.panel{margin-top:18px;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:14px;display:grid;gap:10px;min-width:0;box-shadow:var(--shadow)}
.panel h2{margin:0;font-size:13px;letter-spacing:.06em;color:var(--muted);font-weight:700;text-transform:uppercase}
.panel .hint{margin:0;font-size:13px;color:var(--muted)}
.langgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
@media (min-width:560px){.langgrid{grid-template-columns:repeat(3,minmax(0,1fr))}}
.langcard{display:flex;align-items:center;justify-content:space-between;gap:6px;min-height:48px;padding:0 12px;border-radius:12px;background:var(--soft);border:1px solid var(--border);text-decoration:none;font-size:14px;font-weight:700;min-width:0}
.langcard span{color:var(--muted);font-weight:600;font-size:12px;white-space:nowrap}
.langcard[aria-current="true"]{background:var(--badge-bg);border-color:var(--badge-bg);color:var(--badge-txt)}
.viewtabs{margin-top:18px;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:10px;display:grid;gap:10px;min-width:0;box-shadow:var(--shadow)}
.tabbar{display:flex;gap:4px;background:var(--subtle);border-radius:999px;padding:4px;min-width:0}
.tab{flex:1 1 0;min-width:0;min-height:42px;padding:0 8px;border:0;border-radius:999px;background:transparent;color:var(--muted);font:inherit;font-size:13.5px;font-weight:700;line-height:1.35;cursor:pointer;white-space:nowrap}
.tab[aria-selected="true"]{background:var(--badge-bg);color:var(--badge-txt);box-shadow:0 1px 2px rgba(0,0,0,.08)}
.tab:active{background:var(--surface)}
.tab[aria-selected="true"]:active{background:#3A3A36}
.tabpanel{min-width:0;display:grid;gap:8px}
.tabpanel .hint{margin:0;font-size:13px;color:var(--muted);line-height:1.5}
.bestlist{display:grid;gap:8px;margin:0;padding:0;list-style:none;min-width:0}
@media (min-width:820px){.bestlist{grid-template-columns:repeat(3,minmax(0,1fr))}}
.bestlist li{min-width:0}
.bestlist a{display:flex;align-items:center;gap:10px;min-height:46px;padding:8px 10px;border-radius:12px;background:var(--soft);border:1px solid var(--border);text-decoration:none;font-size:14px;min-width:0}
.bestlist a:active{background:var(--subtle)}
.bestlist .rank{flex:0 0 auto;width:24px;height:24px;border-radius:999px;background:var(--badge-bg);color:var(--badge-txt);font-size:12px;font-weight:800;display:inline-flex;align-items:center;justify-content:center}
.bestlist .bt{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;line-height:1.5}
.bestlist .bd{flex:0 0 auto;font-weight:800;color:var(--discount-txt);font-size:13px;white-space:nowrap}
.chips{display:flex;flex-wrap:nowrap;gap:8px;overflow-x:auto;padding:2px 24px 2px 0;padding-right:24px;scroll-padding-right:24px;scrollbar-width:none;-webkit-overflow-scrolling:touch;min-width:0;white-space:nowrap}
.chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto;min-height:40px;padding:0 14px;border:1px solid var(--border);border-radius:999px;background:var(--surface);color:var(--muted);font:inherit;font-size:13.5px;font-weight:700;line-height:1.35;cursor:pointer;white-space:nowrap}
.chip[aria-pressed="true"]{background:var(--badge-bg);border-color:var(--badge-bg);color:var(--badge-txt)}
.chip:active{background:var(--subtle)}
.chip[aria-pressed="true"]:active{background:#3A3A36}
.chip.link{text-decoration:none;display:inline-flex;align-items:center;color:var(--text);border-color:var(--border);background:var(--soft)}
.chip-spacer{flex:0 0 12px;width:12px;min-width:12px;pointer-events:none}
.viewtabs .scrollfade{background:linear-gradient(to right,rgba(255,255,255,0),var(--surface) 95%)}
.controls{margin-top:16px;display:grid;gap:10px;min-width:0}
.search{display:flex;align-items:center;gap:8px;background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:0 12px;min-height:48px;min-width:0}
.search:focus-within{border-color:var(--text);box-shadow:0 0 0 3px rgba(34,34,32,.06)}
.search svg{flex:none;width:18px;height:18px;color:var(--muted)}
.search input{flex:1;min-width:0;border:0;outline:0;background:transparent;color:var(--text);font:inherit;font-size:15px;padding:10px 0;appearance:none}
.search input::placeholder{color:var(--faint)}
.search input::-webkit-search-cancel-button{-webkit-appearance:none}
.meta{font-size:13px;color:var(--muted)}
.sortrow{display:flex;align-items:flex-start;gap:8px;flex-wrap:wrap;min-width:0}
.sortchips{display:flex;flex-wrap:wrap;gap:8px;min-width:0;flex:1 1 auto}
.sortchip{flex:0 1 auto;min-height:40px;padding:0 14px;border:1px solid var(--border);border-radius:999px;background:var(--surface);color:var(--text);font:inherit;font-size:13.5px;font-weight:700;line-height:1.35;cursor:pointer;white-space:nowrap}
.sortchip[aria-pressed="true"]{background:var(--badge-bg);border-color:var(--badge-bg);color:var(--badge-txt)}
.sortchip:active{background:var(--subtle)}
.sortchip[aria-pressed="true"]:active{background:#3A3A36}
.best-caption{margin:10px 2px 0;font-size:12.5px;line-height:1.5;color:var(--muted)}
.grid{margin-top:12px;display:grid;grid-template-columns:minmax(0,1fr);gap:12px;min-width:0}
@media (min-width:768px){.grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}}
@media (min-width:1100px){.grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}}
.card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:16px;display:flex;flex-direction:column;gap:8px;min-width:0;scroll-margin-top:76px;box-shadow:var(--shadow)}
.card:target{outline:2px solid var(--text);outline-offset:2px}
.card-top{display:flex;justify-content:space-between;align-items:flex-start;gap:8px;min-width:0}
.brand{display:inline-flex;align-items:center;gap:6px;flex:1 1 auto;min-width:0;font-size:12.5px;font-weight:700;color:var(--muted);line-height:1.45}
.brand-t{min-width:0;overflow-wrap:anywhere}
.dot{width:8px;height:8px;border-radius:999px;background:var(--badge-bg);display:inline-block;flex:none}
.badges{display:flex;flex-wrap:wrap;justify-content:flex-end;gap:4px;min-width:0;flex:0 1 auto}
.b{display:inline-flex;align-items:center;flex-shrink:0;min-height:24px;padding:1px 8px;border-radius:999px;font-size:11.5px;font-weight:800;letter-spacing:.02em;white-space:nowrap;line-height:1.5}
.b.best{background:var(--badge-bg);color:var(--badge-txt)}
.b.new{background:var(--surface);color:var(--text);border:1px solid var(--text)}
.b.urgent{background:var(--discount-bg);color:var(--discount-txt);border:1px solid #FECDD3}
.b.off{background:var(--subtle);color:var(--text);border:1px solid var(--border)}
.b.disc{background:var(--discount-bg);color:var(--discount-txt);border:1px solid #FECDD3}
.card h3{margin:0;font-size:17px;line-height:1.38;font-weight:800;letter-spacing:-.01em;text-wrap:balance;min-width:0}
.price-row{display:flex;align-items:center;flex-wrap:wrap;gap:6px 8px;min-width:0}
.price{font-size:clamp(21px,2.8vw,24px);font-weight:800;letter-spacing:-.015em;line-height:1.25}
.was{font-size:13px;color:var(--muted);text-decoration:line-through}
.save{font-weight:800}
.note{margin:0;font-size:14px;line-height:1.55;color:var(--muted)}
.codebox{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:0;padding:10px 12px;border-radius:12px;background:var(--soft);border:1px dashed var(--border);font-size:13px;line-height:1.5}
.codebox .k{color:var(--muted);font-size:12.5px}
.codebox b{font-family:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace;font-size:14px;letter-spacing:.03em;overflow-wrap:anywhere}
.copy{margin-left:auto;min-height:48px;padding:0 16px;border:0;border-radius:999px;background:var(--badge-bg);color:var(--badge-txt);font:inherit;font-size:13px;font-weight:800;line-height:1.5;cursor:pointer;white-space:nowrap}
.copy:active{background:#3A3A36}
.codenote{margin:0;font-size:12px;line-height:1.5;color:var(--muted)}
.terms{margin:auto 0 0;padding-top:2px;display:flex;flex-wrap:wrap;gap:4px 10px;font-size:12.5px;color:var(--muted);line-height:1.55}
.dl{display:inline-flex;align-items:center;gap:5px;font-weight:700;color:var(--text)}
.dl .dot{background:var(--muted)}
.dl.urgent{color:var(--discount-txt)}
.dl.urgent .dot{background:var(--discount-txt)}
.foot{margin-top:2px;display:flex;flex-wrap:wrap;align-items:center;gap:8px 10px}
.verified{flex:1 1 100px;min-width:0;font-size:12px;line-height:1.45;color:var(--muted)}
.go{flex:0 0 auto;min-height:48px;padding:0 18px;display:inline-flex;align-items:center;justify-content:center;border-radius:12px;background:var(--badge-bg);color:var(--badge-txt);font-size:14px;font-weight:800;line-height:1.4;text-decoration:none;white-space:nowrap}
.go:active{background:#3A3A36}
.empty{padding:36px 12px;text-align:center;color:var(--muted);font-size:14px}
.section-title{margin:28px 4px 0;font-size:13px;letter-spacing:.06em;color:var(--muted);font-weight:700;text-transform:uppercase}
.footnote{margin:22px 2px 0;font-size:12.5px;line-height:1.6;color:var(--muted)}
.disclosure{margin:14px 0 0;padding:12px 14px;border:1px solid var(--border);border-radius:12px;background:var(--soft);font-size:12.5px;line-height:1.6;color:var(--muted)}
.toast{position:fixed;left:50%;bottom:22px;transform:translate(-50%,16px);display:flex;align-items:center;gap:10px;background:var(--badge-bg);color:var(--badge-txt);padding:8px 8px 8px 16px;border-radius:999px;font-size:13.5px;font-weight:700;line-height:1.5;opacity:0;pointer-events:none;transition:opacity .18s ease,transform .18s ease;z-index:50;max-width:calc(100vw - 32px);box-shadow:0 8px 24px rgba(0,0,0,.16)}
.toast.show{opacity:1;transform:translate(-50%,0);pointer-events:auto}
.toast-msg{min-width:0;overflow-wrap:anywhere}
.toast-close{flex:0 0 auto;width:32px;height:32px;min-width:32px;border:0;border-radius:999px;background:rgba(250,248,244,.16);color:var(--badge-txt);font:inherit;font-size:15px;font-weight:800;line-height:1;cursor:pointer;display:inline-flex;align-items:center;justify-content:center}
.toast-close:active{background:rgba(250,248,244,.3)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.is-hidden{display:none !important}
.pins{margin-top:18px;display:grid;gap:10px;min-width:0}
.pins-head{display:grid;gap:4px;margin:0 2px;min-width:0}
.pins-kicker{margin:0;font-size:12.5px;letter-spacing:.04em;color:var(--muted);font-weight:700;text-transform:uppercase}
.pins-title{margin:0;font-size:clamp(19px,3.4vw,24px);line-height:1.28;letter-spacing:-.02em;font-weight:800;text-wrap:balance}
.pins-note{margin:0;font-size:13px;line-height:1.5;color:var(--muted)}
.pin-grid{display:grid;grid-template-columns:minmax(0,1fr);gap:10px;min-width:0}
@media (min-width:820px){.pin-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}}
.pin{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:14px;display:flex;flex-direction:column;gap:8px;min-width:0;box-shadow:var(--shadow)}
.pin-top{display:flex;align-items:center;justify-content:space-between;gap:8px;min-width:0}
.pin-kicker{margin:0;font-size:12px;font-weight:700;color:var(--muted);line-height:1.45;min-width:0;overflow-wrap:anywhere}
.pin-badge{flex:0 0 auto;display:inline-flex;align-items:center;min-height:22px;padding:1px 8px;border-radius:999px;background:var(--badge-bg);color:var(--badge-txt);font-size:11px;font-weight:800;letter-spacing:.02em;white-space:nowrap;line-height:1.5}
.pin h3{margin:0;font-size:16.5px;line-height:1.38;font-weight:800;letter-spacing:-.01em;text-wrap:balance;min-width:0;overflow-wrap:anywhere}
.pin-price{margin:0;font-size:15px;font-weight:800;line-height:1.45;min-width:0;overflow-wrap:anywhere}
.pin-sub,.pin-caveat{margin:0;font-size:12.5px;line-height:1.55;color:var(--muted);min-width:0;overflow-wrap:anywhere}
.pin-links{margin:auto 0 0;padding-top:2px;display:flex;flex-wrap:wrap;gap:8px;min-width:0}
.pin-link{flex:1 1 140px;min-width:0;min-height:44px;padding:8px 14px;display:inline-flex;align-items:center;justify-content:center;border-radius:12px;background:var(--badge-bg);color:var(--badge-txt);font-size:13.5px;font-weight:800;line-height:1.35;text-decoration:none;text-align:center;overflow-wrap:anywhere}
.pin-link.alt{background:var(--soft);color:var(--text);border:1px solid var(--border)}
.pin-link:active{background:#3A3A36}
.pin-link.alt:active{background:var(--subtle)}
.pins-foot{margin:0 2px;font-size:12px;line-height:1.5;color:var(--muted)}
html[lang="th"] .pin-kicker,html[lang="th"] .pin-link,html[lang="th"] .pin-badge{line-height:1.6}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none !important}}
"""

JS = r"""
(function(){
  var root = document.documentElement;
  var list = document.getElementById("cards");
  var cards = list ? Array.prototype.slice.call(list.querySelectorAll(".card")) : [];
  var countEl = document.getElementById("count");
  var emptyEl = document.getElementById("empty");
  var searchEl = document.getElementById("q");
  var state = { q: "", region: "all", brand: "all", cat: "all", quick: "", sort: "" };

  function idxOf(c){ return Number(c.getAttribute("data-idx") || 0); }
  function numAttr(c, name, fallback){
    var v = c.getAttribute(name);
    if (v === null || v === "") return fallback;
    var n = Number(v);
    return isNaN(n) ? fallback : n;
  }

  function apply(){
    var terms = state.q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    var shown = 0;
    cards.forEach(function(c){
      var ok = true;
      if (terms.length){
        var hay = c.getAttribute("data-hay") || "";
        for (var i = 0; i < terms.length; i++){ if (hay.indexOf(terms[i]) === -1){ ok = false; break; } }
      }
      if (ok && state.region !== "all" && c.getAttribute("data-region") !== state.region) ok = false;
      if (ok && state.brand !== "all" && c.getAttribute("data-brand") !== state.brand) ok = false;
      if (ok && state.cat !== "all" && c.getAttribute("data-cat") !== state.cat) ok = false;
      if (ok && state.quick === "urgent" && c.getAttribute("data-urgent") !== "1") ok = false;
      if (ok && state.quick === "new" && c.getAttribute("data-new") !== "1") ok = false;
      if (ok && state.quick === "code" && c.getAttribute("data-code") !== "1") ok = false;
      c.classList.toggle("is-hidden", !ok);
      if (ok) shown++;
    });
    if (emptyEl) emptyEl.classList.toggle("is-hidden", shown !== 0);
    if (countEl) countEl.textContent = root.getAttribute("data-count-pre") + shown + root.getAttribute("data-count-post");

    var ordered = cards.slice().sort(function(a, b){
      if (state.sort === "discount"){
        var da = numAttr(a, "data-disc", -1), db = numAttr(b, "data-disc", -1);
        if (da !== db) return db - da;
      } else if (state.sort === "deadline"){
        var ta = numAttr(a, "data-dl", 0), tb = numAttr(b, "data-dl", 0);
        if (ta && tb && ta !== tb) return ta - tb;
        if (ta && !tb) return -1;
        if (!ta && tb) return 1;
      } else if (state.sort === "new"){
        var va = numAttr(a, "data-verified", 0), vb = numAttr(b, "data-verified", 0);
        if (va !== vb) return vb - va;
      }
      return idxOf(a) - idxOf(b);
    });
    if (list) ordered.forEach(function(c){ list.appendChild(c); });
  }

  if (searchEl){
    searchEl.addEventListener("input", function(e){ state.q = e.target.value || ""; apply(); });
  }

  function toggleGroup(attr, value){
    document.querySelectorAll("[" + attr + "]").forEach(function(b){
      b.setAttribute("aria-pressed", value === b.getAttribute(attr) ? "true" : "false");
    });
  }

  document.addEventListener("click", function(e){
    var t = e.target;
    if (!t || !t.closest) return;

    var tab = t.closest("[data-tab]");
    if (tab){
      var name = tab.getAttribute("data-tab");
      document.querySelectorAll("[data-tab]").forEach(function(b){
        var sel = b === tab;
        b.setAttribute("aria-selected", sel ? "true" : "false");
        b.setAttribute("tabindex", sel ? "0" : "-1");
      });
      document.querySelectorAll(".tabpanel").forEach(function(p){
        var show = p.id === "panel-" + name;
        p.classList.toggle("is-hidden", !show);
        if (show) p.removeAttribute("hidden"); else p.setAttribute("hidden", "");
      });
      return;
    }

    if (t.closest("#toast-close")){ hideToast(); return; }

    var sb = t.closest("[data-sort]");
    if (sb){
      var sv = sb.getAttribute("data-sort");
      state.sort = state.sort === sv ? "" : sv;
      toggleGroup("data-sort", state.sort);
      if (cards.length) apply();
      return;
    }

    var qb = t.closest("[data-quick]");
    if (qb){
      var qv = qb.getAttribute("data-quick");
      state.quick = state.quick === qv ? "" : qv;
      toggleGroup("data-quick", state.quick);
      if (cards.length) apply();
      return;
    }

    var bb = t.closest("[data-brand-btn]");
    if (bb){
      state.brand = bb.getAttribute("data-brand-btn");
      toggleGroup("data-brand-btn", state.brand);
      if (cards.length) apply();
      return;
    }

    var rb = t.closest("[data-region-btn]");
    if (rb){
      state.region = rb.getAttribute("data-region-btn");
      toggleGroup("data-region-btn", state.region);
      if (cards.length) apply();
      return;
    }

    var cb = t.closest("[data-cat-btn]");
    if (cb){
      state.cat = cb.getAttribute("data-cat-btn");
      toggleGroup("data-cat-btn", state.cat);
      if (cards.length) apply();
      return;
    }

    var copyBtn = t.closest(".copy");
    if (copyBtn){
      var code = copyBtn.getAttribute("data-code") || "";
      var done = function(){
        showToast(root.getAttribute("data-copied") || "Copied");
        var old = copyBtn.textContent;
        copyBtn.textContent = root.getAttribute("data-copied") || old;
        setTimeout(function(){ copyBtn.textContent = old; }, 1500);
      };
      var fallback = function(){
        try{
          var ta = document.createElement("textarea");
          ta.value = code; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
          document.body.appendChild(ta); ta.select(); document.execCommand("copy"); document.body.removeChild(ta);
        }catch(err){}
      };
      if (navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(code).then(done, function(){ fallback(); done(); });
      } else { fallback(); done(); }
    }
  });

  document.addEventListener("keydown", function(e){
    var t = e.target;
    if (!t || !t.closest) return;
    var tab = t.closest("[data-tab]");
    if (!tab) return;
    var tabs = Array.prototype.slice.call(document.querySelectorAll("[data-tab]"));
    var i = tabs.indexOf(tab);
    var next = -1;
    if (e.key === "ArrowRight") next = (i + 1) % tabs.length;
    else if (e.key === "ArrowLeft") next = (i - 1 + tabs.length) % tabs.length;
    else if (e.key === "Home") next = 0;
    else if (e.key === "End") next = tabs.length - 1;
    if (next >= 0){ e.preventDefault(); tabs[next].focus(); tabs[next].click(); }
  });

  var toastEl = document.getElementById("toast");
  var toastMsg = document.getElementById("toast-msg");
  var toastTimer = null;
  function hideToast(){
    if (!toastEl) return;
    toastEl.classList.remove("show");
    if (toastTimer){ clearTimeout(toastTimer); toastTimer = null; }
  }
  function showToast(msg){
    if (!toastEl) return;
    if (toastMsg) toastMsg.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function(){ toastEl.classList.remove("show"); }, 2600);
  }

  function syncFades(){
    document.querySelectorAll(".langwrap, .scrollwrap").forEach(function(w){
      var sc = w.querySelector(".langs, .chips, .mainnav");
      if (!sc) return;
      var overflow = sc.scrollWidth > sc.clientWidth + 2;
      var atEnd = sc.scrollLeft + sc.clientWidth >= sc.scrollWidth - 2;
      w.classList.toggle("has-overflow", overflow);
      w.classList.toggle("at-end", atEnd);
    });
  }
  document.addEventListener("scroll", function(e){
    var el = e.target;
    if (el && el.classList && (el.classList.contains("langs") || el.classList.contains("chips") || el.classList.contains("mainnav"))) syncFades();
  }, true);
  function revealActiveLang(){
    document.querySelectorAll(".langs").forEach(function(nav){
      var active = nav.querySelector('a[aria-current="true"]');
      if (!active) return;
      var delta = active.getBoundingClientRect().left - nav.getBoundingClientRect().left;
      if (delta < 0 || delta + active.offsetWidth > nav.clientWidth) {
        nav.scrollLeft = Math.max(0, nav.scrollLeft + delta - 12);
      }
    });
    syncFades();
  }
  window.addEventListener("resize", syncFades);
  window.addEventListener("load", function(){ revealActiveLang(); syncFades(); });
  syncFades();
  revealActiveLang();

  if (cards.length) apply();
})();
"""


def esc(s) -> str:
    return html.escape(str(s if s is not None else ""), quote=True)


def days_left(deadline):
    if not deadline:
        return None
    try:
        from datetime import date
        y, m, d = [int(x) for x in deadline.split("-")]
        uy, um, ud = [int(x) for x in UPDATED.split("-")]
        return (date(y, m, d) - date(uy, um, ud)).days
    except Exception:
        return None


def is_urgent(item) -> bool:
    n = days_left(item.get("deadline"))
    return n is not None and 0 <= n <= URGENT_DAYS


def is_new(item) -> bool:
    v = str(item.get("verified") or "")[:10]
    return v in NEW_WINDOW


def short_date(iso: str) -> str:
    try:
        _, m, d = iso.split("-")
        return f"{int(m)}/{int(d)}"
    except Exception:
        return iso


RE_VERIFIED = re.compile(r"(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2}))?")


def verified_sort_key(v) -> int:
    """verified 문자열에서 정렬용 숫자(YYYYMMDDHHMM, 12자리)를 뽑는다."""
    m = RE_VERIFIED.search(str(v or ""))
    if not m:
        return 0
    y, mo, d, hh, mi = m.group(1), m.group(2), m.group(3), m.group(4) or "00", m.group(5) or "00"
    return int(f"{y}{mo}{d}{hh}{mi}")


def deadline_sort_key(d) -> int:
    """deadline 문자열에서 정렬용 숫자(YYYYMMDD)를 뽑는다. 마감일이 없으면 0."""
    if not d:
        return 0
    try:
        y, m, dd = [int(x) for x in str(d).split("-")]
        return y * 10000 + m * 100 + dd
    except Exception:
        return 0


def url_abs(path: str) -> str:
    return f"{BASE_URL}/{path}"


def rel_href(from_path: str, to_path: str) -> str:
    """현재 페이지(from_path)에서 대상 페이지(to_path)로 가는 상대 링크.
    루트 배포(Cloudflare Pages)와 하위 경로 배포(GitHub Pages 프로젝트 사이트) 모두에서 동작한다."""
    start = from_path.rstrip("/") or "."
    target = to_path.rstrip("/") or "."
    rel = posixpath.relpath(target, start)
    if rel == ".":
        return "./"
    return rel.rstrip("/") + "/"


def load_data():
    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    deals = raw.get("deals", [])
    flights = raw.get("flights", [])
    for i, it in enumerate(deals + flights):
        it.setdefault("brand", "trip")
    return raw, deals, flights


def items_for(group: str, lang: str, deals, flights):
    if group == "flights":
        return [d for d in flights if d["lang"] == lang]
    pool = [d for d in deals if d["lang"] == lang]
    if group == "home":
        return pool
    if group == "klook":
        return [d for d in pool if d["brand"] == "klook"]
    if group == "trip":
        return [d for d in pool if d["brand"] == "trip"]
    if group == "nolmate":
        return [d for d in pool if d["brand"] == "nolmate"]
    if group == "3hours":
        return [d for d in pool if d["brand"] == "3hours"]
    return []


def deal_card(item, lang, t, idx, is_flight=False, is_top3=False):
    brand = t["brand_label"].get(item.get("brand", "trip"), item.get("brand", ""))
    cat_label = t["cat_label"].get(item.get("cat", ""), item.get("cat", ""))
    badges = []
    if is_top3:
        badges.append('<span class="b best">TOP 3</span>')
    if is_new(item):
        badges.append(f'<span class="b new">{esc(t["new_badge"])}</span>')
    if is_urgent(item):
        badges.append(f'<span class="b urgent">{esc(t["urgent_badge"])}</span>')
    if is_flight and item.get("route"):
        badges.append(f'<span class="b off">{esc(item["route"])}</span>')

    dl_html = ""
    if not is_flight:
        n = days_left(item.get("deadline"))
        if item.get("deadline") and n is not None:
            cls = "dl urgent" if is_urgent(item) else "dl"
            dday = f" · D-{n}" if n >= 0 else ""
            dl_html = f'<span class="{cls}"><i class="dot"></i>{esc(t["ends"])} {esc(short_date(item["deadline"]))}{esc(dday)}</span>'
        else:
            dl_html = f'<span class="dl"><i class="dot"></i>{esc(t["no_deadline"])}</span>'

    period = f'<span>{esc(item.get("period",""))}</span>' if item.get("period") else ""
    was = f'<span class="was">{esc(item["was"])}</span>' if item.get("was") else ""
    save = f'<span class="save b disc">-{int(item["discount"])}%</span>' if item.get("discount") else ""

    codebox = ""
    if item.get("code"):
        codebox = (
            '<p class="codebox">'
            f'<span class="k">{esc(t["code"])}</span><b>{esc(item["code"])}</b>'
            f'<button type="button" class="copy" data-code="{esc(item["code"])}">{esc(t["copy"])}</button>'
            '</p>'
        )
        if item.get("code_note"):
            codebox += f'<p class="codenote">{esc(item["code_note"])}</p>'

    hay = " ".join(str(item.get(k, "")) for k in ("title", "note", "period", "code", "price", "was", "route", "brand", "cat", "region")).lower()
    disc_attr = int(item["discount"]) if item.get("discount") else -1
    dl_attr = deadline_sort_key(item.get("deadline"))
    ver_attr = verified_sort_key(item.get("verified"))
    raw_cat = item.get("cat", "")
    go_url = klook_channel_url(item["url"], lang) if item.get("brand") == "klook" else item["url"]
    card = (
        f'<article class="card" id="{esc(item["id"])}" data-idx="{idx}" data-region="{esc(item.get("region","global"))}" '
        f'data-brand="{esc(item.get("brand","trip"))}" data-cat="{esc(raw_cat)}" data-code="{1 if item.get("code") else 0}" '
        f'data-urgent="{1 if is_urgent(item) else 0}" data-new="{1 if is_new(item) else 0}" '
        f'data-disc="{disc_attr}" data-dl="{dl_attr}" data-verified="{ver_attr}" data-hay="{esc(hay)}">'
        '<div class="card-top">'
        f'<span class="brand"><i class="dot"></i><span class="brand-t">{esc(brand)} · {esc(cat_label)}</span></span>'
        f'<span class="badges">{"".join(badges)}</span>'
        '</div>'
        f'<h3>{esc(item["title"])}</h3>'
        f'<div class="price-row"><span class="price">{esc(item.get("price",""))}</span>{was}{save}</div>'
        f'<p class="note">{esc(item.get("note",""))}</p>'
        f'{codebox}'
        f'<p class="terms">{dl_html}{period}</p>'
        '<div class="foot">'
        f'<span class="verified">{esc(t["verified"])} {esc(item.get("verified",""))}</span>'
        f'<a class="go" href="{esc(go_url)}" target="_blank" rel="noopener sponsored">{esc(t["go"])}</a>'
        '</div>'
        '</article>'
    )
    return card


def build_page(group, lang, deals, flights):
    t = L[lang]
    items = items_for(group, lang, deals, flights)
    is_flight = group == "flights"

    path = PAGES[group][lang]
    canonical = url_abs(path) if path else f"{BASE_URL}/"
    title_page = t["h1"][group]
    full_title = f'{title_page} | {t["site"]}' if group != "home" else f'{t["site"]} — {t["site_desc"]}'
    desc = t["sub"][group] + " " + (f'{t["updated"]} {UPDATED}.' if lang != "ja" and lang != "zh" else f'{t["updated"]} {UPDATED}')

    # hreflang alternates for the same group (only locales that exist)
    alt_links = []
    for l2, p2 in PAGES[group].items():
        alt_links.append(f'<link rel="alternate" hreflang="{L[l2]["hreflang"]}" href="{esc(url_abs(p2))}">')
    alt_links.append(f'<link rel="alternate" hreflang="x-default" href="{esc(url_abs(PAGES[group]["ko"]))}">')

    # language switcher (same group if present else home)
    lang_links = []
    for l2 in LOCALE_ORDER:
        p2 = PAGES[group].get(l2)
        if p2 is None:
            p2 = HOME[l2]
        cur = ' aria-current="true"' if l2 == lang else ""
        lang_links.append(f'<a href="{esc(rel_href(path, p2))}" hreflang="{L[l2]["hreflang"]}" lang="{L[l2]["html_lang"]}"{cur}>{esc(L[l2]["native"])}</a>')

    # main nav
    nav_links = []
    for g2 in ("home", "klook", "trip", "nolmate", "3hours", "flights"):
        if g2 in PAGES and lang in PAGES[g2]:
            p2 = PAGES[g2][lang]
            cur = ' aria-current="page"' if g2 == group else ""
            nav_links.append(f'<a href="{esc(rel_href(path, p2))}"{cur}>{esc(t["nav"][g2])}</a>')

    # regions present
    regions = []
    for it in items:
        rg = it.get("region", "global")
        if rg not in regions:
            regions.append(rg)
    region_btns = [f'<button type="button" class="chip" data-region-btn="all" aria-pressed="true">{esc(t["chip_all"])}</button>']
    for rg in regions:
        cnt = sum(1 for x in items if x.get("region", "global") == rg)
        region_btns.append(
            f'<button type="button" class="chip" data-region-btn="{esc(rg)}" aria-pressed="false">{esc(t["region"].get(rg, rg))} {cnt}</button>'
        )
    region_chips = (
        '<div class="scrollwrap">'
        f'<div class="chips" role="group" aria-label="{esc(t["tab_region"])}">{"".join(region_btns)}<span class="chip-spacer" aria-hidden="true"></span></div>'
        '<span class="scrollfade" aria-hidden="true"></span>'
        '</div>'
    )

    # categories present
    cats = []
    for it in items:
        c = it.get("cat", "")
        if c and c not in cats:
            cats.append(c)
    cat_btns = [f'<button type="button" class="chip" data-cat-btn="all" aria-pressed="true">{esc(t["chip_all"])}</button>']
    for c in cats:
        cnt = sum(1 for x in items if x.get("cat") == c)
        cat_btns.append(
            f'<button type="button" class="chip" data-cat-btn="{esc(c)}" aria-pressed="false">{esc(t["cat_label"].get(c, c))} {cnt}</button>'
        )
    cat_chips = (
        '<div class="scrollwrap">'
        f'<div class="chips" role="group" aria-label="{esc(t["tab_cat"])}">{"".join(cat_btns)}<span class="chip-spacer" aria-hidden="true"></span></div>'
        '<span class="scrollfade" aria-hidden="true"></span>'
        '</div>'
    )

    # brand filter chips (only when the page mixes several brands)
    brands = []
    for it in items:
        b = it.get("brand", "trip")
        if b not in brands:
            brands.append(b)
    brand_row = ""
    if len(brands) > 1 and not is_flight:
        bs = [f'<button type="button" class="chip" data-brand-btn="all" aria-pressed="true">{esc(t["chip_all"])}</button>']
        for b in brands:
            cnt = sum(1 for x in items if x.get("brand") == b)
            bs.append(f'<button type="button" class="chip" data-brand-btn="{esc(b)}" aria-pressed="false">{esc(t["brand_label"].get(b, b))} {cnt}</button>')
        brand_row = (
            '<div class="scrollwrap">'
            f'<div class="chips" role="group" aria-label="Brand filter">{"".join(bs)}<span class="chip-spacer" aria-hidden="true"></span></div>'
            '<span class="scrollfade" aria-hidden="true"></span>'
            '</div>'
        )

    # best: top 3 by discount (fallback: first 3 items)
    best = sorted([x for x in items if x.get("discount")], key=lambda x: (-int(x["discount"]), x["title"]))[:3]
    top3 = best if best else items[:3]
    top3_ids = set(str(x["id"]) for x in top3)
    best_html = ""
    if best:
        lis = []
        for i, b in enumerate(best, 1):
            lis.append(
                f'<li><a href="#{esc(b["id"])}"><span class="rank">{i}</span>'
                f'<span class="bt">{esc(b["title"])}</span><span class="bd">-{int(b["discount"])}%</span></a></li>'
            )
        best_html = f'<ol class="bestlist">{"".join(lis)}</ol>'
    elif items:
        lis = []
        for i, b in enumerate(items[:3], 1):
            lis.append(
                f'<li><a href="#{esc(b["id"])}"><span class="rank">{i}</span>'
                f'<span class="bt">{esc(b["title"])}</span><span class="bd">{esc(b.get("price",""))}</span></a></li>'
            )
        best_html = f'<ol class="bestlist">{"".join(lis)}</ol>'
    else:
        best_html = f'<p class="hint">{esc(t["sec_best_note"])}</p>'

    # quick filter chips (visible, horizontally scrollable)
    quick = [
        f'<button type="button" class="chip" data-quick="urgent" aria-pressed="false">{esc(t["chip_urgent"])}</button>',
        f'<button type="button" class="chip" data-quick="new" aria-pressed="false">{esc(t["chip_new"])}</button>',
        f'<button type="button" class="chip" data-quick="code" aria-pressed="false">{esc(t["chip_code"])}</button>',
    ]
    if group != "flights":
        quick.append(f'<a class="chip link" href="{esc(rel_href(path, PAGES["flights"][lang]))}">{esc(t["chip_flights"])}</a>')
    quick_row = (
        '<div class="scrollwrap">'
        f'<div class="chips" role="group" aria-label="Quick filters">{"".join(quick)}<span class="chip-spacer" aria-hidden="true"></span></div>'
        '<span class="scrollfade" aria-hidden="true"></span>'
        '</div>'
    )

    # sort chips: visible on mobile (never a hidden dropdown), wraps onto 1-2 rows
    sort_row = (
        f'<div class="sortrow"><div class="sortchips" role="group" aria-label="{esc(t["sort_label"])}">'
        f'<button type="button" class="sortchip" data-sort="deadline" aria-pressed="false">{esc(t["sort_deadline"])}</button>'
        f'<button type="button" class="sortchip" data-sort="new" aria-pressed="false">{esc(t["sort_new"])}</button>'
        f'<button type="button" class="sortchip" data-sort="discount" aria-pressed="false">{esc(t["sort_discount"])}</button>'
        '</div></div>'
    )

    cards_html = "".join(deal_card(it, lang, t, i, is_flight, str(it["id"]) in top3_ids) for i, it in enumerate(items))

    # 3 compressed core view tabs: Best / Regions / Categories
    viewtabs = (
        f'<section class="viewtabs" aria-label="{esc(t["tab_best"])} / {esc(t["tab_region"])} / {esc(t["tab_cat"])}">'
        '<div class="tabbar" role="tablist" aria-label="View">'
        f'<button type="button" class="tab" role="tab" id="tab-best" aria-selected="true" aria-controls="panel-best" data-tab="best">{esc(t["tab_best"])}</button>'
        f'<button type="button" class="tab" role="tab" id="tab-region" aria-selected="false" aria-controls="panel-region" data-tab="region" tabindex="-1">{esc(t["tab_region"])}</button>'
        f'<button type="button" class="tab" role="tab" id="tab-cat" aria-selected="false" aria-controls="panel-cat" data-tab="cat" tabindex="-1">{esc(t["tab_cat"])}</button>'
        '</div>'
        '<div class="tabpanel" id="panel-best" role="tabpanel" aria-labelledby="tab-best">'
        f'<p class="hint">{esc(t["sec_best_note"])}</p>{best_html}</div>'
        '<div class="tabpanel is-hidden" id="panel-region" role="tabpanel" aria-labelledby="tab-region" hidden>'
        f'<p class="hint">{esc(t["sec_region_note"])}</p>{region_chips}</div>'
        '<div class="tabpanel is-hidden" id="panel-cat" role="tabpanel" aria-labelledby="tab-cat" hidden>'
        f'<p class="hint">{esc(t["sec_cat_note"])}</p>{cat_chips}</div>'
        '</section>'
    )

    flight_banner = f'<p class="disc">{esc(t["flight_disclaimer"])}</p>' if is_flight else ""
    pins_html = pins_section(lang) if group == "home" else ""

    # JSON-LD
    graph = [
        {
            "@type": "WebPage",
            "name": title_page,
            "description": t["sub"][group],
            "url": canonical,
            "inLanguage": t["html_lang"],
            "dateModified": UPDATED,
            "isPartOf": {"@type": "WebSite", "name": t["site"], "url": f"{BASE_URL}/"},
        },
        {
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in t["faq"]
            ],
        },
    ]
    jsonld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    page = f"""<!DOCTYPE html>
<html lang="{esc(t["html_lang"])}" data-count-pre="{esc(t["count_pre"])}" data-count-post="{esc(t["count_post"])}" data-copied="{esc(t["copied"])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{GSC_VERIFICATION}
{NAVER_VERIFICATION}
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
{chr(10).join(alt_links)}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(t["site"])}">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:locale" content="{esc(t["og_locale"])}">
<meta name="twitter:card" content="summary">
<meta name="theme-color" content="#FAF8F4">
<script type="application/ld+json">{jsonld}</script>
<style>{CSS}</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-inner">
    <a class="mark" href="{esc(rel_href(path, HOME[lang]))}">{esc(t["site"])}</a>
    <div class="langwrap">
      <nav class="langs" aria-label="Language">{''.join(lang_links)}</nav>
      <span class="langfade" aria-hidden="true"></span>
    </div>
  </div>
</header>
<div class="wrap">
  <div class="scrollwrap">
    <nav class="mainnav" aria-label="Menu">{''.join(nav_links)}<span class="chip-spacer" aria-hidden="true"></span></nav>
    <span class="scrollfade" aria-hidden="true"></span>
  </div>

  <section class="hero">
    <p class="kicker">{esc(t["updated"])} {UPDATED}</p>
    <h1>{esc(title_page)}</h1>
    <p class="tagline">{esc(t["sub"][group])}</p>
    {flight_banner}
    <p class="disc">{esc(t["disclosure"])}</p>
  </section>

  {pins_html}

  {viewtabs}

  <section class="controls" aria-label="Search and filters">
    <label class="search">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="M20 20l-3.5-3.5"></path></svg>
      <input id="q" type="search" inputmode="search" autocomplete="off" placeholder="{esc(t["search_ph"])}" aria-label="{esc(t["search_ph"])}">
    </label>
    {brand_row}
    {quick_row}
    {sort_row}
    <p class="meta" id="count">{esc(t["count_pre"])}{len(items)}{esc(t["count_post"])}</p>
  </section>
  <p class="best-caption">{esc(t["best_caption"])}</p>

  <main class="grid" id="cards">
{cards_html}
  </main>
  <p class="empty is-hidden" id="empty">{esc(t["empty"])}</p>

  <p class="footnote">{esc(t["footer_note"])}</p>
  <p class="disclosure">{esc(t["disclosure"])}</p>
</div>
<div class="toast" id="toast">
  <span class="toast-msg" id="toast-msg" role="status" aria-live="polite"></span>
  <button type="button" class="toast-close" id="toast-close" aria-label="{esc(t["close"])}">✕</button>
</div>
<script>{JS}</script>
</body>
</html>
"""
    return path, page


def sitemap_xml():
    rows = []
    for group, mapping in PAGES.items():
        for lang, path in mapping.items():
            loc = url_abs(path) if path else f"{BASE_URL}/"
            alts = []
            for l2, p2 in mapping.items():
                alts.append(f'    <xhtml:link rel="alternate" hreflang="{L[l2]["hreflang"]}" href="{esc(url_abs(p2))}"/>')
            alts.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{esc(url_abs(mapping["ko"]))}"/>')
            rows.append(f'  <url>\n    <loc>{esc(loc)}</loc>\n    <lastmod>{UPDATED}</lastmod>\n' + "\n".join(alts) + "\n  </url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(rows) + "\n</urlset>\n")


def page_404():
    t = L["ko"]
    links = "".join(f'<a class="langcard" href="{"/" + HOME[l] if HOME[l] else "/"}">{esc(L[l]["native"])}</a>' for l in LOCALE_ORDER)
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>404 | {esc(t["site"])}</title>
<meta name="robots" content="noindex">
<style>{CSS}</style>
</head>
<body>
<div class="wrap" style="max-width:640px">
  <header class="head"><div class="head-top"><a class="mark" href="/">{esc(t["site"])}</a></div></header>
  <section class="hero">
    <p class="kicker">404</p>
    <h1>페이지를 찾을 수 없어요</h1>
    <p class="tagline">Page not found. 아래 언어로 이동해 주세요.</p>
  </section>
  <div class="panel"><div class="langgrid">{links}</div></div>
</div>
</body>
</html>
"""


HEADERS = """/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src 'self' data:; base-uri 'self'; form-action 'none'; frame-ancestors 'none'

/assets/*
  Cache-Control: public, max-age=86400
"""


# 금지어는 공개 저장소 파일에 평문으로 남지 않도록 16진수로 보관한다.
_HEX = ['ec9b90ec98a4ec9584ec8b9cec8aa4', 'eab980ebafb8ed989c', '23eb82b4eb8f88eb82b4ec82b0', '616c65727428', '636f6e6669726d28', '70726f6d707428', '666574636828']
FORBIDDEN_LITERALS = [bytes.fromhex(h).decode("utf-8") for h in _HEX]
RE_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
RE_PHONE = re.compile(r"(?:\+?82[\s\-]?|0)10[\s\-]?\d{3,4}[\s\-]?\d{4}")
RE_13 = re.compile(r"\d{13,}")


def scan_outputs(paths):
    problems = []
    for p in paths:
        if not p.exists() or p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".ico"):
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        for lit in FORBIDDEN_LITERALS:
            if lit in text:
                problems.append(f"{p.relative_to(ROOT)}: forbidden literal {lit!r}")
        for m in RE_EMAIL.finditer(text):
            problems.append(f"{p.relative_to(ROOT)}: email-like {m.group(0)!r}")
        for m in RE_PHONE.finditer(text):
            problems.append(f"{p.relative_to(ROOT)}: phone-like {m.group(0)!r}")
        for m in RE_13.finditer(text):
            problems.append(f"{p.relative_to(ROOT)}: 13+ digits {m.group(0)!r}")
    return problems


def main():
    raw, deals, flights = load_data()
    written = []

    for group in PAGES:
        for lang in PAGES[group]:
            path, page = build_page(group, lang, deals, flights)
            out = ROOT / path / "index.html" if path else ROOT / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page, encoding="utf-8")
            written.append(out)

    out404 = ROOT / "404.html"
    out404.write_text(page_404(), encoding="utf-8")
    written.append(out404)

    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8"
    )
    (ROOT / "sitemap.xml").write_text(sitemap_xml(), encoding="utf-8")
    (ROOT / "_headers").write_text(HEADERS, encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")

    scan_targets = written + [ROOT / "sitemap.xml", ROOT / "robots.txt", ROOT / "_headers", DATA_PATH]
    problems = scan_outputs(scan_targets)
    if problems:
        print("SAFETY SCAN FAILED:")
        for pr in problems:
            print(" -", pr)
        sys.exit(1)

    # summary
    print(f"BASE_URL = {BASE_URL}")
    print(f"updated  = {UPDATED}")
    print(f"html pages written: {len(written)}")
    for group, mapping in PAGES.items():
        counts = []
        for lang, path in mapping.items():
            n = len(items_for(group, lang, deals, flights))
            counts.append(f"{lang}:{n}")
        print(f"  {group:8s} pages={len(mapping):2d}  items  " + " ".join(counts))
    print("safety scan: 0 findings")
    print("files:", ", ".join(str(p.relative_to(ROOT)) for p in written[:4]), "...")


if __name__ == "__main__":
    main()
