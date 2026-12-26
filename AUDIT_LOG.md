# AUDIT_LOG — choiyongho.kr 6단계 전수 감사 · 추가 단계(UI 단순화) · 자동 수정

---

## 🎨 polish-hub-and-fix-georeusam — 허브 UI/문구/스팸 방지 보완 (2026-12-26 · `polish-hub-and-fix-georeusam` 브랜치, `main` 미변경)

> 브랜치: `polish-hub-and-fix-georeusam` (origin에 푸시) · 코드 변경 `577ff81` · 이 AUDIT_LOG 커밋이 마지막
> 검증: `node --test tests/reviews-handler.test.js` **17/17 PASS** · `tests/verify.py`(로컬 목 API 서버) **ALL PASS** · 로컬 Playwright 모의 검증 **328/328 PASS** · 실제 공유 DB(★5 익명 `굿` 1개) **무변경**

### 1) 수정 요약 (UI · 문구 · 스팸 방지)

| 항목 | 내용 |
|---|---|
| 한 줄 소개 | 히어로 `# 최용호` 바로 아래 `.bio` — `일상의 불편함을 작고 빠른 웹으로 만듭니다.` (모바일 14px · 데스크톱 16px, `--text-sub`, 가운데 정렬, `text-wrap: balance`). `.hero`를 세로 flex로 바꿈. JSON-LD Person에 `description` 추가. 검/흰 모노크롬과 카드 2장 구성 유지 |
| 섹션 제목 | `Projects`/`Review`/`Contact` → **`프로젝트`** / **`리뷰`** / **`연락처`** (`.section-title` 12px · 자간 0.14em · 대문자 변환 제거) |
| 리뷰 0개 빈 상태 | 리뷰가 0개면 `#rvSummary`(평균·별·개수)를 숨기고 **`첫 번째 피드백을 남겨주세요.`** 한 줄만 표시. `#rvAvgScore/Stars/Count` 초기값을 빈 문자열로 두어 0.0·☆☆☆☆☆·0개가 DOM에 남지 않음. 1개 이상일 때만 평균 별점·개수 표시 |
| 리뷰 유효성(클라이언트) | 공백·제로폭 공백(`\u200B-\u200D\uFEFF`)만 → 차단 · **2자 미만** 차단 · **링크 3개 이상**(`https?://`·`www.`) 차단 · **같은 글자 10회 이상 연속 반복** 차단 (문구: 「리뷰 내용을 2자 이상 입력해 주세요」 「링크는 2개까지 넣을 수 있어요」 「같은 글자를 너무 많이 반복했어요」) |
| 리뷰 유효성(서버 `api/reviews.js`) | `cleanText`가 제로폭 공백 제거 · 2자 미만 400 `invalid_text` · 링크 3개 이상 400 `too_many_links` (기존 10초/1시간 IP 속도 제한 유지) |
| 이메일 스팸 방지 | `#contactCard` 에 **`data-u="cyh050404"` + `data-d="naver.com"`** 만 두고 JS가 합쳐 `#contactEmail` 텍스트·`#contactMail` `mailto:`·리뷰 메일 링크를 만듦. **정적 `index.html`에 평문 이메일 0건**(`grep` 확인) · 복사·토스트 `복사됨`·`mailto:` UX 그대로 · JS 꺼진 환경은 `<noscript>` 간결 안내 `cyh050404 (골뱅이) naver.com` |
| 문서·테스트 | `AGENTS.md`·`README.md` 현재 구조로 갱신 · `tests/reviews-handler.test.js`에 스팸 검증 테스트 추가 · `tests/verify.py` 기대값(bio·한국어 제목·빈 상태 문구) 갱신 |

### 2) 검증 기록
- `node --check api/reviews.js` · 인라인 스크립트 `node --check` OK · `node --test tests/reviews-handler.test.js` 17/17
- `tests/verify.py http://127.0.0.1:4320` (로컬 메모리 목 API 서버 — 실제 Upstash 미접촉): **ALL PASS**
- 로컬 Playwright(375/390/430/1280 × 라이트·다크, `page.route`로 `/api/reviews` 모킹): 리뷰 0개 빈 상태 · 1개+ 평균/개수 · 작성→삭제 · 에러+다시 시도 · 유효성 5종 · 이메일 JS 렌더 · 가로 overflow 0 · 콘솔 에러 0 · 모노크롬 · 터치 44px → **328/328 PASS**
- 스크린샷: `/workspace/screenshots/polish-hub-georeusam/hub-390-light-empty-review.png`(0개 모킹) · `hub-390-light.png`(1개+) · `hub-390-dark-empty-review.png` · `hub-1280-light-empty-review.png`
- 리포트: `/workspace/_scratch/polish/hub_local_report.json`

