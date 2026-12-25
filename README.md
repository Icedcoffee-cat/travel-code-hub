# 🌐 6개국어 여행 코드 허브 (`travel-code-hub`)

여행 전용 할인코드·특가·항공권 최저가를 **6개국어**(한국어 · English · 繁體中文 · 日本語 · ไทย · Português)로 정리한 정적 웹사이트입니다.
빌드 명령 없이 Cloudflare Pages / GitHub Pages에 그대로 올려서 서빙할 수 있습니다.

- 라이브 주소(예정): `https://travel-code-hub.pages.dev`
- 저장소: `https://github.com/Icedcoffee-cat/travel-code-hub` (public)

---

## 1. 페이지 구성 (총 27개 HTML)

| 경로 | 언어 | 브랜드 | 내용 |
| --- | --- | --- | --- |
| `/` · `/klook/` · `/trip/` · `/nolmate/` · `/3hours/` · `/flights/` | 한국어 (ko) | 클룩 · 트립닷컴 · NOL mate · 세시간전 + 항공권 | 4사 전부 |
| `/en/` · `/en/klook/` · `/en/trip/` · `/en/flights/` | English (SEA PH·SG·MY·HK & Global) | Klook · Trip.com | 2사 + 항공권 |
| `/zh/` · `/zh/klook/` · `/zh/trip/` · `/zh/flights/` | 繁體中文 (홍콩·마카오·대만) | Klook · Trip.com | 2사 + 항공권 |
| `/ja/` · `/ja/klook/` · `/ja/trip/` · `/ja/flights/` | 日本語 | Klook · Trip.com | 2사 + 항공권 |
| `/th/` · `/th/klook/` · `/th/trip/` · `/th/flights/` | ภาษาไทย | Klook · Trip.com | 2사 + 항공권 |
| `/pt/` · `/pt/klook/` · `/pt/trip/` · `/pt/flights/` | Português | Klook(영문 페이지 안내) · Trip.com(br) | 2사 + 항공권 |
| `404.html` | 공통 | — | 없는 경로 안내 |

모든 페이지에 들어 있는 것

- `<title>` · `<meta name="description">` · `<link rel="canonical">`
- `<link rel="alternate" hreflang="ko|en|zh-Hant|ja|th|pt|x-default">` (같은 페이지 종류끼리 연결, 한국어 단독 페이지 `nolmate`·`3hours`는 ko + x-default)
- Open Graph · Twitter card · JSON-LD(`WebPage` + `FAQPage`)
- 상단 6개국어 전환 버튼 · 메뉴(전체/브랜드/항공권) · 검색창
- **언어별 · 지역별 · 베스트별** 3패널 · 퀵 필터 칩(**마감임박 · 신규(NEW) · 쿠폰코드 있음 · 할인율순 · 항공권 특가**)
- 쿠폰코드 원클릭 복사 + 토스트(각 언어: `복사됨` / `Copied` / `已複製` / `コピーしました` / `คัดลอกแล้ว` / `Copiado`)
- 매트 아이보리 `#FAF8F4` · 차콜 `#222220` 미니멀 디자인, 모바일 390px 가로 넘침 없음
- 제휴 대가성 문구(상단·하단) + 가격 확인일 표기

기타 파일: `robots.txt`, `sitemap.xml`, `_headers`(Cloudflare Pages 보안 헤더), `.nojekyll`(GitHub Pages), `404.html`

---

## 2. 데이터 원본 (`data/deals.json`)

단일 데이터 소스입니다. 상단의 `updated` 값이 모든 카드에 찍히는 **기준일**입니다.

- `deals` — 한국어 4사(클룩·트립닷컴·NOL mate·세시간전) + 글로벌 5개 언어권의 Klook/Trip.com 특가
- `flights` — 트립닷컴 기준 항공권 최저가·프로모션 (언어별 노선)
- 항목 필드: `id`, `lang`, `brand`(klook|trip|nolmate|3hours), `cat`, `region`, `title`, `price`, `was`, `discount`, `deadline`, `period`, `code`, `code_note`, `note`, `url`, `verified`
- 항공권 항목은 `route` · `period`(확인일·데이터 기준) · `note`(출발/도착 조건)를 함께 적습니다.

### 제휴 파라미터 규칙

| 브랜드 | 규칙 |
| --- | --- |
| 클룩 | `?aid=145590` |
| 트립닷컴 | `?Allianceid=11539907&SID=337265951&trip_sub3=D21686016` |
| NOL mate | `https://nolmate.com/n/...` |
| 세시간전 | `https://3ha.in/r/...` |

### 정직 표기 원칙

