# choiyongho.kr — 최용호 통합 자기소개 허브

최용호의 인스타그램 바이오·개인 소개용 **원페이지 허브**입니다.
히어로는 이름 **`최용호`** 와 바로 아래 한 줄 소개 **`일상의 불편함을 작고 빠른 웹으로 만듭니다.`**, `거르삼`, `CAU Major Pro`, `페르소나`, `S3`, `주막` 다섯 실제 서비스 카드를 연결합니다. (2026-12-26 `가는중인곳` → `거르삼` 교체 · 한 줄 소개·섹션 제목 `프로젝트`/`리뷰`/`연락처` 통일 · 2026-12-30 `페르소나` 카드 추가 · 2027-01-01 `S3` 카드 추가 · 2027-01-02 `주식 브리프` 5번째 카드 추가 후 `주막`으로 리브랜딩)

디자인은 **블랙 & 화이트 모노크롬**(라이트 `#FFFFFF`/`#0A0A0A`, 다크 `#0A0A0A`/`#FFFFFF`, 무채색 그레이만 사용)입니다.

- **라이브**: https://choiyongho.kr (구 주소 https://choiyongho-hub.vercel.app)
- **저장소**: https://github.com/choiyongho-git/choiyongho-hub
- **구성**: 빌드 없는 단일 `index.html` (HTML + CSS + JS 인라인) + 정적 자산

## 하단 리뷰 · 관리자 문의

- **리뷰** (기본 접힘 `★ 리뷰 남기기`): 별점(1~5)·닉네임(선택, 기본 `익명`)·프로젝트 선택(전체·거르삼·CAU Major Pro·페르소나·S3·주막)·300자 리뷰를 **공용 DB(Upstash Redis, `api/reviews.js`)** 에 저장해 모든 방문자가 실시간으로 함께 봅니다. `GET/POST/DELETE /api/reviews` (키 `reviews:hub`, 최신 200개), `GET` 은 `{ id, rating, nickname, project, text, createdAt }` 만 내려줍니다(deleteToken·ipHash 비노출). 프로젝트 이름 변경 전 값(`가는중인곳` → `거르삼`, `주식 브리프` → `주막`)은 API `PROJECT_ALIASES` 에서 새 이름으로 정규화합니다. 내가 남긴 리뷰의 deleteToken 은 `localStorage['choiyongho-review-tokens-v1']` 에만 저장해 삭제 버튼이 내 리뷰에만 보입니다. 안내 `작성한 리뷰는 모든 방문자에게 함께 보여요` + `메일로 관리자께 보내기`(제목 `[choiyongho.kr 리뷰]`). 서버 env가 없을 때(`mode:'local'`)만 `localStorage['choiyongho-reviews-v1']` 로 폴백합니다. **리뷰 0개면 평균 요약을 숨기고 `첫 번째 피드백을 남겨주세요.` 만 표시**하고, 1개부터 평균 별점·개수를 보여줍니다. 제출 전 공백만·2자 미만·링크 3개 이상·같은 글자 10회 이상 반복은 차단합니다.
- **리뷰 API env** (Vercel Upstash 연동이 자동 주입): `KV_REST_API_URL`, `KV_REST_API_TOKEN` / 선택 알림 훅: `NOTIFY_WEBHOOK_URL`(새 리뷰 JSON POST) 또는 `RESEND_API_KEY`(`NOTIFY_TO_EMAIL`, 기본 `cyh050404@naver.com`).
- **연락처**: 정적 HTML에 이메일 평문 없이 `#contactCard` 의 `data-u` + `data-d` 조합을 JS가 합쳐 표시 + `복사`(클립보드·`복사됨` 토스트) + `메일 보내기`(`mailto:`).

## 파일 구성

| 파일 | 역할 |
|---|---|
| `index.html` | 허브 전체 (스타일·스크립트·카드 마크업 모두 포함) |
| `icon.svg` | 파비콘 (블랙 바탕 흰색 CYH 모노그램) |
| `apple-touch-icon.png` | iOS 홈 화면 추가용 터치 아이콘 (180×180, `icon.svg`와 동일 디자인) |
| `og.png` | SNS·인스타 링크 미리보기 이미지 (1200×630, 히어로 `최용호` + LIVE 카드 5개) |
| `robots.txt` / `sitemap.xml` | 검색엔진용 (canonical `https://choiyongho.kr/`) |
| `vercel.json` | 캐시 헤더 등 Vercel 정적 설정 |
| `tests/verify.py` | Playwright 라이브 검증 스크립트 (390×844 · 1280×800, 콘솔 에러·가로 넘침·테마 토글·모노크롬·리뷰/관리자 문의) |

## 새 프로젝트 카드 추가하는 법

`index.html`의 `.projects` 안에 기존 카드를 복사해서 한 블록만 추가하면 됩니다.

