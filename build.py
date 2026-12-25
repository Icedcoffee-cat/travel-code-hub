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

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "deals.json"
UPDATED = "2026-12-25"
NEW_WINDOW = ("2026-12-24", "2026-12-25")  # 이 날짜들에 확인된 항목 = NEW
URGENT_DAYS = 7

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
        "sec_lang": "언어별", "sec_region": "지역별", "sec_best": "베스트별",
        "sec_lang_note": "다른 언어 페이지로 바로 이동", "sec_region_note": "지역을 누르면 아래 목록이 걸러져요",
        "sec_best_note": "할인율 높은 순 TOP 3 — 누르면 해당 카드로 이동",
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
        "sec_lang": "By language", "sec_region": "By region", "sec_best": "Best of",
        "sec_lang_note": "Jump to another language", "sec_region_note": "Tap a region to filter the list below",
        "sec_best_note": "Top 3 by discount — tap to jump to the card",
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
        "sec_lang": "語言別", "sec_region": "地區別", "sec_best": "精選排行",
        "sec_lang_note": "切換其他語言", "sec_region_note": "點選地區即可篩選下方清單",
        "sec_best_note": "折扣最高前 3 名 — 點選即可跳到該卡片",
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
        "sec_lang": "言語別", "sec_region": "地域別", "sec_best": "ベスト別",
        "sec_lang_note": "他の言語ページへ移動", "sec_region_note": "地域をタップすると下の一覧が絞り込まれます",
        "sec_best_note": "割引率トップ3 — タップすると該当カードへ移動",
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
        "sec_lang": "ตามภาษา", "sec_region": "ตามภูมิภาค", "sec_best": "ยอดเยี่ยม",
        "sec_lang_note": "ไปยังภาษาอื่น", "sec_region_note": "แตะภูมิภาคเพื่อกรองรายการด้านล่าง",
        "sec_best_note": "ลดมากสุด 3 อันดับ — แตะเพื่อไปยังการ์ดนั้น",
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
        "sec_lang": "Por idioma", "sec_region": "Por região", "sec_best": "Destaques",
        "sec_lang_note": "Ir para outro idioma", "sec_region_note": "Toque na região para filtrar a lista abaixo",
        "sec_best_note": "Top 3 em desconto — toque para ir ao cartão",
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
  --ivory:#FAF8F4; --paper:#FFFFFF; --ink:#222220; --muted:#6B675F; --faint:#98938A;
  --line:#E6E0D4; --tint:#F2EEE5; --pine:#2E4A3F; --rust:#A6402B;
  --radius:16px; --shadow:0 1px 0 rgba(34,34,32,.04);
}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;padding:0}
html{scroll-behavior:smooth;scroll-padding-top:16px}
body{background:var(--ivory);color:var(--ink);line-height:1.5;word-break:keep-all;overflow-wrap:anywhere;
  font-family:Pretendard,"Noto Sans KR","Noto Sans TC","Noto Sans JP","Noto Sans Thai",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
  font-variant-numeric:tabular-nums;-webkit-text-size-adjust:100%}
html[lang="th"] body{word-break:normal}
html[lang="en"] body,html[lang="pt"] body{word-break:normal}
a{color:inherit}
.wrap{max-width:1080px;margin:0 auto;padding:14px 16px 56px}
.head{display:grid;gap:10px;padding:4px 0 2px}
.head-top{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 14px;min-width:0}
.mark{font-weight:800;font-size:18px;letter-spacing:-.02em;text-decoration:none;white-space:nowrap}
.langs{display:flex;flex-wrap:wrap;gap:6px}
.langs a{display:inline-flex;align-items:center;min-height:32px;padding:0 10px;border:1px solid var(--line);border-radius:999px;
  background:var(--paper);color:var(--muted);font-size:12.5px;font-weight:600;text-decoration:none;white-space:nowrap}
.langs a[aria-current="true"]{background:var(--ink);border-color:var(--ink);color:var(--ivory)}
.mainnav{display:flex;gap:6px;overflow-x:auto;padding-bottom:2px;scrollbar-width:none;-webkit-overflow-scrolling:touch;min-width:0}
.mainnav::-webkit-scrollbar{display:none}
.mainnav a{flex:0 0 auto;display:inline-flex;align-items:center;min-height:38px;padding:0 14px;border-radius:999px;background:var(--paper);
  border:1px solid var(--line);color:var(--muted);font-size:13.5px;font-weight:700;text-decoration:none;white-space:nowrap}
