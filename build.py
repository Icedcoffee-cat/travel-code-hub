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

# ─────────────────────────────────────────────────────────────
# 배포 주소 (Cloudflare Pages 도메인을 바꾸면 이 한 줄만 수정)
BASE_URL = "https://travel-code-hub.pages.dev"
# ─────────────────────────────────────────────────────────────

# Google Search Console 소유권 확인 태그 (HTML 태그 방식)
GSC_VERIFICATION = '<meta name="google-site-verification" content="C6HcuB38795-fy4LFLiHCwSodiB9dHZJFsgSxZ6HBmQ" />'
NAVER_VERIFICATION = '<meta name="naver-site-verification" content="997ca0a24d06fa1803117f531a2ddafd60631dbb" />'

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "deals.json"
UPDATED = "2026-12-25"
NEW_WINDOW = ("2026-12-24", "2026-12-25")  # 이 날짜들에 확인된 항목 = NEW
URGENT_DAYS = 7
DEALS_UPDATED = "2026-12-26"
DEALS_PATH = "deals/"
DEALS_DATA = ROOT / "data" / "deals-1226.json"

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
        "brand_label": {"klook": "클룩", "trip": "트립닷컴", "nolmate": "NOL mate", "3hours": "세시간전"},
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
             "클룩·트립닷컴·NOL mate·세시간전 공식 페이지에서 직접 확인한 내용만 정리하고, 각 카드에 확인 날짜를 적어 두었습니다. 가격과 재고는 결제 시점에 달라질 수 있습니다."],
            ["다른 언어 페이지의 코드를 한국 계정에서 쓸 수 있나요?",
             "아니요. 한국어 페이지의 코드는 한국어 사이트·원화 결제 기준으로 확인한 것이고, 다른 언어 페이지에는 해당 언어권 페이지에서 확인한 링크형 딜만 넣었습니다. 계정과 지역에 따라 적용 여부가 다르니 결제창에서 확인하세요."],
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
            ["Can I use the coupon codes from the Korean page?",
             "No. Coupon codes on the Korean page were verified on the Korean site with KRW payment. This English page lists link-based deals verified on English pages only. Check eligibility at checkout."],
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
            ["韓國頁面的優惠代碼可以在這裡用嗎？",
             "不行。韓國頁面的代碼是在韓國站以韓元結帳確認的；本頁只收錄在繁體中文頁面確認的連結型優惠。請在結帳頁確認是否符合資格。"],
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
            ["韓国ページのクーポンコードは日本から使えますか？",
             "いいえ。韓国ページのコードは韓国語サイト・ウォン決済で確認したものです。日本語ページには日本語ページで確認したリンク型のセールのみ掲載しています。決済画面で適用条件をご確認ください。"],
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
            ["ใช้โค้ดจากหน้าเกาหลีได้ไหม?",
             "ไม่ได้ โค้ดในหน้าเกาหลีตรวจสอบบนเว็บภาษาเกาหลีและชำระเป็นวอน หน้านี้รวบรวมเฉพาะดีลแบบลิงก์ที่ตรวจสอบในหน้าภาษาไทย โปรดเช็กเงื่อนไขที่หน้าชำระเงิน"],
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
            ["Posso usar os códigos da página coreana?",
             "Não. Os códigos da página em coreano foram verificados no site coreano com pagamento em won. Esta página em português lista apenas ofertas por link verificadas em páginas em português/inglês. Confira a elegibilidade no checkout."],
            ["Onde estão as ofertas de passagens?",
             "No menu 'Passagens' — tarifas mais baixas e promoções da Trip.com."],
        ],
    },
}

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
        f'<a class="go" href="{esc(item["url"])}" target="_blank" rel="noopener sponsored">{esc(t["go"])}</a>'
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
    if group == "home" and lang == "ko":
        nav_links.append(f'<a href="{esc(rel_href(path, DEALS_PATH))}">🔥 핫딜 모음</a>')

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
    extra_css = HOME_CTA_CSS if (group == "home" and lang == "ko") else ""
    deals_cta = ""
    if group == "home" and lang == "ko":
        deals_cta = (
            f'<p class="hero-cta"><a href="{esc(rel_href(path, DEALS_PATH))}">'
            '🔥 오늘의 핫딜 모음 — 카톡 선물 추천 · 뷰티 최저가 · 공식 특가 · 여행 특가</a></p>'
        )
    hero_banners = "\n    ".join([x for x in (flight_banner, deals_cta) if x])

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
<style>{CSS}{extra_css}</style>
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
    {hero_banners}
    <p class="disc">{esc(t["disclosure"])}</p>
  </section>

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
    rows.append(f'  <url>\n    <loc>{esc(url_abs(DEALS_PATH))}</loc>\n    <lastmod>{DEALS_UPDATED}</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.9</priority>\n  </url>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(rows) + "\n</urlset>\n")


# ─────────────────────────────────────────────────────────────
# /deals/ — 오늘의 핫딜 · 할인 모음 (2026-12-26)
#   데이터: data/deals-1226.json (카톡 큐레이터 9 + 뷰티 30 + 공식 45 + 여행 65)
# ─────────────────────────────────────────────────────────────
DEAL_CAT_LABEL = {
    "cafe": "카페·빵", "food": "버거·치킨·외식", "pay": "네페·결제·통신사",
    "life": "배달·편의점·기타", "hot": "카톡선물·네이버딜", "beauty": "뷰티·스킨케어",
}
DEAL_PLAT_LABEL = {"kakao": "카톡선물", "naver": "네이버딜", "connect": "쇼핑커넥트"}
TRAVEL_CAT_LABEL = {"tour": "투어", "ticket": "입장권·패스", "stay": "교통·숙소", "shopping": "쇼핑", "esim": "eSIM"}

HOME_CTA_CSS = (
    "\n.hero-cta{margin:4px 0 0}"
    "\n.hero-cta a{display:inline-flex;align-items:center;gap:6px;max-width:100%;min-height:44px;padding:6px 16px;border-radius:14px;background:var(--badge-bg);color:var(--badge-txt);font-size:14px;font-weight:800;line-height:1.45;text-decoration:none}"
    "\n.hero-cta a:active{background:#3A3A36}"
)

DEALS_CSS = """
/* ---- /deals/ hub ---- */
.sec-head h2 .sec-count{font-size:12.5px;font-weight:700;color:var(--muted);letter-spacing:0}
.disc-kakao{border-color:#EBD29A;background:#FFF6DC;color:#5A4000}
.disc-naver{border-color:#BFE3CF;background:#F0FAF4;color:#145C3A}
.disc-travel{margin:0}
.deal-sec{margin-top:20px;display:grid;gap:12px;min-width:0;scroll-margin-top:76px}
.sec-head{display:grid;gap:5px;padding:14px 16px;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);box-shadow:var(--shadow);min-width:0}
.sec-head h2{margin:0;font-size:clamp(19px,2.7vw,23px);line-height:1.32;font-weight:800;letter-spacing:-.02em;display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px}
.sec-sub{margin:0;font-size:13px;line-height:1.55;color:var(--muted)}
.card-kakao{border-color:#EBD9B2;background:linear-gradient(180deg,#FFFDF6 0%,var(--surface) 46%)}
.khead{display:flex;align-items:center;gap:12px;min-width:0}
.thumb{flex:0 0 auto;display:block;width:88px;height:88px;border-radius:14px;overflow:hidden;background:var(--subtle);border:1px solid var(--border)}
.thumb img{display:block;width:100%;height:100%;object-fit:cover}
.khead-t{display:grid;gap:4px;min-width:0}
.cond{margin:0;font-size:12.5px;line-height:1.6;color:var(--muted);padding:8px 10px;border-radius:10px;background:var(--soft);border:1px solid var(--border)}
.cond b{font-weight:800;color:var(--text)}
.deals-foot{margin-top:28px;display:grid;gap:10px}
.deals-foot h2{margin:0;font-size:13px;letter-spacing:.06em;color:var(--muted);font-weight:700;text-transform:uppercase}
@media (max-width:420px){.thumb{width:72px;height:72px}}
"""

DEALS_JS = r"""
(function(){
  var secs = Array.prototype.slice.call(document.querySelectorAll(".deal-sec"));
  var btns = Array.prototype.slice.call(document.querySelectorAll("[data-sec-btn]"));
  var countEl = document.getElementById("dcount");
  var total = 0;
  secs.forEach(function(s){ total += s.querySelectorAll(".card").length; });

  function apply(sec){
    var cards = 0;
    secs.forEach(function(s){
      var on = (sec === "all") || (s.getAttribute("data-sec") === sec);
      s.classList.toggle("is-hidden", !on);
      if (on) cards += s.querySelectorAll(".card").length;
    });
    btns.forEach(function(b){
      b.setAttribute("aria-pressed", b.getAttribute("data-sec-btn") === sec ? "true" : "false");
    });
    if (countEl) countEl.textContent = (sec === "all" ? "전체 " : "") + cards + "건 표시";
  }
  btns.forEach(function(b){
    b.addEventListener("click", function(){ apply(b.getAttribute("data-sec-btn")); });
  });

  function syncFades(){
    document.querySelectorAll(".langwrap").forEach(function(w){
      var sc = w.querySelector(".langs");
      if (!sc) return;
      var overflow = sc.scrollWidth > sc.clientWidth + 2;
      var atEnd = sc.scrollLeft + sc.clientWidth >= sc.scrollWidth - 2;
      w.classList.toggle("has-overflow", overflow);
      w.classList.toggle("at-end", atEnd);
    });
    document.querySelectorAll(".scrollwrap").forEach(function(w){
      var sc = w.querySelector(".chips") || w.querySelector(".mainnav");
      if (!sc) return;
      var overflow = sc.scrollWidth > sc.clientWidth + 2;
      var atEnd = sc.scrollLeft + sc.clientWidth >= sc.scrollWidth - 2;
      w.classList.toggle("has-overflow", overflow);
      w.classList.toggle("at-end", atEnd);
    });
  }
  document.querySelectorAll(".langs, .chips, .mainnav").forEach(function(sc){
    sc.addEventListener("scroll", syncFades);
  });
  if (typeof window !== "undefined" && typeof window.addEventListener === "function") {
    window.addEventListener("resize", syncFades);
    window.addEventListener("load", syncFades);
  }
  syncFades();
  apply("all");
})();
"""


def _days_left_to(deadline, base):
    if not deadline:
        return None
    try:
        from datetime import date
        y, m, d = [int(x) for x in str(deadline).split("-")]
        by, bm, bd = [int(x) for x in str(base).split("-")]
        return (date(y, m, d) - date(by, bm, bd)).days
    except Exception:
        return None


def _diff_badge(deadline, base):
    n = _days_left_to(deadline, base) if deadline else None
    if deadline and n is not None:
        if n < 0:
            return "종료", "off"
        if n == 0:
            return "오늘 마감", "urgent"
        return f"D-{n}", ("urgent" if n <= 1 else "off")
    return None, None


def curator_card(c, thumb_rel):
    code = c["code"]
    img = (
        f'<span class="thumb"><img src="{esc(thumb_rel)}" alt="{esc(c["title"])} 상품 이미지" '
        'width="88" height="88" loading="lazy" onerror="this.onerror=null;this.style.display=\'none\'"></span>'
    )
    return (
        f'<article class="card card-kakao" id="curator-{esc(code)}" data-sec="curator">'
        '<div class="khead">' + img +
        '<div class="khead-t">'
        '<span class="brand"><i class="dot"></i><span class="brand-t">카카오톡 선물하기 · 선물추천</span></span>'
        f'<div class="price-row"><span class="price">{esc(c["price"])}</span><span class="b disc">선물 추천</span></div>'
        '</div></div>'
        f'<h3>{esc(c["title"])}</h3>'
        f'<p class="note">{esc(c.get("thread", ""))}</p>'
        '<p class="terms"><span class="dl"><i class="dot"></i>기간 표시 없음(상시)</span>'
        '<span>가격은 2026-12-26 선물하기 상품 페이지 기준</span></p>'
        '<div class="foot">'
        '<span class="verified">확인 2026-12-26 02:03 KST · 카카오톡 선물하기</span>'
        f'<a class="go" href="{esc(c["url"])}" target="_blank" rel="sponsored noopener noreferrer">선물하기 보러 가기</a>'
        '</div></article>'
    )


def beauty_card(b):
    disc = (b.get("disc") or "").strip()
    disc_html = f'<span class="b disc">{esc(disc)}</span>' if disc else ""
    return (
        f'<article class="card" id="b-{esc(b["id"])}" data-sec="beauty">'
        '<div class="card-top">'
        f'<span class="brand"><i class="dot"></i><span class="brand-t">{esc(b.get("brand", ""))} · 뷰티 최저가</span></span>'
        '<span class="badges"><span class="b off">쇼핑커넥트</span></span>'
        '</div>'
        f'<h3>{esc(b.get("title", ""))}</h3>'
        f'<div class="price-row"><span class="price">{esc(b.get("price", ""))}</span>{disc_html}</div>'
        f'<p class="note">{esc(b.get("benefit", ""))}</p>'
        f'<p class="cond"><b>조건</b> · {esc(b.get("cond", ""))}</p>'
        f'<p class="terms"><span class="dl"><i class="dot"></i>기간 표시 없음(상시)</span><span>{esc(b.get("note", ""))}</span></p>'
        '<div class="foot">'
        '<span class="verified">출처: 네이버 쇼핑 커넥트 · 2026-12-26 확인</span>'
        f'<a class="go" href="{esc(b["source"])}" target="_blank" rel="sponsored noopener noreferrer">구매하러 가기</a>'
        '</div></article>'
    )


def official_card(o, sec="official"):
    plat = o.get("plat", "") or ""
    cat = DEAL_CAT_LABEL.get(o.get("cat", ""), o.get("cat", ""))
    dlabel, dcls = _diff_badge(o.get("expiry"), DEALS_UPDATED)
    badges = []
    if plat in DEAL_PLAT_LABEL:
        badges.append(f'<span class="b off">{esc(DEAL_PLAT_LABEL[plat])}</span>')
    if dlabel:
        badges.append(f'<span class="b {dcls}">{esc(dlabel)}</span>')
    if o.get("expiry"):
        dl = (f'<span class="dl{" urgent" if dcls == "urgent" else ""}"><i class="dot"></i>'
              f'마감 {esc(short_date(o["expiry"]))}</span>')
    else:
        dl = '<span class="dl"><i class="dot"></i>종료일 미표기(소진 시 종료)</span>'
    return (
        f'<article class="card" id="o-{esc(o["id"])}" data-sec="{sec}">'
        '<div class="card-top">'
        f'<span class="brand"><i class="dot"></i><span class="brand-t">{esc(o.get("brand", ""))} · {esc(cat)}</span></span>'
        f'<span class="badges">{"".join(badges)}</span>'
        '</div>'
        f'<h3>{esc(o.get("title", ""))}</h3>'
        f'<div class="price-row"><span class="price">{esc(o.get("saveText", ""))}</span></div>'
        f'<p class="note">{esc(o.get("benefit", ""))}</p>'
        f'<p class="cond"><b>조건</b> · {esc(o.get("cond", ""))}</p>'
        f'<p class="terms">{dl}{"<span>" + esc(o["thread"]) + "</span>" if o.get("thread") else ""}</p>'
        '<div class="foot">'
        f'<span class="verified">출처: {esc(o.get("sourceName", ""))}</span>'
        f'<a class="go" href="{esc(o["source"])}" target="_blank" rel="noopener noreferrer">할인 바로가기</a>'
        '</div></article>'
    )


def travel_card(x):
    cat = TRAVEL_CAT_LABEL.get(x.get("cat", ""), x.get("cat", ""))
    disc = x.get("discount")
    dlabel, dcls = _diff_badge(x.get("deadline"), DEALS_UPDATED)
    badges = []
    if disc:
        badges.append(f'<span class="b disc">-{int(disc)}%</span>')
    if dlabel:
        badges.append(f'<span class="b {dcls}">{esc(dlabel)}</span>')
    was = f'<span class="was">{esc(x["was"])}</span>' if x.get("was") else ""
    if x.get("deadline"):
        dl = (f'<span class="dl{" urgent" if dcls == "urgent" else ""}"><i class="dot"></i>'
              f'마감 {esc(short_date(x["deadline"]))}</span>')
    else:
        dl = '<span class="dl"><i class="dot"></i>종료일 미표기</span>'
    period = f'<span>{esc(x.get("period", ""))}</span>' if x.get("period") else ""
    return (
        f'<article class="card" id="t-{esc(x["id"])}" data-sec="travel">'
        '<div class="card-top">'
        f'<span class="brand"><i class="dot"></i><span class="brand-t">{esc(x.get("platform", ""))} · {esc(cat)}</span></span>'
        f'<span class="badges">{"".join(badges)}</span>'
        '</div>'
        f'<h3>{esc(x.get("title", ""))}</h3>'
        f'<div class="price-row"><span class="price">{esc(x.get("price", ""))}</span>{was}</div>'
        f'<p class="note">{esc(x.get("note", ""))}</p>'
        f'<p class="terms">{dl}{period}</p>'
        '<div class="foot">'
        f'<span class="verified">확인 {esc(x.get("verified", ""))}</span>'
        f'<a class="go" href="{esc(x["url"])}" target="_blank" rel="sponsored noopener noreferrer">특가 보러 가기</a>'
        '</div></article>'
    )


_BAD_WORDING = [
    ("No Import Charges & FREE Shipping to Hong Kong", "직배송·관세 결제창 확인"),
    ("홍콩 무료 직배송·관세 없음", "직배송·관세 결제창 확인"),
    ("홍콩 직배송·관세 결제창 확인", "직배송·관세 결제창 확인"),
    ("한국 직배송·관세 결제창 확인", "직배송·관세 결제창 확인"),
    ("홍콩 무료배송", "직배송·관세 결제창 확인"),
    ("홍콩 관세 없음", "직배송·관세 결제창 확인"),
    ("한국 직배송", "직배송·관세 결제창 확인"),
]


def clean_deals_wording(text: str) -> str:
    for bad, good in _BAD_WORDING:
        text = text.replace(bad, good)
    return text


def build_deals_page():
    snap = json.loads(DEALS_DATA.read_text(encoding="utf-8"))
    curator = snap["curator"]
    beauty = sorted(snap["beauty"], key=lambda x: (-(x.get("score") or 0), x["id"]))
    official_all = snap["official"]

    def _ord(x):
        return (deadline_sort_key(x.get("expiry")) or 99999999, -(x.get("score") or 0), x["id"])

    groups = {"coffee": [], "cake": [], "movie": [], "brandcard": []}
    for o in official_all:
        g = o.get("group") or o.get("tags") or "brandcard"
        if g not in groups:
            g = "brandcard"
        groups[g].append(o)
    for k in groups:
        groups[k].sort(key=_ord)
    travel = snap["travel"]
    c_kakao = snap["kakao_disclosure"]
    c_naver = snap["naver_disclosure"]
    c_travel = snap["travel_disclosure"]

    path = DEALS_PATH
    canonical = url_abs(path)
    title_page = "오늘의 핫딜 · 할인 모음"
    full_title = f'{title_page} | {L["ko"]["site"]}'
    desc = ("2026-12-26 기준 · 커피 할인 6건, 케이크 할인 7건, 영화표 할인 1건, 브랜드·카드·Npay 31건, "
            "뷰티 최저가 30건, 여행 특가 27건, 선물추천 9건을 공식·제휴 직접 링크로 모았습니다. 중계 사이트 0건.")

    lang_links = []
    for l2 in LOCALE_ORDER:
        lang_links.append(
            f'<a href="{esc(rel_href(path, HOME[l2]))}" hreflang="{L[l2]["hreflang"]}" lang="{L[l2]["html_lang"]}">{esc(L[l2]["native"])}</a>'
        )

    nav_links = []
    for g2 in ("home", "klook", "trip", "nolmate", "3hours", "flights"):
        nav_links.append(
            f'<a href="{esc(rel_href(path, PAGES[g2]["ko"]))}">{esc(L["ko"]["nav"][g2])}</a>'
        )
    nav_links.append('<a href="./" aria-current="page">🔥 핫딜 모음</a>')

    thumb_dir = posixpath.relpath("assets/deals", "deals")
    coffee_cards = "".join(official_card(o, "coffee") for o in groups["coffee"])
    cake_cards = "".join(official_card(o, "cake") for o in groups["cake"])
    movie_cards = "".join(official_card(o, "movie") for o in groups["movie"])
    official_cards = "".join(official_card(o, "official") for o in groups["brandcard"])
    beauty_cards = "".join(beauty_card(b) for b in beauty)
    travel_cards = "".join(travel_card(x) for x in travel)
    kakao_cards = "".join(curator_card(c, f'{thumb_dir}/{c["img_file"]}') for c in curator)

    n_coffee, n_cake, n_movie = len(groups["coffee"]), len(groups["cake"]), len(groups["movie"])
    n_official, n_beauty, n_travel, n_curator = len(groups["brandcard"]), len(beauty), len(travel), len(curator)
    total = n_coffee + n_cake + n_movie + n_official + n_beauty + n_travel + n_curator

    CHIPS = [
        ("all", "전체"),
        ("coffee", f"커피 할인 ({n_coffee})"),
        ("cake", f"케이크 할인 ({n_cake})"),
        ("movie", f"영화표 할인 ({n_movie})"),
        ("official", f"브랜드·카드·Npay ({n_official})"),
        ("beauty", f"뷰티 최저가 ({n_beauty})"),
        ("travel", f"여행 특가 ({n_travel})"),
        ("curator", f"선물추천 ({n_curator})"),
    ]
    chip_btns = []
    for sec, label in CHIPS:
        pressed = "true" if sec == "all" else "false"
        chip_btns.append(
            f'<button type="button" class="chip" data-sec-btn="{sec}" aria-pressed="{pressed}">{esc(label)}</button>'
        )
    chips = (
        '<div class="scrollwrap"><div class="chips" role="group" aria-label="섹션 필터">'
        + "".join(chip_btns) +
        '<span class="chip-spacer" aria-hidden="true"></span></div><span class="scrollfade" aria-hidden="true"></span></div>'
    )

    foot_langs = []
    for l2 in LOCALE_ORDER:
        label = {"ko": "한국어 홈", "en": "English home", "zh": "繁體中文 首頁", "ja": "日本語 ホーム",
                 "th": "หน้าแรกภาษาไทย", "pt": "Início em português"}[l2]
        foot_langs.append(
            f'<a class="langcard" href="{esc(rel_href(path, HOME[l2]))}" hreflang="{L[l2]["hreflang"]}">{esc(label)}<span>{esc(L[l2]["short"])}</span></a>'
        )

    graph = [
        {
            "@type": "WebPage",
            "name": title_page,
            "description": desc,
            "url": canonical,
            "inLanguage": "ko",
            "dateModified": DEALS_UPDATED,
            "isPartOf": {"@type": "WebSite", "name": L["ko"]["site"], "url": f"{BASE_URL}/"},
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": L["ko"]["site"], "item": f"{BASE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": title_page, "item": canonical},
            ],
        },
    ]
    jsonld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False,
                        separators=(",", ":")).replace("</", "<\\/")

    page = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{GSC_VERIFICATION}
{NAVER_VERIFICATION}
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(L["ko"]["site"])}">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary">
<meta name="theme-color" content="#FAF8F4">
<script type="application/ld+json">{jsonld}</script>
<style>{CSS}{DEALS_CSS}</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-inner">
    <a class="mark" href="{esc(rel_href(path, HOME["ko"]))}">{esc(L["ko"]["site"])}</a>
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
    <p class="kicker">2026-12-26 기준 · 공식 직접 링크 &amp; 추천 상품 · 중계 사이트 0건</p>
    <h1>오늘의 핫딜 · 할인 모음</h1>
    <p class="tagline">커피·케이크·영화표 할인, 브랜드·카드·Npay 공식 특가, 뷰티 최저가, 여행 특가, 카카오톡 선물하기 추천까지 한곳에 모았습니다. 버튼은 모두 공식·제휴 직접 링크이며, 마감 임박·유명 브랜드·저렴한 순으로 먼저 보여드립니다.</p>
  </section>

  <section class="controls" aria-label="Section filters">
    {chips}
    <p class="meta" id="dcount">전체 {total}건 표시</p>
  </section>

  <section class="deal-sec" id="sec-coffee" data-sec="coffee">
    <div class="sec-head">
      <h2>☕ 커피 할인 <span class="sec-count">{n_coffee}건</span></h2>
      <p class="sec-sub">메가MGC커피 요기요·하나페이 할인, 아이스 아메리카노·딸기라떼·컵어묵탕·금액권까지 커피·카페 할인만 모았습니다.</p>
    </div>
    <div class="grid">
{coffee_cards}
    </div>
  </section>

  <section class="deal-sec" id="sec-cake" data-sec="cake">
    <div class="sec-head">
      <h2>🍰 케이크 할인 <span class="sec-count">{n_cake}건</span></h2>
      <p class="sec-sub">네이버페이 연말 케이크, 배스킨라빈스·뚜레쥬르·투썸플레이스 케이크와 아이스크림 할인입니다.</p>
    </div>
    <div class="grid">
{cake_cards}
    </div>
  </section>

  <section class="deal-sec" id="sec-movie" data-sec="movie">
    <div class="sec-head">
      <h2>🎬 영화표 할인 <span class="sec-count">{n_movie}건</span></h2>
      <p class="sec-sub">영화 관람권 할인입니다. 현재 확인된 공식 딜만 넣었습니다.</p>
    </div>
    <div class="grid">
{movie_cards}
    </div>
  </section>

  <section class="deal-sec" id="sec-official" data-sec="official">
    <div class="sec-head">
      <h2>🔥 브랜드·카드·Npay · 멤버십 특가 <span class="sec-count">{n_official}건</span></h2>
      <p class="sec-sub">버거킹·롯데리아·KFC·교촌·맘스터치, SKT/KT/LG U+, KB·하나카드, 신라·신세계 면세점, 이마트·트레이더스, 올리브영, 롯데마트, 파리바게뜨·뚜레쥬르 등 공식 페이지 직접 링크만 모았습니다. 중계·기사 링크 0건.</p>
    </div>
    <div class="grid">
{official_cards}
    </div>
  </section>

  <section class="deal-sec" id="sec-beauty" data-sec="beauty">
    <div class="sec-head">
      <h2>💄 뷰티 최저가 <span class="sec-count">네이버 쇼핑 커넥트 {n_beauty}건</span></h2>
      <p class="sec-sub">네이버 쇼핑 커넥트 제휴 링크로 연결되는 뷰티·스킨케어 최저가 상품입니다. 옵션·쿠폰에 따라 가격이 달라질 수 있습니다.</p>
    </div>
    <p class="disc disc-naver">{esc(c_naver)}</p>
    <div class="grid">
{beauty_cards}
    </div>
  </section>

  <section class="deal-sec" id="sec-travel" data-sec="travel">
    <div class="sec-head">
      <h2>✈️ 여행 특가 이벤트 모음 <span class="sec-count">{n_travel}건</span></h2>
      <p class="sec-sub">클룩 19 · NOL mate 5 · 세시간전 2 · 트립닷컴 1 — 모두 제휴 링크입니다. 아마존 US·아이허브 직구 특가와 미국 브랜드 공식 세일은 '직구 특가 모음' 미니앱에 정리돼 있어요.</p>
    </div>
    <p class="disc disc-travel">{esc(c_travel)}</p>
    <div class="grid">
{travel_cards}
    </div>
  </section>

  <section class="deal-sec" id="sec-curator" data-sec="curator">
    <div class="sec-head">
      <h2>🎁 선물추천 <span class="sec-count">{n_curator}건</span></h2>
      <p class="sec-sub">카카오톡 선물하기 추천 상품입니다. 가격은 2026-12-26 선물하기 상품 페이지 기준입니다.</p>
    </div>
    <p class="disc disc-kakao">{esc(c_kakao)}</p>
    <div class="grid">
{kakao_cards}
    </div>
  </section>

  <section class="deals-foot" aria-label="여행 코드 허브 언어별 홈">
    <h2>여행 코드 허브 언어별 홈</h2>
    <div class="langgrid">{''.join(foot_langs)}</div>
  </section>

  <p class="footnote">기준 2026-12-26 · 할인은 조기 종료되거나 수량이 소진될 수 있으니 결제 전에 공식 앱·공식 페이지에서 조건을 한 번 더 확인하세요. 뷰티 최저가는 네이버 쇼핑 커넥트 제휴 링크, 여행 특가는 제휴 링크, 선물추천은 선물하기 큐레이터 링크가 포함되어 있습니다.</p>
  <p class="disclosure">{esc(c_kakao)} {esc(c_naver)} {esc(c_travel)}</p>