### 3) 커밋 · 복구
- `577ff81` ✨ 허브: 한 줄 소개·섹션 제목 한국어 통일·리뷰 0개 빈 상태·유효성 검사·이메일 JS 조합 렌더 → `AUDIT_LOG` 기록 커밋(이 커밋)
- `main`·라이브는 그대로(변경/머지 없음). Vercel 프리뷰에서 확인 후 `main` 머지 여부는 용호님 결정.
```bash
cd /workspace/choiyongho-hub
git checkout main                 # 작업 전으로 복구 (main은 건드리지 않았음)
git checkout polish-hub-and-fix-georeusam && git log --oneline -3
```

---

> 작업 브랜치: `nightly-audit` (origin/nightly-audit에 푸시) → 모든 검증 통과 후 `main`에 머지·배포
> 라이브 배포 커밋: `main` `aa628f8` (`nightly-audit` `a156890` → `aa628f8`) · 배포 후 라이브 검증 ALL PASS
> 작업 기준 시각: 2026-12-24 (Asia/Seoul)

## 아침 요약 (Morning Summary)

### 수정 완료 목록

| 단계 | 내용 | 결과 |
|---|---|---|
| 1. 구조·빌드·테스트 | 사용하지 않는 CSS 변수/클래스(`SOON` 카드·배지, `avatar-*`, `surface-2`) 제거, `tests/__pycache__` 제거, README/AGENTS 문서 정합성 수정(이모지 예시→SVG, `apple-touch-icon.png`·JSON-LD 반영) | `node --check` OK · `node --test` 16/16 PASS |
| 2. SEO·공유 메타 | `meta description`·`og:description`·`twitter:description` 문구 통일, `twitter:image:alt`·`og:image:type`·`robots` 메타 추가, **JSON-LD**(WebSite/Person/WebApplication×2) 추가, `apple-touch-icon.png`(180×180) 신규 생성, **`og.png` 재생성**(옛 바이오 문구 `일상에서 필요한 걸 직접 만들고 있어요.`·`CYH · BUILD & MAKE` 제거 → `최용호` + LIVE 카드 2개), `sitemap.xml` `lastmod` 추가, `vercel.json` 캐시·보안 헤더(`nosniff`, `Referrer-Policy`, `Permissions-Policy`) 추가 | 모든 자산 HTTP 200 (라이브 확인은 6단계 참고) |
| 3. 모바일 반응형·UX | 터치 영역 44×44 보장(테마 토글 40→44, 별점 36→44, 보조 버튼 40→44, 리뷰 삭제 버튼 44×44, 다시 시도 버튼 36→44), `env(safe-area-inset-*)`(상·하·좌·우 + 토스트 하단), `touch-action: manipulation`, 359px 이하 2열→1열, 긴 닉네임 줄바꿈 처리 | 375·390·430px 라이트/다크 가로 overflow 0 · 터치 대상 16개 전부 ≥44×44 |
| 4. 오류·로딩·빈 상태 | 클라이언트 `fetchWithTimeout`(GET 9s · POST/DELETE 12s) + 타임아웃·오프라인 안내 문구, GET 실패 에러 상태/다시 시도, `online` 이벤트 시 자동 재시도, POST 429 서버 메시지 표시·버튼 복구·입력값 유지, 중복 제출 가드(유지), DELETE 실패 시 버튼 복구·토스트·항목 유지, 빈 상태·로딩 `aria-busy`, 서버 Upstash fetch 5s 타임아웃 | 에러 시나리오 13개 PASS |
| 5. 성능·접근성 | 대비 기준 충족: `--text-tertiary` 라이트 `#8A8A8A→#666666`(4.5:1↑) · 다크 `#737373→#8E8E8E`, 포커스 링 `rgba(...,.35)→#0A0A0A/#FFFFFF`(3:1↑), 입력·보조버튼 경계 `--control-border`(`#8A8A8A`/`#787878`, 3:1↑), `:focus-visible`에서 `border-radius` 덮어쓰기 버그 제거, 별점 radiogroup 키보드(←→↑↓·Home·End, roving tabindex), `prefers-reduced-motion` 전환 최소화, `aria-labelledby/describedby/atomic`, 랜드마크·`alt`·`aria-label` 점검 | 대비 24개 요소 라이트/다크 375·390·430 전부 PASS · 키보드 점검 PASS |
| 6. 최종 검증·배포 | 단위 테스트 16/16, `tests/verify.py`(라이브) ALL PASS, 추가 인터랙션 버그헌트 39/39 PASS, Redis에 테스트 리뷰 0개(`count:0`) | 아래 "검증 기록" 참고 |
| 7. UI 단순화·코드 복잡도 | CSS 토큰 체계화(색·라운드 `--r-*`·간격 `--sp-*`·글자 `--fs-*`·`--tap`·`--dur-*`), 반복 버튼 스타일 `.btn-primary/.btn-subtle` 공통 규칙으로 통합, 타입 스케일 정리(9.5~16.5px 난립→10/11/12/13/14/16/22/34), 그림자·테두리 정리, 모바일 여백 확대(폼 간격 10→12px 등) | 단일 `index.html` 구조 유지(AGENTS.md 규칙) · verify ALL PASS |