```html
<a class="card fade-up d4" data-link="myapp"
   href="https://myapp.example.com" target="_blank" rel="noopener noreferrer"
   aria-label="서비스 이름 — 새 창에서 열기">
  <div class="icon-box" aria-hidden="true">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v18M3 12h18" /></svg>
  </div>
  <div class="card-body">
    <div class="card-head">
      <span class="card-title">서비스 이름</span>
      <span class="pill pill--live">LIVE</span>
    </div>
    <p class="card-sub">한 줄로 끝나는 설명</p>
  </div>
  <span class="arrow" aria-hidden="true">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 5 7 7-7 7" /></svg>
  </span>
</a>
```

그다음 스크립트 맨 위의 `LINKS` 상수에 `myapp: 'https://myapp.example.com'` 한 줄을 추가합니다.
(아이콘은 `icon-box` 안의 인라인 SVG라 `currentColor`로 자동으로 흑/백을 따라갑니다. 크기만 25px 근처로 유지하세요.)

> 🔒 **공개 안전 원칙** — 이 페이지는 공개 인터넷·인스타 바이오에 노출됩니다.
> 전화번호, 생년월일, 군 복무/부대·지역, 개인 이메일, 성적 등 사적인 정보는 절대 넣지 마세요.
> (예외: 하단 **관리자 문의**에 공개하기로 한 `cyh050404@naver.com` 1개만 허용)

## 도메인(`choiyongho.kr`) 연결 (2026-12-23 완료)

도메인 3개는 Vercel 각 프로젝트의 **Settings → Domains**에 추가되어 있고, 아래 DNS 레코드로 연결이 끝났습니다(가비아 DNS, HTTPS 인증서 발급됨).

1. **DNS 레코드 — 도메인 구매처(등록기관) DNS 설정에 입력한 3줄**

   | 호스트 | 타입 | 값 | 연결 프로젝트 |
   |---|---|---|---|
   | `@` (apex, 루트) | `A` | `216.198.79.1` | `choiyongho-hub` → 이 허브 `choiyongho.kr` |
   | `place` | `CNAME` | `b3dc39a9e6416011.vercel-dns-017.com.` | `yongho` → 가는중인곳 `place.choiyongho.kr` (허브에서는 2026-12-26부터 거르삼으로 교체) |
   | `cau` | `CNAME` | `b2a9a9e15cb41c9e.vercel-dns-017.com.` | `caumajor-pro-cyh` → CAU Major Pro `cau.choiyongho.kr` |
   | `rjfm3` | `CNAME` | GitHub Pages (`top3-eats` 저장소 `CNAME`) | 거르삼 `rjfm3.choiyongho.kr` (2026-12-26 연결) |
   | `persona` | `CNAME` | `85dbf5a0a6aa3f61.vercel-dns-017.com.` | 페르소나 `persona.choiyongho.kr` (Vercel 프로젝트, 2026-12-30 확인) |
   | `s3` | `CNAME` | (다른 작업에서 가비아 DNS에 추가) | S3 `s3.choiyongho.kr` (Vercel 프로젝트 `solo-play`, 2027-01-01 연결 중) |
   | `stock` | `CNAME` | (다른 작업에서 가비아 DNS에 추가) | 주막 `stock.choiyongho.kr` (주식 막막할 때 들르는 곳 · Vercel 프로젝트 `stock-brief`, 2027-01-02 연결 중) |

   - 값은 Vercel 각 프로젝트의 **Settings → Domains → DNS Records**에 실제로 표시된 프로젝트 전용 값입니다. (마지막 `.`까지 그대로 입력)
   - 기존에 `@`에 다른 `A`/`AAAA` 레코드가 있으면 지우고 위 `A`만 남깁니다.
   - 반영 후 Vercel Domains 화면에서 **Refresh status** → `Valid Configuration`이 뜨면 완료(HTTPS 인증서 자동 발급).
2. **`index.html`의 `LINKS` 다섯 줄 (교체 완료)**
   ```js
   var LINKS = {
     georeusam: 'https://rjfm3.choiyongho.kr',
     cau:       'https://cau.choiyongho.kr',
     persona:   'https://persona.choiyongho.kr',
     s3:        'https://s3.choiyongho.kr',
     stock:     'https://stock.choiyongho.kr'
   };
   ```
   (같은 파일 카드의 `href` 폴백 값도 같이 바꿔 두면 JS 없이도 동작합니다.)
3. 주소 모두 HTTPS로 열리는지 확인: `https://choiyongho.kr`, `https://rjfm3.choiyongho.kr`, `https://cau.choiyongho.kr`, `https://persona.choiyongho.kr`, `https://s3.choiyongho.kr`, `https://stock.choiyongho.kr`

## 배포

`main` 브랜치에 푸시하면 Vercel GitHub 연동으로 자동 배포됩니다.
수동으로는 `npx vercel --prod` 를 쓸 수 있습니다.

## 로컬 확인

```bash
python3 -m http.server 8080 --directory .   # http://localhost:8080
python3 tests/verify.py http://localhost:8080
```