- **확인한 것만** 적습니다. 가격·할인·마감은 공식 페이지에서 확인한 값과 확인 시각(`verified`)을 함께 남깁니다.
- 한국어 페이지에서 확인한 쿠폰 코드(`KLKSHDLDEC` 등)는 **한국어 페이지에만** 넣습니다. 글로벌 페이지에는 해당 언어권 공식 페이지에서 확인한 **링크형 딜**만 넣고, 코드가 없으면 코드 없이 표시합니다.
- 항공권은 실시간 변동 상품이라 없는 최저가를 지어내지 않고, **실측 기준일 · 출발/도착 조건 · 결제 시 변동 가능**을 각 언어로 표기합니다.

---

## 3. 빌드

```bash
python3 build.py
```

- `data/deals.json` → 정적 HTML 전체 + `sitemap.xml` · `robots.txt` · `404.html` · `_headers` · `.nojekyll` 재생성
- 빌드 끝에 안전·프라이버시 검사를 자동 실행합니다: 비공개 명칭·이메일·전화번호·13자리 이상 연속 숫자·브라우저 알림/확인/입력 함수 호출·네트워크 fetch 호출 0건. 걸리면 빌드가 실패합니다.

---

## 4. 도메인 바꾸기 (`BASE_URL`)

`build.py` 맨 위 한 줄만 고치고 다시 빌드하면 `canonical` · `hreflang` · `sitemap.xml` · `robots.txt`가 한 번에 바뀝니다.

```python
# build.py 상단
BASE_URL = "https://travel-code-hub.pages.dev"
```

---

## 5. Cloudflare Pages 0원 연결 (1회, 3단계)

1. [dash.cloudflare.com](https://dash.cloudflare.com) → **Workers & Pages → Create → Pages → Connect to Git** → `Icedcoffee-cat/travel-code-hub` 선택
2. 빌드 설정은 비워 둡니다 — **Framework preset: None / Build command: (없음) / Output directory: `/`** (이 저장소 루트에 HTML이 이미 있습니다)
3. **Save and Deploy** → `https://travel-code-hub.pages.dev` 발급. 이후 `git push`만 하면 자동 재배포됩니다.

GitHub Pages로도 바로 열립니다: 저장소 **Settings → Pages → Deploy from a branch → main / (root)**. (프로젝트 주소 `icedcoffee-cat.github.io/travel-code-hub/`로 열면 내부 링크는 상대 경로라 동작하지만, canonical·sitemap은 `BASE_URL` 기준이므로 Pages 도메인을 바꾼 뒤 다시 빌드하세요.)

---

## 6. Google 서치콘솔 `sitemap.xml` 제출

1. [search.google.com/search-console](https://search.google.com/search-console) → 속성 추가 → **URL 접두어**에 라이브 주소(`https://travel-code-hub.pages.dev/`) 입력
2. 소유 확인(Cloudflare Pages 도메인이면 DNS 확인 또는 HTML 파일 확인)
3. 왼쪽 **Sitemaps** → `sitemap.xml` 입력 → **제출**
4. `BASE_URL`을 바꾼 경우 새 주소로 다시 제출합니다.

---

## 7. 매일 자동 갱신 구조

1. 매일 아침 여행 특가·항공권을 다시 확인해 `data/deals.json`의 가격·할인·마감·`verified`·`updated`를 갱신
2. `python3 build.py` 실행 (안전 검사 통과 시에만 생성)
3. `git add . && git commit -m "chore: daily deals update YYYY-MM-DD" && git push`
4. Cloudflare Pages가 push를 감지해 자동 배포 → `sitemap.xml`의 `lastmod`도 함께 갱신

> 마감이 지난 카드는 `deadline`을 지우거나 새 값으로 바꾸고, 새로 확인한 항목은 `verified`를 오늘 날짜로 적으면 카드의 `NEW`/`마감임박` 배지가 자동으로 다시 계산됩니다(빌드 시점 기준 2일 내 확인 = NEW, 7일 내 마감 = 마감임박).

---

## 8. 폴더 구조

```
travel-code-hub/
├─ build.py              # 빌더 + 템플릿 + 6개국어 문구 + 안전 검사
├─ data/deals.json       # 단일 데이터 소스 (deals · flights)
├─ index.html …          # 생성물 (루트 · klook/ · trip/ · nolmate/ · 3hours/ · flights/)
├─ en/ zh/ ja/ th/ pt/   # 생성물 (index · klook · trip · flights)
├─ robots.txt · sitemap.xml · 404.html · _headers · .nojekyll
└─ README.md
```

생성된 HTML은 빌드 산출물이지만 그대로 커밋해 두어야 Cloudflare Pages / GitHub Pages가 빌드 없이 서빙할 수 있습니다.