### 보류 · 실패 목록

- **실패/되돌림 항목: 없음.** (모든 수정이 로컬·라이브 검증 통과)
- 의도적으로 남긴 것:
  - `api/reviews.js`의 `console.error(...)`: 서버 장애 원인 파악용 오류 로그(비밀값 미포함, 정상 동작 중에는 출력 없음). 제거하지 않음.
  - 파일 분리(JS/CSS 외부 파일)는 하지 않음: `AGENTS.md`·`CLAUDE.md`의 "빌드 없음 · `index.html` 단일 파일 · 외부 요청 0건" 원칙 보호. 대신 중복 스타일을 공통 클래스·CSS 변수로 통합.
  - 리뷰 POST 후 알림 훅(`NOTIFY_WEBHOOK_URL`/`RESEND_API_KEY`)은 응답 전송 후에 실행(응답 지연 없음, 최대 1.5s 대기 후 종료).

### 아침에 직접 확인해야 할 사항

1. **도메인·DNS**: 변경 없음(기존 `choiyongho.kr` A 레코드·Vercel Domains 그대로). 새 정적 파일 `apple-touch-icon.png`가 배포 후 `https://choiyongho.kr/apple-touch-icon.png`에서 HTTP 200인지 확인 완료(6단계).
2. **Vercel 환경변수**: 변경 없음(`KV_REST_API_URL`/`KV_REST_API_TOKEN`, 선택 `NOTIFY_WEBHOOK_URL`/`RESEND_API_KEY`). Upstash `count:0` 확인.
3. **`vercel.json` 보안 헤더**(`X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`)는 이번 배포부터 적용 — 문제가 보이면 이 블록만 되돌리면 됨.
4. 소셜 미리보기 캐시: 카카오톡/인스타 등은 `og.png`를 캐시할 수 있어 새 이미지가 보이기까지 시간이 걸릴 수 있음(카카오 디벨로퍼스 캐시 초기화로 즉시 반영 가능).
5. iPhone 홈 화면에 이미 추가한 아이콘은 캐시되어 있어, 새 `apple-touch-icon.png`는 다시 추가해야 보일 수 있음.
6. 실제 기기(iOS Safari)에서 `메일로 관리자께 보내기`·`메일 보내기`가 메일 앱을 여는지 한 번 확인 권장(헤드리스에서는 `mailto:` href 형식만 검증).

---

## 작업 기록

### 시작 시점 기준선 (2026-12-24 저녁)

