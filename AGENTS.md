# AGENTS.md — choiyongho-hub

최용호의 통합 자기소개 허브 (`https://choiyongho.kr`). 작업 전 이 문서와 `README.md`를 읽으세요.

## 절대 규칙 (공개 페이지)

- **개인정보 금지**: 전화번호, 생년월일/DOB, 군 복무·부대·지역(철원), 이메일, 성적/평점, 주소, 회사·학교의 사적 정보. 이름 `최용호`와 공개 서비스 이름만 노출한다.
- `중앙대학교`는 `CAU Major Pro` 카드 설명 안에서만 언급한다.
- 공개 저장소(`choiyongho-git/choiyongho-hub`)이자 공개 페이지다. 커밋 메시지·README·OG 이미지에도 사적 정보를 남기지 않는다.

## 구조

- 빌드 없음. `index.html` 하나에 CSS·JS 인라인. 외부 폰트/CDN/라이브러리 요청 0건 (초고속).
- 디자인: **블랙 & 화이트 모노크롬** 미니멀(컬러 금지 — `#FFFFFF`/`#0A0A0A`/그레이만), 모바일 우선(390×844), 라이트 기본 + 다크 토글(`html[data-theme="dark"]`, `localStorage['choiyongho-theme']`).
- 라이트: 배경 `#FFFFFF`, 텍스트·모노그램·강조 `#0A0A0A`, 서피스 `#F5F5F5`, 헤어라인 `#E5E5E5`.
- 다크: 배경 `#0A0A0A`, 텍스트·모노그램·강조 `#FFFFFF`, 서피스 `#171717`, 헤어라인 `#2A2A2A`.
- 아이콘은 이모지 대신 인라인 SVG(`currentColor`). 상태 필은 모노크롬 `LIVE`(반전) / `SOON`(아웃라인).
- 색·라운드·그림자 등 모든 토큰은 `:root` 와 `html[data-theme="dark"]`의 CSS 변수에만 정의한다.
- 카드: `.projects` 안의 `a.card` (`.card--soon`은 준비 중인 비링크 카드).

## 바꾸는 곳 (한 곳 원칙)

| 바꿀 것 | 위치 |
|---|---|
| 서비스 URL (`place`, `cau`, …) | `index.html` 스크립트 맨 위 `LINKS` 상수 **한 곳**. 카드 `href`는 JS 미동작 폴백이므로 같이 맞춰 둔다. |
| 프로젝트 카드 추가/수정 | `index.html` `.projects` 안의 카드 블록 + `LINKS` 한 줄 |
| 소개 문구(이름·바이오·태그라인) | `index.html` `.hero` |
| 색상·다크 테마 | `index.html` `<style>` 상단 CSS 변수 (무채색만 유지 — 컬러 값 넣지 말 것) |
| 메타·OG·canonical | `index.html` `<head>` (현재 `https://choiyongho.kr/` 기준) |

## 현재 링크 (도메인 연결 전 임시 주소)

- `place` → https://ganeunjung-cyh.vercel.app (도메인 연결 후 `https://place.choiyongho.kr`)
- `cau` → https://caumajor-pro-cyh.vercel.app (도메인 연결 후 `https://cau.choiyongho.kr`)

## 배포·검증

- GitHub `choiyongho-git/choiyongho-hub` `main` 푸시 → Vercel 프로젝트 `choiyongho-hub` 자동 배포.
- 수정 후에는 반드시 `tests/verify.py`로 라이브 페이지를 검증한다:
  - 390×844 라이트/다크, 1280×800
  - 콘솔 에러 0, 가로 overflow 0, 모든 색이 무채색(R=G=B)인지 확인
  - 테마 토글 동작·새로고침 유지
  - 카드 링크 2개 정상(`href`), 준비 중 카드 비링크
- 스크린샷 저장 위치: `/workspace/screenshots/choiyongho-hub/` (`mobile-light.png`, `mobile-dark.png`)

## 도메인 연결 후 체크리스트

1. **DNS 레코드** (도메인 등록기관 설정 — Vercel 프로젝트별 실제 표시값):

   | 호스트 | 타입 | 값 | 프로젝트 |
   |---|---|---|---|
   | `@` | `A` | `216.198.79.1` | `choiyongho-hub` (`choiyongho.kr`) |
   | `place` | `CNAME` | `b3dc39a9e6416011.vercel-dns-017.com.` | `yongho` (`place.choiyongho.kr`) |
   | `cau` | `CNAME` | `b2a9a9e15cb41c9e.vercel-dns-017.com.` | `caumajor-pro-cyh` (`cau.choiyongho.kr`) |

   세 도메인은 이미 해당 Vercel 프로젝트의 Settings → Domains에 추가되어 있음(대기 상태 `Invalid Configuration`).
2. `LINKS` 두 줄을 `https://place.choiyongho.kr`, `https://cau.choiyongho.kr`로 교체 (+ 카드 `href` 폴백).
3. 세 도메인 모두 HTTP 200·HTTPS 인증서 발급 확인 후 푸시.