</div>
<script>{DEALS_JS}</script>
</body>
</html>
"""
    return path, clean_deals_wording(page)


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
RE_URL_ATTR = re.compile(r'(?:href|src)="[^"]*"')


def scan_outputs(paths):
    problems = []
    for p in paths:
        if not p.exists() or p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".ico"):
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        for lit in FORBIDDEN_LITERALS:
            if lit in text:
                problems.append(f"{p.relative_to(ROOT)}: forbidden literal {lit!r}")
        # 아필리에이트 ID(네이버 쇼핑 커넥트 등)는 href 안의 13자리 이상 숫자라서 URL 속성값은 제외하고 본다.
        scan_text = RE_URL_ATTR.sub("", text)
        for m in RE_EMAIL.finditer(scan_text):
            problems.append(f"{p.relative_to(ROOT)}: email-like {m.group(0)!r}")
        for m in RE_PHONE.finditer(scan_text):
            problems.append(f"{p.relative_to(ROOT)}: phone-like {m.group(0)!r}")
        for m in RE_13.finditer(scan_text):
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

    dpath, dpage = build_deals_page()
    dout = ROOT / dpath / "index.html"
    dout.parent.mkdir(parents=True, exist_ok=True)
    dout.write_text(dpage, encoding="utf-8")
    written.append(dout)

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
    print("safety scan: 0 findings" if not problems else "safety scan: FAILED")
    print(f"  deals    page= 1  items  ko:{dpage.count('<article class=\"card')}")
    print("files:", ", ".join(str(p.relative_to(ROOT)) for p in written[:4]), "...")


if __name__ == "__main__":
    main()