- `git HEAD` = `7565184 fix: Upstash REST 트랜잭션 경로를 /multi-exec 로 수정 (POST 502 storage_error 해결)`
- `https://choiyongho.kr/` HTTP 200, `GET /api/reviews` → `{ok:true, mode:"shared", count:0, reviews:[]}`
- 자산 상태: `og.png` 200, `icon.svg` 200, `robots.txt` 200, `sitemap.xml` 200, `apple-touch-icon.png` **404**, `favicon.ico` 404
- 단위 테스트: `node --test` 16/16 PASS (루트에서 실행; `node --test tests/` 처럼 디렉터리를 넘기면 Node 22가 디렉터리를 모듈로 읽어 실패하므로 `node --test` 또는 `node --test tests/reviews-handler.test.js` 사용)
- 라이브 `tests/verify.py`: **ALL PASS** (기준선)
- `og.png`(1200×630): **옛 문구 잔존 확인** — `CYH · BUILD & MAKE`, `일상에서 필요한 걸 직접 만들고 있어요.` → 2단계에서 재생성
- 브랜치: `nightly-audit` 생성 후 작업(원본 `main`은 검증 전까지 건드리지 않음)

---

### 1단계 — 프로젝트 구조 · 빌드 · 테스트

**점검**
- 파일 목록: `.gitignore`, `AGENTS.md`, `CLAUDE.md`, `README.md`, `api/reviews.js`, `icon.svg`, `index.html`, `og.png`, `robots.txt`, `sitemap.xml`, `vercel.json`, `tests/reviews-handler.test.js`, `tests/verify.py` — 사용하지 않는 파일 없음.
- `tests/__pycache__/verify.cpython-312.pyc` (gitignore 대상, 로컬 잔재) 삭제.
- `index.html` CSS 미사용 토큰: `--avatar-bg`, `--avatar-fg`, `--avatar-ring`, `--surface-2`, `--soon-bg`, `--soon-border`, `--soon-pill-bg`, `--soon-pill-fg` (0회 사용) → 제거. 미사용 클래스 `.pill--soon`, `.card--soon*` → 제거.
- `index.html` 인라인 JS: 미사용 함수·변수 없음(전부 사용 확인). `console.log` 없음.
- `api/reviews.js`: 미사용 코드 없음. `console.error` 6곳은 서버 오류 로깅(비밀값 미출력)이라 유지.
- `README.md`: 카드 추가 예시가 이모지 아이콘(`🚀`)로 적혀 있어 "이모지 대신 인라인 SVG" 규칙과 어긋남 → SVG 예시로 교체, 파일 표에 `apple-touch-icon.png` 추가, 상태 필 예시 `운영 중`→`LIVE`.
- `AGENTS.md`: `SOON` 필·카드 제거 사실, `apple-touch-icon.png`·JSON-LD, CSS 토큰 범위(라운드·간격·글자) 반영.

**검증**
- `node --check api/reviews.js` → OK
- 인라인 스크립트 추출 후 `node --check` → OK
- `node --test` → 16 tests / 16 pass / 0 fail

---

### 2단계 — SEO · 공유 메타데이터

| 항목 | 조치 |
|---|---|
| `<title>` | `최용호 · choiyongho.kr` 유지 (tests/verify.py 기준값) |
| `meta description` | 유지 — `최용호 — 가는중인곳(전국 놀거리·맛집 가이드), CAU Major Pro(중앙대 복수전공·전과 학점 계산기).` (옛 바이오 문구 없음) |
| `og:description` / `twitter:description` | `최용호 — 가는중인곳 · CAU Major Pro.` → meta description과 **동일 문구로 통일** |
| `canonical` / `og:url` | `https://choiyongho.kr/` 유지 |
| `og:image` | 200 확인, `og:image:type`·`og:image:alt` 정리, **이미지 재생성**(아래) |
| `twitter:card` | `summary_large_image` 유지, `twitter:image:alt` 추가 |
| `robots` 메타 | `index,follow,max-image-preview:large` 추가 |
| `favicon` / `apple-touch-icon` | `icon.svg`(sizes="any") 유지 + **`apple-touch-icon.png` 180×180 신규 생성**(검정 `#0A0A0A` 바탕 흰색 CYH — iOS는 SVG apple-touch-icon을 지원하지 않아 기존 `/icon.svg` 지정은 실패하던 항목) |
| JSON-LD | `WebSite` + `Person(최용호)` + `ItemList`(가는중인곳·CAU Major Pro `WebApplication`) 추가 — 공개 이름·서비스 URL만 포함, 개인정보 없음 |
| `robots.txt` | 유지 (`Allow: /`, Sitemap) |
| `sitemap.xml` | `<lastmod>2026-12-24</lastmod>` 추가 |
| `og.png` | **재생성**(1200×630, 31.8KB): 히어로 `최용호` + LIVE 카드 2개(`가는중인곳`, `CAU Major Pro`) 모노크롬. 옛 `CYH · BUILD & MAKE`·옛 바이오 문구 제거 |
| `vercel.json` | `apple-touch-icon.png` 캐시 1일 + 전 경로 보안 헤더 3종 추가 |