.mainnav a[aria-current="page"]{background:var(--ink);border-color:var(--ink);color:var(--ivory)}
.hero{padding:18px 2px 6px;display:grid;gap:6px}
.kicker{margin:0;font-size:12.5px;letter-spacing:.04em;color:var(--muted);text-transform:uppercase}
h1{margin:0;font-size:clamp(24px,5.4vw,34px);line-height:1.2;letter-spacing:-.03em;font-weight:800;text-wrap:balance}
.tagline{margin:0;color:var(--muted);font-size:14.5px;max-width:62ch}
.disc{margin:10px 0 0;padding:10px 12px;border:1px solid var(--line);border-radius:12px;background:var(--tint);color:var(--muted);font-size:12.5px;line-height:1.55}
.panel{margin-top:18px;background:var(--paper);border:1px solid var(--line);border-radius:var(--radius);padding:14px;display:grid;gap:10px;min-width:0}
.panel h2{margin:0;font-size:13px;letter-spacing:.08em;color:var(--muted);font-weight:700;text-transform:uppercase}
.panel .hint{margin:0;font-size:12px;color:var(--faint)}
.trio{display:grid;gap:12px;margin-top:18px}
@media (min-width:820px){.trio{grid-template-columns:repeat(3,minmax(0,1fr))}}
.trio .panel{margin-top:0}
.langgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
@media (min-width:560px){.langgrid{grid-template-columns:repeat(3,minmax(0,1fr))}}
.langcard{display:flex;align-items:center;justify-content:space-between;gap:6px;min-height:44px;padding:0 12px;border-radius:12px;background:var(--ivory);
  border:1px solid var(--line);text-decoration:none;font-size:13px;font-weight:700;min-width:0}
.langcard span{color:var(--muted);font-weight:600;font-size:12px;white-space:nowrap}
.langcard[aria-current="true"]{background:var(--ink);border-color:var(--ink);color:var(--ivory)}
.langcard[aria-current="true"] span{color:#D8D3C7}
.chips{display:flex;gap:8px;overflow-x:auto;padding-bottom:2px;scrollbar-width:none;-webkit-overflow-scrolling:touch;min-width:0}
.chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto;min-height:38px;padding:0 14px;border:1px solid var(--line);border-radius:999px;background:var(--paper);color:var(--muted);
  font:inherit;font-size:13px;font-weight:700;cursor:pointer;white-space:nowrap}
