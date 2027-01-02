# AGENTS.md — choiyongho-hub

최용호의 통합 자기소개 허브 (`https://choiyongho.kr`). 작업 전 이 문서와 `README.md`를 읽으세요.

## 절대 규칙 (공개 페이지)

- **개인정보 금지**: 전화번호, 생년월일/DOB, 군 복무·부대·지역(철원), 개인 이메일, 성적/평점, 주소, 회사·학교의 사적 정보. 이름 `최용호`와 공개 서비스 이름만 노출한다. **예외 1개**: 하단 관리자 문의로 공개하기로 한 `cyh050404@naver.com` 만 노출 허용(다른 이메일·연락처는 금지).
- `중앙대학교`는 `CAU Major Pro` 카드 설명 안에서만 언급한다.
- 공개 저장소(`choiyongho-git/choiyongho-hub`)이자 공개 페이지다. 커밋 메시지·README·OG 이미지에도 사적 정보를 남기지 않는다.

## 구조

- 빌드 없음. `index.html` 하나에 CSS·JS 인라인. 외부 폰트/CDN/라이브러리 요청 0건 (초고속).
- 디자인: **블랙 & 화이트 모노크롬** 미니멀(컬러 금지 — `#FFFFFF`/`#0A0A0A`/그레이만), 모바일 우선(390×844), 라이트 기본 + 다크 토글(`html[data-theme="dark"]`, `localStorage['choiyongho-theme']`).
- 라이트: 배경 `#FFFFFF`, 텍스트·모노그램·강조 `#0A0A0A`, 서피스 `#F5F5F5`, 헤어라인 `#E5E5E5`.
- 다크: 배경 `#0A0A0A`, 텍스트·모노그램·강조 `#FFFFFF`, 서피스 `#171717`, 헤어라인 `#2A2A2A`.
- 아이콘은 이모지 대신 인라인 SVG(`currentColor`). 상태 필은 모노크롬 `LIVE`(반전)만 사용한다 (`SOON` 필·카드는 2026-12-24 제거).
- 색·라운드·간격·글자 크기·그림자 등 모든 토큰은 `:root` 와 `html[data-theme="dark"]`의 CSS 변수에만 정의한다.
- 파비콘 `icon.svg` + iOS 홈 화면용 `apple-touch-icon.png`(180×180), 공유 미리보기 `og.png`(1200×630). `<head>`에 JSON-LD(WebSite/Person) 포함.
- **히어로**: `최용호` 제목(h1) + 바로 아래 한 줄 소개 `.bio`(`일상의 불편함을 작고 빠른 웹으로 만듭니다.`) — 아바타·태그라인 배지 없음 (2026-12-24 정리, 2026-12-26 한 줄 소개 추가).
- 섹션 헤더: `.section-title`은 한국어 **`프로젝트` · `리뷰` · `연락처`** 로 통일.
- 카드: `.projects` 안의 `a.card` 5개(거르삼 · CAU Major Pro · 페르소나 · S3 · 주막, 모두 `LIVE`). 준비 중(`SOON`) 카드는 두지 않는다. 5번째 카드 `주막`(부제 `주식 막막할 때 들르는 곳`)은 2027-01-02 `주식 브리프`에서 이름만 바꿨고 링크 `stock.choiyongho.kr`·아이콘은 그대로다.
- **리뷰 (`#reviewSection`)**: Projects 아래 모노크롬 카드. `★ 리뷰 남기기` 접이식 `#rvFold`가 **기본 접힘**(목록·평균은 펼치지 않아도 보임). 별점 1~5(★/☆), 닉네임(기본 익명), 프로젝트 선택(전체/거르삼/CAU Major Pro/페르소나/S3/주막), 300자 리뷰. **공용 DB(Upstash Redis · `api/reviews.js`)** 에 저장해 모든 방문자가 실시간 공유: `GET/POST/DELETE /api/reviews` (키 `reviews:hub`, 최신 200개), `GET` 응답 필드는 `{ id, rating, nickname, project, text, createdAt }` 만(deleteToken·ipHash 비노출). 내가 남긴 리뷰의 `deleteToken` 은 `localStorage['choiyongho-review-tokens-v1']` 에만 저장해 **삭제 버튼은 내 리뷰에만** 표시. 안내 문구 `작성한 리뷰는 모든 방문자에게 함께 보여요` + `메일로 관리자께 보내기`. 서버 env가 없는 환경(`mode:'local'`)에서만 `localStorage['choiyongho-reviews-v1']` 로 폴백.
- **리뷰 빈 상태·유효성**: 리뷰가 **3개 미만**이면 평균 요약(`#rvSummary`)의 평균 별점·개수를 숨기고 `소중한 피드백을 기다리고 있어요.` 문구 + 등록된 리뷰 목록만 보여준다(0·1·2개 모두 `0.0`·`N개` 미노출). 3개 이상일 때만 평균 별점·개수 표시. 제출 전 클라이언트·서버 양쪽에서 공백만 · 2자 미만 · 링크 3개 이상 · 같은 글자 10회 이상 반복 · 제로폭 공백만 은 차단.
- **리뷰 API (`api/reviews.js`)**: Vercel Serverless Function(의존성 0, `fetch`로 Upstash REST). env `KV_REST_API_URL`·`KV_REST_API_TOKEN`(Vercel Upstash 연동 자동 주입, DB `yongho-reviews-db` 공용) / 선택 알림 훅 `NOTIFY_WEBHOOK_URL`(새 리뷰 JSON POST) 또는 `RESEND_API_KEY`(→ `NOTIFY_TO_EMAIL`, 기본 `cyh050404@naver.com` 로 메일). IP 해시 기준 10초에 1개·1시간에 10개 제한, `X-Delete-Token` 검증 후 삭제.
- **관리자 문의 (`#contactSection`)**: Review 아래·푸터 위 카드. HTML·초기 화면에 이메일을 평문으로 두지 않고 `관리자 문의` 라벨과 `이메일 복사`·`메일 보내기` 두 버튼만 보여준다. 버튼을 눌렀을 때만 JS가 `['cyh050404', 'naver.com'].join('@')`로 주소를 조합해 복사(클립보드 + `execCommand('copy')` 폴백, 토스트 `복사했어요`) 또는 `location.href = 'mailto:' + 주소`를 실행한다. 리뷰 폼의 `메일로 관리자께 보내기`(`#rvMail`)도 클릭 시에만 mailto를 조합한다.