**검증**: 로컬 mock 서버에서 메타·JSON-LD 파싱 확인(verify.py), 라이브 배포 후 자산 HTTP 200 일괄 확인(6단계).

---

### 3단계 — 모바일 반응형 · UX (375 / 390 / 430, 라이트·다크)

**찾은 문제 → 수정**
1. 테마 토글 40×40px → 44×44px (`--tap`).
2. 별점 버튼 36×36px → 44×44px.
3. 보조 버튼(`복사`, `메일 보내기`, `메일로 관리자께 보내기`) 최소 높이 40px → 44px.
4. 리뷰 `삭제` 버튼(약 34×22px) → 최소 44×44px 터치 영역(시각 크기는 유지하도록 음수 마진으로 카드 높이 보전).
5. `다시 시도` 버튼 36px → 44px.
6. `env(safe-area-inset-*)`: 상단만 적용되어 있었음 → 좌·우·하단(+토스트 하단)까지 적용.
7. 좁은 화면(≤359px)에서 닉네임·프로젝트 2열이 빡빡 → 1열로 전환.
8. 20자 긴 닉네임이 카드 밖으로 밀릴 수 있음 → `.rv-item-nick { overflow-wrap: anywhere }`.
9. 터치 지연 방지 `touch-action: manipulation`를 `button, a, summary`에 적용.

**검증 (로컬 mock, 375×812·390×844·430×932, 리뷰 2개+긴 문자열 120자 시드, 폼 펼친 상태)**
- 라이트·다크 모두 `scrollWidth <= innerWidth` (overflow 0)
- 보이는 터치 대상 16개 전부 폭·높이 ≥ 44px
- 콘솔 에러 0 / 페이지 에러 0
- 스크린샷: `/workspace/screenshots/choiyongho-audit/375-review-open.png`, `mobile-light.png`, `mobile-dark.png`(verify.py), `mobile-review.png`

---

### 4단계 — 오류 처리 · 로딩 · 빈 상태

**찾은 문제 → 수정**
1. **타임아웃 없음**: fetch가 끝없이 대기 → `fetchWithTimeout` 도입(GET 9s, POST/DELETE 12s), 중단 시 `응답이 없어요. 연결을 확인하고 다시 시도해 주세요.`, 네트워크 실패 시 `연결이 불안정해요. 잠시 후 다시 시도해 주세요.`
2. **GET 실패 메시지 구체성 부족**: 429와 일반 실패 구분, JSON 파싱 실패도 오류 상태로 처리.
3. **오프라인 복귀 시 자동 복구 없음**: `online` 이벤트에서 `error` 상태면 자동 재시도.
4. **POST 후 목록 동기화 부재**: POST 성공 시 낙관적 반영 후 `loadSharedReviews({silent:true})`로 서버 목록과 재동기화(첫 GET이 실패했던 경우에도 전체 목록 복구).
5. **오류 문구가 입력을 고쳐도 남음**: 닉네임·프로젝트 변경 시 오류 숨김(별점·내용은 기존처럼 즉시 숨김).
6. **로딩 상태 접근성**: `#rvList`에 `aria-busy="true"` 로딩 중 표시.
7. **서버 Upstash 호출 타임아웃 없음**: `api/reviews.js` `upstashFetch`에 5초 `AbortController` 타임아웃(지연 시 502 `storage_error`로 응답, 함수 무한 대기 방지).
8. 확인(정상 동작 유지): 중복 제출 가드(`reviewBusy` + `submit.disabled`), 429 서버 메시지 표시·`Retry-After` 헤더, 삭제 실패 시 버튼 복구·토스트·항목 유지, 404는 삭제 성공으로 처리, 클립보드 API 거부 시 `execCommand` 폴백·안내 토스트, `mailto:` 링크 실시간 갱신.