.chip[aria-pressed="true"]{background:var(--ink);border-color:var(--ink);color:var(--ivory)}
.chip.link{text-decoration:none;display:inline-flex;align-items:center;color:var(--pine);border-color:#CFD9D2;background:#F3F7F4}
.bestlist{display:grid;gap:6px;margin:0;padding:0;list-style:none}
.bestlist a{display:flex;align-items:center;gap:10px;min-height:40px;padding:6px 10px;border-radius:10px;background:var(--ivory);border:1px solid var(--line);
  text-decoration:none;font-size:13px;min-width:0}
.bestlist .rank{flex:none;width:22px;height:22px;border-radius:999px;background:var(--ink);color:var(--ivory);font-size:11.5px;font-weight:800;display:inline-flex;align-items:center;justify-content:center}
.bestlist .bt{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bestlist .bd{flex:none;font-weight:800;color:var(--rust);font-size:12.5px}
.controls{margin-top:16px;display:grid;gap:10px;min-width:0}
.search{display:flex;align-items:center;gap:8px;background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:0 12px;min-height:46px;min-width:0}
.search:focus-within{border-color:var(--ink)}
.search svg{flex:none;width:18px;height:18px;color:var(--muted)}
.search input{flex:1;min-width:0;border:0;outline:0;background:transparent;color:var(--ink);font:inherit;font-size:15px;padding:10px 0;appearance:none}
.search input::placeholder{color:var(--faint)}
.search input::-webkit-search-cancel-button{-webkit-appearance:none}
.meta{font-size:13px;color:var(--muted)}
.grid{margin-top:12px;display:grid;grid-template-columns:minmax(0,1fr);gap:12px;min-width:0}
@media (min-width:760px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (min-width:1060px){.grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
.card{background:var(--paper);border:1px solid var(--line);border-radius:var(--radius);padding:16px;display:flex;flex-direction:column;gap:8px;min-width:0;scroll-margin-top:16px}
.card:target{outline:2px solid var(--ink);outline-offset:2px}
.card-top{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px 8px}
.brand{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;font-weight:700;color:var(--muted);min-width:0}
.dot{width:8px;height:8px;border-radius:999px;background:var(--pine);display:inline-block;flex:none}
.badges{display:flex;flex-wrap:wrap;gap:5px}
.b{display:inline-flex;align-items:center;min-height:22px;padding:0 8px;border-radius:999px;font-size:11.5px;font-weight:800;letter-spacing:.02em;white-space:nowrap}
.b.new{background:var(--pine);color:#fff}
.b.urgent{background:var(--rust);color:#fff}
.b.off{background:var(--tint);color:var(--ink);border:1px solid var(--line)}
.card h3{margin:0;font-size:16.5px;line-height:1.35;font-weight:800;letter-spacing:-.01em;text-wrap:balance}
.price-row{display:flex;align-items:baseline;flex-wrap:wrap;gap:6px 8px}
.price{font-size:21px;font-weight:800;letter-spacing:-.01em;line-height:1.2}
.was{font-size:12.5px;color:var(--faint);text-decoration:line-through}
.save{font-size:12.5px;font-weight:800;color:var(--rust)}
.terms{margin:0;display:flex;flex-wrap:wrap;gap:4px 10px;font-size:12.5px;color:var(--muted);line-height:1.5}
.dl{display:inline-flex;align-items:center;gap:5px;font-weight:700;color:var(--ink)}
.dl .dot{background:var(--faint)}
.dl.urgent{color:var(--rust)}
.dl.urgent .dot{background:var(--rust)}
.note{margin:0;font-size:13px;line-height:1.55;color:var(--muted)}
.codebox{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:0;padding:10px 12px;border-radius:12px;background:var(--tint);border:1px dashed #CFC7B5;font-size:12.5px}
.codebox .k{color:var(--muted)}
.codebox b{font-family:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace;font-size:14px;letter-spacing:.03em;overflow-wrap:anywhere}
.copy{margin-left:auto;min-height:34px;padding:0 12px;border:0;border-radius:999px;background:var(--ink);color:var(--ivory);font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;white-space:nowrap}
.codenote{margin:0;font-size:12px;color:var(--muted)}
.foot{margin-top:2px;display:flex;flex-wrap:wrap;align-items:center;gap:8px 10px}
.verified{flex:1 1 100px;font-size:11.5px;color:var(--faint)}
.go{flex:none;min-height:42px;padding:0 16px;display:inline-flex;align-items:center;justify-content:center;border-radius:12px;background:var(--ink);color:var(--ivory);font-size:13.5px;font-weight:800;text-decoration:none;white-space:nowrap}
.empty{padding:36px 12px;text-align:center;color:var(--muted);font-size:14px}
.section-title{margin:28px 4px 0;font-size:13px;letter-spacing:.08em;color:var(--muted);font-weight:700;text-transform:uppercase}
.footnote{margin:22px 2px 0;font-size:12px;line-height:1.6;color:var(--muted)}
.disclosure{margin:14px 0 0;padding:12px 14px;border:1px solid var(--line);border-radius:12px;background:var(--tint);font-size:12px;line-height:1.6;color:var(--muted)}
.toast{position:fixed;left:50%;bottom:22px;transform:translate(-50%,16px);background:var(--ink);color:var(--ivory);padding:10px 16px;border-radius:999px;
  font-size:13.5px;font-weight:700;opacity:0;pointer-events:none;transition:opacity .18s ease,transform .18s ease;z-index:50;max-width:calc(100vw - 32px)}
.toast.show{opacity:1;transform:translate(-50%,0)}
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
  var state = { q: "", region: "all", brand: "all", quick: "", sort: "" };
  var original = cards.map(function(c){ return Number(c.getAttribute("data-idx") || 0); });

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
        var d = Number(b.getAttribute("data-disc") || 0) - Number(a.getAttribute("data-disc") || 0);
        if (d !== 0) return d;
      }
      return Number(a.getAttribute("data-idx") || 0) - Number(b.getAttribute("data-idx") || 0);
    });
    ordered.forEach(function(c){ list.appendChild(c); });
  }

  if (searchEl){
    searchEl.addEventListener("input", function(e){ state.q = e.target.value || ""; apply(); });
  }

  document.addEventListener("click", function(e){
    var qb = e.target.closest ? e.target.closest("[data-quick]") : null;
    if (qb){
      var v = qb.getAttribute("data-quick");
      if (v === "discount"){
        state.sort = state.sort === "discount" ? "" : "discount";
        document.querySelectorAll("[data-quick='discount']").forEach(function(b){ b.setAttribute("aria-pressed", state.sort === "discount" ? "true" : "false"); });
      } else {
        state.quick = state.quick === v ? "" : v;
        document.querySelectorAll("[data-quick]").forEach(function(b){
          if (b.getAttribute("data-quick") !== "discount") b.setAttribute("aria-pressed", state.quick === b.getAttribute("data-quick") ? "true" : "false");
        });
      }
      apply();
      return;
    }
    var bb = e.target.closest ? e.target.closest("[data-brand-btn]") : null;
    if (bb){
      state.brand = bb.getAttribute("data-brand-btn");
      document.querySelectorAll("[data-brand-btn]").forEach(function(b){ b.setAttribute("aria-pressed", state.brand === b.getAttribute("data-brand-btn") ? "true" : "false"); });
      apply();
      return;
    }
    var rb = e.target.closest ? e.target.closest("[data-region-btn]") : null;
    if (rb){
      state.region = rb.getAttribute("data-region-btn");
      document.querySelectorAll("[data-region-btn]").forEach(function(b){ b.setAttribute("aria-pressed", state.region === b.getAttribute("data-region-btn") ? "true" : "false"); });
      apply();
      return;
    }
    var cb = e.target.closest ? e.target.closest(".copy") : null;
    if (cb){
      var code = cb.getAttribute("data-code") || "";
      var done = function(){
        showToast(root.getAttribute("data-copied") || "Copied");
        var old = cb.textContent;
        cb.textContent = root.getAttribute("data-copied") || old;
        setTimeout(function(){ cb.textContent = old; }, 1500);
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

  var toastEl = document.getElementById("toast");
  var toastTimer = null;
  function showToast(msg){
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function(){ toastEl.classList.remove("show"); }, 1800);
  }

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


def deal_card(item, lang, t, idx, is_flight=False):
    r = t["region"].get(item.get("region", "global"), item.get("region", ""))
    brand = t["brand_label"].get(item.get("brand", "trip"), item.get("brand", ""))
    cat = t["cat_label"].get(item.get("cat", ""), item.get("cat", ""))
    badges = []
    if is_new(item):
        badges.append(f'<span class="b new">{esc(t["new_badge"])}</span>')
    if is_urgent(item):
        badges.append(f'<span class="b urgent">{esc(t["urgent_badge"])}</span>')
    if item.get("discount"):
        badges.append(f'<span class="b off">-{int(item["discount"])}%</span>')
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
    save = f'<span class="save">-{int(item["discount"])}%</span>' if item.get("discount") else ""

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
    card = (
        f'<article class="card" id="{esc(item["id"])}" data-idx="{idx}" data-region="{esc(item.get("region","global"))}" '
        f'data-brand="{esc(item.get("brand","trip"))}" data-code="{1 if item.get("code") else 0}" '
        f'data-urgent="{1 if is_urgent(item) else 0}" data-new="{1 if is_new(item) else 0}" '
        f'data-disc="{int(item.get("discount") or 0)}" data-hay="{esc(hay)}">'
        '<div class="card-top">'
        f'<span class="brand"><i class="dot"></i>{esc(brand)} · {esc(cat)}</span>'
        f'<span class="badges">{"".join(badges)}</span>'
        '</div>'
        f'<h3>{esc(item["title"])}</h3>'
        f'<div class="price-row"><span class="price">{esc(item.get("price",""))}</span>{was}{save}</div>'
        f'<p class="terms">{dl_html}{period}</p>'
        f'<p class="note">{esc(item.get("note",""))}</p>'
        f'{codebox}'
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

    # counts per locale (for the "by language" panel)
    def loc_count(l2):
        if is_flight:
            return len([x for x in flights if x["lang"] == l2])
        return len([x for x in deals if x["lang"] == l2])

    lang_cards = []
    for l2 in LOCALE_ORDER:
        cur = ' aria-current="true"' if l2 == lang else ""
        n = loc_count(l2)
        lang_cards.append(
            f'<a class="langcard" href="{esc(rel_href(path, HOME[l2]))}" hreflang="{L[l2]["hreflang"]}"{cur}>'
            f'{esc(L[l2]["native"])}<span>{n}</span></a>'
        )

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
        brand_row = f'<div class="chips" role="group" aria-label="Brand filter">{"".join(bs)}</div>'

    # best: top 3 by discount
    best = sorted([x for x in items if x.get("discount")], key=lambda x: (-int(x["discount"]), x["title"]))[:3]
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

    # quick chips
    quick = [
        f'<button type="button" class="chip" data-quick="urgent" aria-pressed="false">{esc(t["chip_urgent"])}</button>',
        f'<button type="button" class="chip" data-quick="new" aria-pressed="false">{esc(t["chip_new"])}</button>',
        f'<button type="button" class="chip" data-quick="code" aria-pressed="false">{esc(t["chip_code"])}</button>',
        f'<button type="button" class="chip" data-quick="discount" aria-pressed="false">{esc(t["chip_discount"])}</button>',
    ]
    if group != "flights":
        quick.append(f'<a class="chip link" href="{esc(rel_href(path, PAGES["flights"][lang]))}">{esc(t["chip_flights"])}</a>')

    cards_html = "".join(deal_card(it, lang, t, i, is_flight) for i, it in enumerate(items))

    trio = (
        '<section class="trio" aria-label="navigation panels">'
        f'<div class="panel"><h2>{esc(t["sec_lang"])}</h2><p class="hint">{esc(t["sec_lang_note"])}</p><div class="langgrid">{"".join(lang_cards)}</div></div>'
        f'<div class="panel"><h2>{esc(t["sec_region"])}</h2><p class="hint">{esc(t["sec_region_note"])}</p><div class="chips">{"".join(region_btns)}</div></div>'
        f'<div class="panel"><h2>{esc(t["sec_best"])}</h2><p class="hint">{esc(t["sec_best_note"])}</p>{best_html}</div>'
        '</section>'
    )

    flight_banner = f'<p class="disc">{esc(t["flight_disclaimer"])}</p>' if is_flight else ""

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
<div class="wrap">
  <header class="head">
    <div class="head-top">
      <a class="mark" href="{esc(rel_href(path, HOME[lang]))}">{esc(t["site"])}</a>
      <nav class="langs" aria-label="Language">{''.join(lang_links)}</nav>
    </div>
    <nav class="mainnav" aria-label="Menu">{''.join(nav_links)}</nav>
  </header>

  <section class="hero">
    <p class="kicker">{esc(t["updated"])} {UPDATED}</p>
    <h1>{esc(title_page)}</h1>
    <p class="tagline">{esc(t["sub"][group])}</p>
    {flight_banner}
    <p class="disc">{esc(t["disclosure"])}</p>
  </section>

  {trio}

  <section class="controls" aria-label="Search and filters">
    <label class="search">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="M20 20l-3.5-3.5"></path></svg>
      <input id="q" type="search" inputmode="search" autocomplete="off" placeholder="{esc(t["search_ph"])}" aria-label="{esc(t["search_ph"])}">
    </label>
    {brand_row}
    <div class="chips" role="group" aria-label="Quick filters">{''.join(quick)}</div>
    <p class="meta" id="count">{esc(t["count_pre"])}{len(items)}{esc(t["count_post"])}</p>
  </section>

  <main class="grid" id="cards">
{cards_html}
  </main>
  <p class="empty is-hidden" id="empty">{esc(t["empty"])}</p>

  <p class="footnote">{esc(t["footer_note"])}</p>
  <p class="disclosure">{esc(t["disclosure"])}</p>
</div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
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