## 바꾸는 곳 (한 곳 원칙)

| 바꿀 것 | 위치 |
|---|---|
| 서비스 URL (`georeusam`, `cau`, `persona`, `s3`, `stock`, …) | `index.html` 스크립트 맨 위 `LINKS` 상수 **한 곳**. 카드 `href`는 JS 미동작 폴백이므로 같이 맞춰 둔다. |
| 프로젝트 카드 추가/수정 | `index.html` `.projects` 안의 카드 블록 + `LINKS` 한 줄 |
| 히어로·메타 문구 | `index.html` `.hero` (h1 `최용호` + `.bio` 한 줄 소개) · `<head>` title/description/OG/Twitter |
| 관리자 이메일 | `index.html` 스크립트의 `adminEmail()` = `['cyh050404', 'naver.com'].join('@')` (클릭 시에만 조합 — HTML 평문 금지) |
| 색상·다크 테마 | `index.html` `<style>` 상단 CSS 변수 (무채색만 유지 — 컬러 값 넣지 말 것) |
| 메타·OG·canonical | `index.html` `<head>` (현재 `https://choiyongho.kr/` 기준) |

## 현재 링크 (커스텀 서브도메인 · 2027-01-02 기준)

- `georeusam` → https://rjfm3.choiyongho.kr (거르삼 · GitHub Pages `top3-eats`)
- `cau` → https://cau.choiyongho.kr (CAU Major Pro)
- `persona` → https://persona.choiyongho.kr (페르소나 · 상대에 맞게, 말투 전환)
- `s3` → https://s3.choiyongho.kr (S3 · Solo · Simple · Select — 혼자 놀기 3가지 랜덤 추천)
- `stock` → https://stock.choiyongho.kr (주막 · 주식 막막할 때 들르는 곳)
- 참고: `https://place.choiyongho.kr`(가는중인곳 · `yongho`)는 허브에서 2026-12-26 `거르삼`으로 교체됐다. 리뷰 프로젝트 값도 `거르삼`이고, 옛 `가는중인곳` 값은 API·프론트에서 `거르삼`으로 읽힌다. 2027-01-02 `주식 브리프` → `주막` 리브랜딩 후 옛 `주식 브리프` 값도 API `PROJECT_ALIASES` 에서 `주막`으로 읽힌다.