**검증 (에러 주입: GET 500 → 에러 화면 → 다시 시도 복구, GET abort 조용한 새로고침, POST 429, POST 0.5초 지연 중 2회 제출 → POST 1회, POST 성공 후 초기화, DELETE 500 → 유지·복구 → 재시도 성공, clipboard 거부, mailto 갱신, 테마 토글)** → 13/13 PASS.

---

### 5단계 — 성능 · 웹 접근성

**찾은 문제 → 수정**
1. **대비 미달 (라이트)**: `--text-tertiary #8A8A8A` (흰 배경 3.45:1, `#F5F5F5` 위 3.2:1) → `#666666` (5.74:1 / 5.27:1). placeholder·메타·푸터·카운터·빈 상태 모두 개선.
2. **대비 미달 (다크)**: `--text-tertiary #737373` (`#171717` 위 3.7:1) → `#8E8E8E` (5.4:1).
3. **포커스 링 대비 미달**: `--focus rgba(10,10,10,.35)` → `#0A0A0A`(라이트) / `#FFFFFF`(다크).
4. **입력·외곽 버튼 경계 대비 미달(1.4.11)**: `#E5E5E5` → `--control-border #8A8A8A`(라이트 3.17:1↑) / `#787878`(다크 3.5:1↑). 대상: `.rv-input/.rv-select/.rv-text`, `.btn-subtle`.
5. **`:focus-visible` 버그**: 포커스 시 `border-radius: 14px`를 덮어써 카드 모서리가 바뀌던 문제 → `border-radius` 제거.
6. **별점 radiogroup 키보드 미지원**: 방향키·Home·End 이동 + roving tabindex(`tabindex=0`은 선택된 별 하나) 추가, `aria-labelledby`(별점) + `aria-describedby`(선택 안내) 연결.
7. **모션 최소화**: `prefers-reduced-motion: reduce`에서 애니메이션과 함께 transition도 0.01ms로.
8. **토스트**: `aria-atomic="true"` 추가(문구 전체 읽힘).
9. 점검·이상 없음: `<header>/<main>/<footer>` 랜드마크, h1→h2 구조, 카드 `<a>`·버튼 `<button>`·접이식 `<details>/<summary>`, 아이콘 `aria-hidden`, 외부 링크 `rel="noopener noreferrer"`+“새 창에서 열기”, `<img>` 미사용(외부 요청 0건, 인라인 SVG), 폰트·CDN 요청 0.

**검증**
- 375·390·430px 라이트/다크에서 텍스트 24개 요소 실측 대비 전부 기준 충족(일반 4.5:1, 큰 글씨 3:1).
- 키보드: Tab 첫 포커스 테마 토글(아웃라인 표시) → 카드(라운드 20px 유지) → 별점 화살표 3점·End 5점·Home 1점, roving tabindex 확인.
- `reduced_motion="reduce"` 컨텍스트에서 등장 애니메이션 무효화 확인.

---

### 6단계 — 최종 검증 · 배포

- 로컬 검증(단위 테스트 16/16, mock verify ALL PASS, 버그헌트 39/39) 통과 후 `nightly-audit` 커밋 → `origin/nightly-audit` 푸시.
- 이어서 `main`에 fast-forward 머지·푸시 → Vercel `choiyongho-hub` 프로덕션 자동 배포 확인.
- 라이브(`https://choiyongho.kr`)에서 `tests/verify.py` **ALL PASS**, 라이브 안전 감사 33/33 PASS, 자산 6종 HTTP 200, Redis `count:0`(테스트 리뷰 0개) 확인.
- 스크린샷: `/workspace/screenshots/choiyongho-audit/` (git 미포함 — `mobile-light.png`, `mobile-dark.png`, `mobile-review.png`, `shared-review-contextB.png`, `desktop-light.png`, `desktop-dark.png`, `375-review-open.png`, `live-390-dark-review-open.png`)

---

### 7단계 (추가) — UI 단순화 · 코드 복잡도 개선

**디자인 일관성**
- CSS 토큰 도입: 색(기존) + `--r-xs/sm/md/lg/pill`, `--sp-1..6`, `--tap: 44px`, `--fs-10/11/12/13/14/16/22/34`, `--dur-fast/dur`, `--control-border`. 하드코딩된 `border-radius: 10/12/14/15/20/999px`와 난립한 글자 크기(9.5·11.5·12.5·13.5·16.5px)를 토큰으로 정리.
- 반복 버튼 스타일 통합: `.btn-primary, .btn-subtle` 공통 규칙(정렬·min-height 44·라운드·커서·전환) + 변형만 분리. `.review-card, .contact-card` 공통 규칙 유지.
- 그림자·테두리 정리: 카드당 1px 헤어라인 + 라이트에서만 아주 옅은 그림자(다크 none) 유지, 내부 리뷰 항목은 border 없이 surface 배경만 사용.
- 위계 정리: `section-title(11, 800, tertiary)` → `card-title(16, 700)` → `card-sub(14, 500, text-sub)` / 라벨 `11` / 본문 `13~14` / 메타 `11~12`.

**정보 밀도·여백**
- 1차 CTA(`리뷰 남기기`, 카드 2개)만 항상 노출. 리뷰 작성 폼·안내 문구·메일 보내기는 `★ 리뷰 남기기` 접이식 안에 유지, 관리자 문의는 이메일 + 버튼 2개만.
- 폼 요소 간격 10→12px, 라벨-입력 간격 5→6px, 입력창 textarea 높이 84→88px, 카드 내부 여백 `--sp-4` 통일로 모바일 빽빽함 완화.

**파일 비대·중복 정리**
- `index.html` 단일 파일(빌드 없음·외부 요청 0) 원칙은 `AGENTS.md`·`CLAUDE.md` 규칙이므로 유지. 대신 중복 CSS를 공통 클래스/변수로 통합(약 150곳 변수 참조). JS는 헬퍼(`fetchWithTimeout`, `readJsonSafe`, `apiError`, `hideReviewError`)로 중복 정리.
- 분리 시도·되돌림: 없음(분리 자체를 하지 않음 — 위 원칙 보호).

**검증**: `tests/verify.py`(로컬 mock ALL PASS → 라이브 ALL PASS), 버그헌트 39/39 PASS, 단위 테스트 16/16.

---

## 발견한 버그 목록 (원인 → 수정 → 검증)

| # | 버그 | 원인 | 수정 | 검증 |
|---|---|---|---|---|
| 1 | `og.png`에 제거된 옛 바이오·태그라인 잔존 | 이미지 재생성 누락 | 2단계에서 재생성(현재 디자인과 일치) | 이미지 확인 · 라이브 200 |
| 2 | `apple-touch-icon`이 SVG를 가리켜 iOS에서 아이콘 미표시 | iOS가 SVG touch icon 미지원 | `apple-touch-icon.png` 180×180 생성·연결 | 라이브 200 · 이미지 확인 |
| 3 | 포커스 시 카드/버튼 모서리 라운드가 14px로 바뀜 | `:focus-visible { border-radius: 14px }` | `border-radius` 제거 | 키보드 포커스 시 20px 유지 PASS |
| 4 | 다크/라이트 보조 텍스트·포커스 링·입력 경계 대비 미달 | 저대비 회색 토큰 | `#666666`/`#8E8E8E`, `#0A0A0A`/`#FFFFFF`, `--control-border` | 24개 요소 실측 대비 PASS |
| 5 | 테마 토글·별점·삭제·보조 버튼 터치 영역 44px 미만 | 작은 고정 크기 | `--tap: 44px` 적용 | 375/390/430 전부 ≥44 PASS |
| 6 | 네트워크 무응답 시 버튼이 영구 “남기는 중…”에 고정될 수 있음 | fetch 타임아웃 없음 | `fetchWithTimeout` + 실패 시 버튼 복구 | 429·500·abort 시나리오 PASS |
| 7 | 오프라인에서 복구돼도 자동 재시도 없음 | 리스너 없음 | `online` 이벤트 재시도 | 코드·시나리오 검증 |
| 8 | 첫 GET 실패 후 새 리뷰를 남기면 목록에 새 리뷰 1개만 보임 | 초기 실패 상태에서 부분 반영 | POST 성공 후 조용한 재동기화 | 시나리오 PASS |
| 9 | 닉네임·프로젝트를 수정해도 오류 문구가 남음 | 오류 숨김 핸들러 누락 | `hideReviewError()` 연결 | 코드 검증 |
| 10 | 별점 radiogroup 키보드 조작 불가(tab 5번) | 키보드 핸들러·roving tabindex 없음 | 방향키/Home/End + roving tabindex | 키보드 테스트 PASS |
| 11 | 좁은 화면·긴 닉네임에서 줄바꿈 위험 | `overflow-wrap` 누락, 2열 고정 | `anywhere`, ≤359px 1열 | 375px 긴 닉네임 overflow 0 PASS |
| 12 | Upstash 지연 시 API 함수가 오래 대기 | 서버 타임아웃 없음 | 5초 AbortController | 단위 테스트 16/16 PASS |