## 배포·검증

- GitHub `choiyongho-git/choiyongho-hub` `main` 푸시 → Vercel 프로젝트 `choiyongho-hub` 자동 배포.
- 수정 후에는 반드시 `tests/verify.py`로 라이브 페이지를 검증한다:
  - 390×844 라이트/다크, 1280×800
  - 콘솔 에러 0, 가로 overflow 0, 모든 색이 무채색(R=G=B)인지 확인
  - 테마 토글 동작·새로고침 유지
  - 카드 링크 5개 정상(`href`), 준비 중 카드 비링크
  - 리뷰: `GET /api/reviews` mode·필드 스키마, 작성→공용 목록·평균·새로고침 유지, **빈 localStorage 컨텍스트 B에서 보임+삭제 버튼 없음**, 내 컨텍스트 A에서 삭제→DB·컨텍스트 B에서 사라짐·가짜 리뷰 0개 정리, 관리자 문의 복사/토스트·mailto, 노출 이메일이 관리자 문의 1개뿐인지
  - 핸들러 단위 테스트: `node --test tests/reviews-handler.test.js`
- 스크린샷 저장 위치: `/workspace/screenshots/choiyongho-hub/` (`mobile-light.png`, `mobile-dark.png`) · 거르삼 교체 검증은 `choiyongho-hub-georeusam/`

## 도메인 연결 체크리스트 (2026-12-23 완료)

1. **DNS 레코드** (가비아 DNS에 입력 완료 — Vercel 프로젝트별 실제 표시값):

   | 호스트 | 타입 | 값 | 프로젝트 |
   |---|---|---|---|
   | `@` | `A` | `216.198.79.1` | `choiyongho-hub` (`choiyongho.kr`) |
   | `place` | `CNAME` | `b3dc39a9e6416011.vercel-dns-017.com.` | `yongho` (`place.choiyongho.kr`) |
   | `cau` | `CNAME` | `b2a9a9e15cb41c9e.vercel-dns-017.com.` | `caumajor-pro-cyh` (`cau.choiyongho.kr`) |
   | `persona` | `CNAME` | `85dbf5a0a6aa3f61.vercel-dns-017.com.` | 페르소나 (`persona.choiyongho.kr`, 2026-12-30 확인) |
   | `s3` | `CNAME` | (다른 작업에서 가비아 DNS에 추가) | S3 (`s3.choiyongho.kr`, Vercel 프로젝트 `solo-play`, 2027-01-01 연결 중) |
   | `stock` | `CNAME` | (다른 작업에서 가비아 DNS에 추가) | 주막 (`stock.choiyongho.kr`, 주식 막막할 때 들르는 곳, Vercel 프로젝트 `stock-brief`, 2027-01-02 연결 중) |

   세 도메인은 해당 Vercel 프로젝트의 Settings → Domains에 추가되어 있고 `Valid Configuration`·HTTPS 인증서 발급 완료.
2. `LINKS` 다섯 줄을 `https://rjfm3.choiyongho.kr`(거르삼), `https://cau.choiyongho.kr`(CAU Major Pro), `https://persona.choiyongho.kr`(페르소나), `https://s3.choiyongho.kr`(S3), `https://stock.choiyongho.kr`(주막)로 교체 (+ 카드 `href` 폴백) — 완료 (2026-12-26 가는중인곳 → 거르삼, 2026-12-30 페르소나 추가, 2027-01-01 S3 추가, 2027-01-02 주식 브리프 → 주막 추가·리브랜딩).
3. 여섯 도메인 모두 HTTP 200 확인 완료(2026-12-30 persona 포함, 2027-01-01 s3는 DNS 연결 작업 후 확인, 2027-01-02 stock은 DNS 연결 작업 후 확인).