---

## 검증 기록

### 로컬 (mock `/api/reviews`, 2026-12-24)
- `node --test` → 16/16 PASS
- `tests/verify.py http://127.0.0.1:8091` → **ALL PASS**
- 인터랙션 버그헌트(375/390/430 overflow·터치·대비, 키보드, reduced-motion, 에러·재시도·429·중복제출·삭제실패·클립보드·mailto·테마) → **39/39 PASS**

### 라이브 (`https://choiyongho.kr`, 배포 후 · 최종 `main` = `aa628f8`)
- `python3 tests/verify.py https://choiyongho.kr` → **RESULT: ALL PASS** (390×844 라이트/다크, 1280×800, 콘솔·페이지·요청 에러 0, 가로 overflow 0, 모노크롬, 리뷰 작성→공용 DB 반영→다른 브라우저 확인→삭제→정리, 관리자 문의 복사·mailto)
- 라이브 안전 감사(375/390/430 overflow·터치 44px·대비, 메타·JSON-LD·자산 200·og 1200×630·apple-touch-icon 180×180, GET 500 에러 화면→다시 시도 복구, POST 429(라우트 가로채기, DB 미기록), 테마·클립보드·별점 키보드) → **33 PASS / 0 FAIL**
- 자산: `/` 200 · `/og.png` 200(31,782B, 1200×630) · `/icon.svg` 200 · `/apple-touch-icon.png` 200(2,373B, 180×180) · `/robots.txt` 200 · `/sitemap.xml` 200(`lastmod 2026-12-24`)
- 응답 헤더: `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: camera=(), microphone=(), geolocation=()`, `/` `Cache-Control: public, max-age=0, must-revalidate`, `/api/reviews` `Cache-Control: no-store`
- 테스트 후 `GET /api/reviews` → `{"ok":true,"mode":"shared","site":"choiyongho.kr","count":0,"reviews":[]}` (남은 테스트 리뷰 0개)

---

## 배포 기록

- 브랜치: `nightly-audit` → `origin/nightly-audit` 푸시 완료
  - `a156890` — 6단계 감사 + 추가 단계(UI 단순화·접근성·오류처리) 본체 수정 (`origin/nightly-audit`, 2026-12-24)
  - `aa628f8` — 빈 리뷰 상태 상단 여백 보정(디자인 최종본)
- `main` 머지: `7565184..a156890` fast-forward → 이어서 `aa628f8` fast-forward 머지·푸시 (모두 `origin/main` 반영)
  - **라이브 배포 기준 `main` 커밋: `aa628f8fcaea5dcfcb042db6eab0efe48c633be8`** (검증 통과한 수정만 머지)
  - 이 `AUDIT_LOG.md`를 최종 갱신하는 문서 전용 커밋이 `aa628f8` 바로 뒤에 `main`·`nightly-audit`에 추가됨(코드 변경 없음 → 라이브 동작 동일)
- 라이브 반영: Vercel `choiyongho-hub` 프로덕션 자동 배포(푸시 트리거), 배포 후 위 라이브 검증 재실행 완료
- 커밋에 비밀값·개인정보·스크린샷 포함 없음(스크린샷은 `/workspace/screenshots/choiyongho-audit/`, `.gitignore` 밖)

---

## 🤖 robots.txt — Google-Extended 허용 (2026-12-26)

- `robots.txt`에 `User-agent: Google-Extended` / `Allow: /` 블록 추가(기존 `User-agent: *`·`Sitemap: https://choiyongho.kr/sitemap.xml` 유지, 용호님 승인 · 다른 코드는 그대로) — 라이브 `https://choiyongho.kr/robots.txt` HTTP 200 · `Google-Extended` 포함 확인.
