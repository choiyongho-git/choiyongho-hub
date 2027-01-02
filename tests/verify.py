#!/usr/bin/env python3
"""choiyongho.kr 허브 라이브 검증 스크립트.

사용법:
    python3 tests/verify.py https://choiyongho-hub.vercel.app [스크린샷 저장 폴더]

검증 항목:
  - 390×844 모바일 라이트/다크, 1280×800 데스크톱
  - 콘솔 에러 0 / 페이지 에러 0 / 실패한 요청 0
  - 가로 overflow 없음 (documentElement.scrollWidth <= innerWidth)
  - 다크 모드 토글 동작 + 새로고침 후 유지
  - 프로젝트 카드 5개 링크(href, target=_blank), 준비 중 카드 비링크
  - 핵심 문구·모노그램 노출, 개인정보 문자열 미노출
  - 리뷰 섹션(별점·저장·새로고침 유지·삭제·메일 링크) / 관리자 문의(복사·메일 링크)
"""
import os
import re
import sys
import time
import urllib.parse

from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://localhost:8080"
SHOT_DIR = sys.argv[2] if len(sys.argv) > 2 else "/workspace/screenshots/choiyongho-hub"

EXPECT_LINKS = {
    "georeusam": "https://rjfm3.choiyongho.kr",
    "cau": "https://cau.choiyongho.kr",
    "persona": "https://persona.choiyongho.kr",
    "s3": "https://s3.choiyongho.kr",
    "stock": "https://stock.choiyongho.kr",
}
# 공개가 허용된 유일한 이메일은 관리자 문의(cyh050404@naver.com)뿐 — 그 외 연락처·개인정보는 금지
ADMIN_EMAIL = "cyh050404@naver.com"
FORBIDDEN = ["010-", "2423-6737", "2005-04-04", "2005.04.04", "철원", "@gmail.com", "cyh050404@gmail.com"]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

os.makedirs(SHOT_DIR, exist_ok=True)

problems = []
report = []


def check(cond, msg):
    report.append(("PASS" if cond else "FAIL") + " · " + msg)
    if not cond:
        problems.append(msg)


def attach_listeners(page, bucket):
    page.on("console", lambda m: bucket["console"].append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: bucket["pageerror"].append(str(e)))
    page.on("requestfailed", lambda r: bucket["requestfailed"].append(f"{r.method} {r.url} ({r.failure})"))


def audit(page, label):
    metrics = page.evaluate(
        """() => ({
            innerWidth: window.innerWidth,
            scrollWidth: document.documentElement.scrollWidth,
            bodyScrollWidth: document.body.scrollWidth,
            innerHeight: window.innerHeight,
            scrollHeight: document.documentElement.scrollHeight,
            theme: document.documentElement.getAttribute('data-theme') || 'light',
            bg: getComputedStyle(document.body).backgroundColor,
            text: document.body.innerText,
            h1: (document.querySelector('h1') || {}).textContent,
            avatar: (document.querySelector('.avatar') || {}).textContent,
        })"""
    )
    return metrics


with sync_playwright() as p:
    browser = p.chromium.launch()

    # ── 1) 모바일 390×844 ───────────────────────────────
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True,
                              permissions=["clipboard-read", "clipboard-write"])
    bucket = {"console": [], "pageerror": [], "requestfailed": []}
    page = ctx.new_page()
    attach_listeners(page, bucket)
    resp = page.goto(BASE + "/", wait_until="networkidle")
    page.wait_for_timeout(500)
    check(resp is not None and resp.status == 200, f"모바일: HTTP {resp.status if resp else 'no response'}")
    m = audit(page, "mobile-light")

    check(m["scrollWidth"] <= m["innerWidth"] and m["bodyScrollWidth"] <= m["innerWidth"],
          f"모바일 라이트: 가로 overflow 없음 (scrollWidth {m['scrollWidth']} <= {m['innerWidth']})")
    check(m["theme"] == "light", "모바일 라이트: 기본 테마가 light")
    check(m["h1"].strip() == "최용호", f"h1 = {m['h1']!r}")
    for word in ["거르삼", "광고 없이 거른 맛집 3곳", "CAU Major Pro", "LIVE", "중앙대 복수전공·전과 학점·재수강·포기 계산기",
                 "페르소나", "상대에 맞게, 말투 전환",
                 "S3", "Solo · Simple · Select — 혼자 놀기 3가지 랜덤 추천",
                 "주막", "주식 막막할 때 들르는 곳"]:
        check(word in m["text"], f"문구 노출: {word}")
    for gone in ["일상에서 필요한 걸 직접 만들고 있어요.", "CYH · BUILD & MAKE", "다음 프로젝트 준비 중", "SOON", "곧 추가될 서비스",
                 "가는중인곳", "동네만 찍으면 코스·맛집·놀거리 바로 추천", "place.choiyongho.kr",
                 "주식 브리프", "한·미 전 종목 요약 · DART 3년 실적 · 실시간 지표"]:
        check(gone not in m["text"], f"제거된 문구 미노출: {gone!r}")
    for bad in FORBIDDEN:
        check(bad not in m["text"], f"개인정보 미노출: {bad!r}")

    # 히어로 미니멀(이름만) · SOON 카드 제거 · 메타 문구 정리
    meta = page.evaluate(
        """() => ({
            title: document.title,
            desc: (document.querySelector('meta[name="description"]') || {}).content || '',
            og: (document.querySelector('meta[property="og:description"]') || {}).content || '',
            tw: (document.querySelector('meta[name="twitter:description"]') || {}).content || '',
            ogTitle: (document.querySelector('meta[property="og:title"]') || {}).content || '',
            twTitle: (document.querySelector('meta[name="twitter:title"]') || {}).content || '',
            avatar: !!document.querySelector('.avatar'),
            bio: ((document.querySelector('.bio') || {}).textContent || '').trim(),
            tagline: !!document.querySelector('.tagline'),
            soonCard: !!document.querySelector('.card--soon'),
            foldOpen: (document.getElementById('rvFold') || {}).open,
        })"""
    )
    check(meta["title"] == "최용호 · choiyongho.kr", f"title = {meta['title']!r}")
    for key in ["desc", "og", "tw"]:
        check("일상에서 필요한 걸 직접 만들고 있어요" not in meta[key] and "거르삼" in meta[key] and "CAU Major Pro" in meta[key]
              and "페르소나" in meta[key] and "S3" in meta[key] and "주막" in meta[key]
              and "가는중인곳" not in meta[key] and "place.choiyongho.kr" not in meta[key]
              and meta[key].startswith("최용호"), f"메타 {key} 정리 = {meta[key]!r}")
    check("CYH" not in meta["ogTitle"] and "Build" not in meta["ogTitle"] and "최용호" in meta["ogTitle"], f"og:title = {meta['ogTitle']!r}")
    check("CYH" not in meta["twTitle"] and "Build" not in meta["twTitle"] and "최용호" in meta["twTitle"], f"twitter:title = {meta['twTitle']!r}")
    check((not meta["avatar"]) and (not meta["tagline"]), "히어로 미니멀: 아바타·태그라인 없음")
    check(meta["bio"] == "일상의 불편함을 작고 빠른 웹으로 만듭니다.", f"히어로 한 줄 소개 = {meta['bio']!r}")
    bio_pos = page.evaluate("""() => {
        const h = document.querySelector('.hero h1'); const b = document.querySelector('.hero .bio');
        if (!h || !b) return null;
        const rh = h.getBoundingClientRect(), rb = b.getBoundingClientRect();
        return { below: rb.top >= rh.bottom - 1, size: parseFloat(getComputedStyle(b).fontSize), h1: parseFloat(getComputedStyle(h).fontSize),
                 centered: Math.abs(((rh.left + rh.right) / 2) - ((rb.left + rb.right) / 2)) < 4 };
    }""")
    check(bool(bio_pos) and bio_pos["below"] and bio_pos["centered"] and 12 <= bio_pos["size"] < bio_pos["h1"], f"bio 위치·크기 = {bio_pos}")
    check(not meta["soonCard"], "SOON 준비 중 카드 제거")
    check(meta["foldOpen"] is False, "리뷰 작성 폼은 기본 접힘")

    # JSON-LD: 프로젝트 5개(거르삼 · CAU Major Pro · 페르소나 · S3 · 주막)만, 옛 가는중인곳 흔적 0
    ld = page.evaluate("""() => {
        const el = document.querySelector('script[type="application/ld+json"]');
        if (!el) return { ok: false, raw: '', names: [], urls: [] };
        try {
            const j = JSON.parse(el.textContent);
            const list = (j['@graph'] || []).find(x => x['@type'] === 'ItemList') || {};
            const items = list.itemListElement || [];
            return { ok: true, raw: el.textContent, names: items.map(i => (i.item || {}).name), urls: items.map(i => (i.item || {}).url) };
        } catch (e) { return { ok: false, raw: el.textContent, names: [], urls: [] }; }
    }""")
    check(ld["ok"], "JSON-LD 파싱 성공")
    check(ld["names"] == ["거르삼", "CAU Major Pro", "페르소나", "S3", "주막"], f"JSON-LD 프로젝트 이름 = {ld['names']}")
    check(ld["urls"] == [EXPECT_LINKS["georeusam"], EXPECT_LINKS["cau"], EXPECT_LINKS["persona"], EXPECT_LINKS["s3"], EXPECT_LINKS["stock"]], f"JSON-LD 프로젝트 URL = {ld['urls']}")
    check("가는중인곳" not in ld["raw"] and "place.choiyongho.kr" not in ld["raw"], "JSON-LD에 옛 가는중인곳·place 주소 없음")

    # 모노크롬 확인: 배경·카드·아바타·아이콘·글자색 전부 무채색(R=G=B)
    colors = page.evaluate(
        """() => {
            const g = (el, prop) => getComputedStyle(el)[prop];
            const parse = s => (s.match(/\\d+(\\.\\d+)?/g) || []).slice(0, 3).map(Number);
            const pick = sel => {
                const el = document.querySelector(sel);
                if (!el) return null;
                return { bg: g(el, 'backgroundColor'), fg: g(el, 'color'), border: g(el, 'borderTopColor') };
            };
            return {
                body: { bg: g(document.body, 'backgroundColor'), fg: g(document.body, 'color') },
                card: pick('a.card'), icon: pick('a.card .icon-box'), pillLive: pick('.pill--live'),
                reviewCard: pick('.review-card'), reviewFold: pick('.rv-fold > summary'), reviewSubmit: pick('.btn-primary'), reviewStar: pick('.rv-star'),
                contactCard: pick('.contact-card'), contactMail: pick('#contactMail'), copyBtn: pick('#copyEmail')
            };
        }"""
    )
    def is_gray(c):
        if c is None or c.startswith("rgba(0, 0, 0, 0)"):
            return True
        nums = [int(float(x)) for x in c.replace("rgba(", "").replace("rgb(", "").rstrip(")").split(",")[:3]]
        return len(nums) == 3 and nums[0] == nums[1] == nums[2]
    for name, entry in colors.items():
        for prop, val in entry.items():
            check(is_gray(val), f"모노크롬(라이트) {name}.{prop} = {val}")

    # 카드 링크 확인
    cards = page.evaluate(
        """() => Array.from(document.querySelectorAll('.projects .card')).map(c => ({
            tag: c.tagName, link: c.getAttribute('data-link'), href: c.getAttribute('href'),
            target: c.getAttribute('target'), rel: c.getAttribute('rel'),
            title: (c.querySelector('.card-title') || {}).textContent,
            pill: (c.querySelector('.pill') || {}).textContent,
        }))"""
    )
    check(len(cards) == 5, f"사이트 카드 5개 (실제 {len(cards)})")
    check(cards[0]["tag"] == "A" and cards[0]["link"] == "georeusam" and cards[0]["href"] == EXPECT_LINKS["georeusam"]
          and cards[0]["target"] == "_blank" and "noopener" in (cards[0]["rel"] or "")
          and (cards[0]["title"] or "").strip() == "거르삼",
          f"카드1 거르삼 링크 = {cards[0]['href']} ({cards[0]['title']!r})")
    check(cards[1]["tag"] == "A" and cards[1]["link"] == "cau" and cards[1]["href"] == EXPECT_LINKS["cau"]
          and cards[1]["target"] == "_blank" and "noopener" in (cards[1]["rel"] or "")
          and (cards[1]["title"] or "").strip() == "CAU Major Pro",
          f"카드2 CAU Major Pro 링크 = {cards[1]['href']}")
    check(all("LIVE" in (c["pill"] or "") for c in cards), "상태 pill: LIVE / LIVE / LIVE / LIVE / LIVE")
    check(cards[2]["tag"] == "A" and cards[2]["link"] == "persona" and cards[2]["href"] == EXPECT_LINKS["persona"]
          and cards[2]["target"] == "_blank" and "noopener" in (cards[2]["rel"] or "")
          and (cards[2]["title"] or "").strip() == "페르소나",
          f"카드3 페르소나 링크 = {cards[2]['href']} ({cards[2]['title']!r})")
    check(cards[3]["tag"] == "A" and cards[3]["link"] == "s3" and cards[3]["href"] == EXPECT_LINKS["s3"]
          and cards[3]["target"] == "_blank" and "noopener" in (cards[3]["rel"] or "")
          and (cards[3]["title"] or "").strip() == "S3",
          f"카드4 S3 링크 = {cards[3]['href']} ({cards[3]['title']!r})")
    check(cards[4]["tag"] == "A" and cards[4]["link"] == "stock" and cards[4]["href"] == EXPECT_LINKS["stock"]
          and cards[4]["target"] == "_blank" and "noopener" in (cards[4]["rel"] or "")
          and (cards[4]["title"] or "").strip() == "주막",
          f"카드5 주막 링크 = {cards[4]['href']} ({cards[4]['title']!r})")

    # 거르삼 카드 클릭 → 새 창에서 https://rjfm3.choiyongho.kr 열림
    try:
        with ctx.expect_page(timeout=15000) as popup_info:
            page.locator('.projects .card[data-link="georeusam"]').click()
        popup = popup_info.value
        popup.wait_for_load_state("domcontentloaded", timeout=20000)
        popup_url = popup.url
        check(popup_url.startswith(EXPECT_LINKS["georeusam"]), f"거르삼 카드 클릭 → 새 창 {popup_url}")
        popup.close()
    except Exception as e:
        check(False, f"거르삼 카드 클릭 이동 실패: {e}")
    page.bring_to_front()
    page.wait_for_timeout(200)


    # ── 초기 화면·HTML 소스에 이메일 평문 0건 (버튼 클릭 시에만 JS 조합) ──
    emails = sorted(set(EMAIL_RE.findall(m["text"])))
    check(emails == [], f"초기 화면 노출 이메일 0건 (실제 {emails})")
    check(ADMIN_EMAIL not in page.content(), "DOM에 이메일 평문 없음")

    # ── 섹션 순서: Projects → Review → Contact → Footer ──
    pos = page.evaluate(
        """() => {
            const y = sel => { const el = document.querySelector(sel); return el ? el.getBoundingClientRect().top + window.scrollY : null; };
            return { projects: y('#projectsTitle'), review: y('#reviewSection'), contact: y('#contactSection'), footer: y('.footer') };
        }"""
    )
    check(all(pos[k] is not None for k in pos) and pos["projects"] < pos["review"] < pos["contact"] < pos["footer"],
          f"섹션 순서: Projects → Review → Contact → Footer {pos}")

    contact = page.evaluate(
        """() => ({
            email: (document.getElementById('contactEmail') || {}).textContent || '',
            mailto: (document.getElementById('contactMail') || {}).getAttribute('href') || '',
            hasCopy: !!document.getElementById('copyEmail'),
            copyLabel: (document.getElementById('copyEmail') || {}).textContent || '',
            hasMail: !!document.getElementById('contactMail'),
            mailLabel: (document.getElementById('contactMail') || {}).textContent || '',
            reviewNote: (document.querySelector('.rv-note') || {}).textContent || '',
            reviewMailHref: (document.getElementById('rvMail') || {}).getAttribute('href') || '',
            reviewMailTag: (document.getElementById('rvMail') || {}).tagName || '',
            maxLen: (document.getElementById('rvText') || {}).getAttribute('maxlength'),
            projectOpts: Array.from(document.querySelectorAll('#rvProject option')).map(o => o.textContent.trim()),
            headings: Array.from(document.querySelectorAll('.section-title')).map(h => h.textContent.trim()),
            footer: (document.querySelector('.footer') || {}).textContent || '',
            starCount: document.querySelectorAll('#rvStars .rv-star').length,
        })"""
    )
    check(contact["email"].strip() == "", f"관리자 문의 이메일 텍스트 미노출 = {contact['email'].strip()!r}")
    check(contact["mailto"] == "", f"관리자 문의 메일 버튼 href 평문 없음 = {contact['mailto']!r}")
    check(contact["hasCopy"] and contact["copyLabel"].strip() == "이메일 복사", f"관리자 문의 이메일 복사 버튼 = {contact['copyLabel']!r}")
    check(contact["hasMail"] and contact["mailLabel"].strip() == "메일 보내기", f"관리자 문의 메일 보내기 버튼 = {contact['mailLabel']!r}")
    check(contact["headings"] == ["프로젝트", "리뷰", "연락처"], f"섹션 제목 = {contact['headings']}")
    check(contact["starCount"] == 5, f"별점 버튼 5개 (실제 {contact['starCount']})")
    check(contact["maxLen"] == "300", f"리뷰 textarea maxlength = {contact['maxLen']}")
    check(contact["projectOpts"] == ["전체", "거르삼", "CAU Major Pro", "페르소나", "S3", "주막"], f"프로젝트 선택지 = {contact['projectOpts']}")
    check(f"© {time.strftime('%Y')} 최용호 · choiyongho.kr" in contact["footer"], f"푸터 문구 = {contact['footer'].strip()!r}")
    check(contact["reviewMailHref"] == "" and contact["reviewMailTag"] == "BUTTON", "리뷰 메일 버튼은 클릭 시에만 mailto 조합(href 평문 없음)")

    # ── 관리자 문의: 복사 버튼 → 토스트 '복사했어요' + 클립보드 ──
    page.locator("#copyEmail").scroll_into_view_if_needed()
    page.click("#copyEmail")
    page.wait_for_timeout(250)
    toast = page.evaluate("() => ({text: document.getElementById('toast').textContent, show: document.getElementById('toast').classList.contains('show')})")
    check(toast["show"] and toast["text"] == "복사했어요", f"복사 토스트 = {toast}")
    clip = page.evaluate("() => navigator.clipboard.readText().catch(() => '')")
    check(clip == ADMIN_EMAIL, f"클립보드에 이메일 복사됨 ({clip!r})")

    # ── 리뷰: 공용 DB(Upstash Redis) 모드 확인 ──
    api_before = page.evaluate("() => fetch('/api/reviews', {cache:'no-store'}).then(r => r.json())")
    review_mode = (api_before or {}).get("mode")
    check(bool(api_before.get("ok")), f"GET /api/reviews ok (mode={review_mode})")
    check(review_mode in ("shared", "local"), f"GET /api/reviews mode = {review_mode}")
    before_reviews = api_before.get("reviews") or []
    check(all(("deleteToken" not in r and "ipHash" not in r) for r in before_reviews), "GET 응답 리뷰에 deleteToken·ipHash 없음")
    check(all(set(r.keys()) == {"id", "rating", "nickname", "project", "text", "createdAt"} for r in before_reviews),
          "GET 응답 필드 = id, rating, nickname, project, text, createdAt")
    expected_note = "작성한 리뷰는 모든 방문자에게 함께 보여요" if review_mode == "shared" else "작성한 리뷰는 현재 이 브라우저에 저장돼요"
    check(expected_note in contact["reviewNote"], f"안내 문구({review_mode}) = {contact['reviewNote']!r}")

    # ── 리뷰: 접힌 폼 펼치기 → 별점 미선택 안내 → 작성 → 공용 목록·평균·메일 본문 ──
    created_ids = []
    review_text = "E2E 공유 리뷰 검증 " + str(int(time.time() * 1000))
    try:
        page.locator("#reviewSection").scroll_into_view_if_needed()
        page.click("#rvFold > summary")
        page.wait_for_timeout(300)
        check(page.evaluate("() => document.getElementById('rvFold').open"), "★ 리뷰 남기기 펼침")
        page.locator("#reviewForm").scroll_into_view_if_needed()
        page.click("#rvSubmit")
        page.wait_for_timeout(120)
        err = page.evaluate("() => { const e = document.getElementById('rvError'); return {hidden: e.hidden, text: e.textContent}; }")
        check((not err["hidden"]) and "별점" in err["text"], f"별점 미선택 검증 = {err}")

        page.click("#rvStars .rv-star[data-star='4']")
        page.fill("#rvNick", "테스터")
        page.select_option("#rvProject", label="거르삼")
        page.fill("#rvText", review_text)
        page.wait_for_timeout(120)
        check(page.inner_text("#rvCount") == str(len(review_text)), f"글자 수 카운터 = {page.inner_text('#rvCount')}")
        mail_href = page.get_attribute("#rvMail", "href") or ""
        check(mail_href == "" and page.evaluate("() => document.getElementById('rvMail').tagName") == "BUTTON", "리뷰 메일 버튼은 클릭 시에만 mailto 조합(href 평문 없음)")
        check(ADMIN_EMAIL not in page.content(), "리뷰 폼 DOM에 이메일 평문 없음")

        page.click("#rvSubmit")
        page.wait_for_function(
            "txt => Array.from(document.querySelectorAll('#rvList .rv-item')).some(i => i.textContent.includes(txt))",
            arg=review_text, timeout=8000)
        page.wait_for_timeout(150)
        rv = page.evaluate(
            """() => {
                const items = Array.from(document.querySelectorAll('#rvList .rv-item'));
                let tokens = {};
                try { tokens = JSON.parse(localStorage.getItem('choiyongho-review-tokens-v1') || '{}'); } catch (e) {}
                return {
                    count: items.length,
                    items: items.map(i => ({ id: i.getAttribute('data-id'), text: i.textContent })),
                    summaryHidden: document.getElementById('rvSummary').hidden,
                    summaryDisplay: getComputedStyle(document.getElementById('rvSummary')).display,
                    avg: document.getElementById('rvAvgScore').textContent,
                    avgCount: document.getElementById('rvAvgCount').textContent,
                    listText: document.getElementById('rvList').textContent,
                    tokenKeys: Object.keys(tokens),
                    tokenLen: Object.values(tokens).map(v => String(v).length),
                    delCount: document.querySelectorAll('#rvList .rv-item-del').length,
                    textCleared: document.getElementById('rvText').value === '',
                    starsOn: document.querySelectorAll('#rvStars .rv-star.on').length,
                    toast: document.getElementById('toast').textContent,
                };
            }"""
        )
        new_item = next((i for i in rv["items"] if review_text in i["text"]), None)
        check(new_item is not None, "방금 남긴 리뷰가 목록에 보임")
        if new_item:
            created_ids.append(new_item["id"])
        one = new_item["text"] if new_item else ""
        check("★★★★☆" in one and "테스터" in one and "거르삼" in one and review_text in one and "삭제" in one,
              f"리뷰 항목 내용 = {one!r}")
        expected_count = len(before_reviews) + 1
        check(rv["count"] == expected_count, f"리뷰 목록 {expected_count}개 (실제 {rv['count']})")
        all_ratings = [r["rating"] for r in before_reviews] + [4]
        expected_avg = f"{sum(all_ratings) / len(all_ratings):.1f}"
        if expected_count >= 3:
            check(not rv["summaryHidden"] and rv["summaryDisplay"] == "flex" and rv["avg"] == expected_avg and rv["avgCount"] == f"{expected_count}개",
                  f"평균·개수 = {rv['avg']} / {rv['avgCount']} (기대 {expected_avg} / {expected_count}개)")
        else:
            check(rv["summaryHidden"] and rv["summaryDisplay"] == "none" and rv["avg"] == "" and rv["avgCount"] == ""
                  and "소중한 피드백을 기다리고 있어요." in rv["listText"],
                  f"리뷰 {expected_count}개(<3): 평균·개수 숨김 + 안내 문구")
        if review_mode == "shared":
            check(rv["tokenKeys"] == [new_item["id"]] and all(n >= 32 for n in rv["tokenLen"]),
                  "내 리뷰 deleteToken 이 localStorage(choiyongho-review-tokens-v1)에 저장됨(값 비노출)")
            # 삭제 버튼은 이 브라우저에서 남긴 리뷰(deleteToken 이 있는 리뷰)에만 — 다른 방문자가 남긴 기존 리뷰에는 없음
            check(rv["delCount"] == len(rv["tokenKeys"]) and new_item is not None and new_item["id"] in rv["tokenKeys"],
                  f"삭제 버튼은 이 브라우저가 남긴 리뷰에만 표시 ({rv['delCount']}/{rv['count']}, 토큰 {len(rv['tokenKeys'])}개)")
            api_after = page.evaluate("() => fetch('/api/reviews', {cache:'no-store'}).then(r => r.json())")
            check(any(r["id"] == new_item["id"] and r["text"] == review_text and r["rating"] == 4 and r["nickname"] == "테스터" and r["project"] == "거르삼" for r in api_after["reviews"]),
                  "공용 DB에 새 리뷰 저장 확인(공개 필드)")
            check(all("deleteToken" not in r and "ipHash" not in r for r in api_after["reviews"]), "공용 GET 응답에 비밀값 없음")
            check(rv["textCleared"] and rv["starsOn"] == 0, "제출 후 입력 폼 초기화")
        page.wait_for_timeout(2300)  # 토스트 사라진 뒤 깨끗한 스크린샷
        page.locator("#rvList").scroll_into_view_if_needed()
        page.screenshot(path=os.path.join(SHOT_DIR, "mobile-review.png"), full_page=True)

        # 새로고침 후 리뷰 유지 (공용 DB에서 다시 로드)
        page.reload(wait_until="networkidle")
        page.wait_for_timeout(500)
        if review_mode == "shared":
            page.wait_for_function(
                "txt => Array.from(document.querySelectorAll('#rvList .rv-item')).some(i => i.textContent.includes(txt))",
                arg=review_text, timeout=8000)
        persisted = page.evaluate(
            """() => ({
                count: document.querySelectorAll('#rvList .rv-item').length,
                text: (document.getElementById('rvList') || {}).textContent || '',
                avg: document.getElementById('rvAvgScore').textContent,
                avgCount: document.getElementById('rvAvgCount').textContent,
                summaryHidden: document.getElementById('rvSummary').hidden,
            })"""
        )
        check(persisted["count"] == expected_count and review_text in persisted["text"], "리뷰 새로고침 후 유지")
        if expected_count >= 3:
            check(not persisted["summaryHidden"] and persisted["avg"] == expected_avg and persisted["avgCount"] == f"{expected_count}개",
                  f"새로고침 후 평균·개수 = {persisted['avg']} / {persisted['avgCount']}")
        else:
            check(persisted["summaryHidden"] and "소중한 피드백을 기다리고 있어요." in persisted["text"],
                  f"새로고침 후 {expected_count}개(<3): 평균·개수 숨김 + 안내 문구")

        # 다른 방문자(빈 localStorage) 컨텍스트 B에서도 보이고 '삭제' 버튼은 없어야 함
        ctx_b = None
        page_b = None
        if review_mode == "shared":
            ctx_b = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
            page_b = ctx_b.new_page()
            page_b.goto(BASE + "/", wait_until="networkidle")
            page_b.wait_for_function(
                "txt => Array.from(document.querySelectorAll('#rvList .rv-item')).some(i => i.textContent.includes(txt))",
                arg=review_text, timeout=8000)
            seen_b = page_b.evaluate(
                """() => ({
                    count: document.querySelectorAll('#rvList .rv-item').length,
                    text: (document.getElementById('rvList') || {}).textContent || '',
                    delCount: document.querySelectorAll('#rvList .rv-item-del').length,
                    tokenKeys: (() => { try { return Object.keys(JSON.parse(localStorage.getItem('choiyongho-review-tokens-v1') || '{}')); } catch (e) { return []; } })(),
                })"""
            )
            check(review_text in seen_b["text"], "교차 브라우저: Context B(빈 localStorage)에 Context A의 리뷰가 보임")
            check(seen_b["delCount"] == 0, f"교차 브라우저: Context B에는 삭제 버튼 없음 (실제 {seen_b['delCount']})")
            check(seen_b["tokenKeys"] == [], "교차 브라우저: Context B localStorage에 deleteToken 없음")
            page_b.locator("#rvList").scroll_into_view_if_needed()
            page_b.screenshot(path=os.path.join(SHOT_DIR, "shared-review-contextB.png"), full_page=True)

        # 삭제: 내 리뷰의 삭제 버튼 → 공용 DB에서 제거 → Context B에서도 사라짐
        if new_item:
            page.locator("#rvList .rv-item[data-id='" + new_item["id"] + "'] .rv-item-del").click()
        page.wait_for_timeout(600)
        after_del = page.evaluate(
            """() => ({
                count: document.querySelectorAll('#rvList .rv-item').length,
                text: (document.getElementById('rvList') || {}).textContent || '',
                tokenKeys: (() => { try { return Object.keys(JSON.parse(localStorage.getItem('choiyongho-review-tokens-v1') || '{}')); } catch (e) { return []; } })(),
                summaryHidden: document.getElementById('rvSummary').hidden,
            })"""
        )
        if review_mode == "shared":
            check(after_del["count"] == len(before_reviews) and review_text not in after_del["text"], f"리뷰 삭제 = {after_del['count']}개 남음")
            check(after_del["tokenKeys"] == [], "삭제 후 localStorage 토큰 정리")
            api_end = page.evaluate("() => fetch('/api/reviews', {cache:'no-store'}).then(r => r.json())")
            check(not any(r["id"] == new_item["id"] for r in api_end["reviews"]), "공용 DB에서 삭제 확인")
            if len(before_reviews) < 3:
                check(after_del["summaryHidden"] and "소중한 피드백을 기다리고 있어요." in after_del["text"] and "0.0" not in after_del["text"],
                      f"삭제 후 {len(before_reviews)}개(<3): 평균·개수 숨김 + 안내 문구")
            if page_b is not None:
                page_b.reload(wait_until="networkidle")
                page_b.wait_for_timeout(500)
                gone_b = page_b.evaluate("() => (document.getElementById('rvList') || {}).textContent || ''")
                check(review_text not in gone_b, "교차 브라우저: Context B에서도 삭제된 리뷰 사라짐")
            if ctx_b is not None:
                ctx_b.close()
            created_ids = []
    finally:
        # 실패로 중단돼도 만든 테스트 리뷰는 공용 DB에서 반드시 지운다 (가짜 리뷰 0개 유지)
        if created_ids:
            try:
                tokens = page.evaluate("() => { try { return JSON.parse(localStorage.getItem('choiyongho-review-tokens-v1') || '{}'); } catch (e) { return {}; } }")
                for rid in created_ids:
                    tok = tokens.get(rid) if isinstance(tokens, dict) else None
                    if tok:
                        page.evaluate("([id, t]) => fetch('/api/reviews?id=' + encodeURIComponent(id), { method: 'DELETE', headers: { 'X-Delete-Token': t } }).then(r => r.status)", [rid, tok])
            except Exception:
                pass
        try:
            cleanup = page.evaluate("() => fetch('/api/reviews', {cache:'no-store'}).then(r => r.json())")
            leftover = [r["id"] for r in (cleanup.get("reviews") or []) if r.get("text") == review_text]
            check(not leftover, f"정리 후 가짜 리뷰 0개 (남은 것 {leftover})")
        except Exception:
            pass

    page.wait_for_timeout(2300)  # 삭제 토스트 사라진 뒤 스크린샷
    if page.evaluate("() => document.getElementById('rvFold').open"):
        page.click("#rvFold > summary")
        page.wait_for_timeout(250)

    light_bg = m["bg"]
    page.screenshot(path=os.path.join(SHOT_DIR, "mobile-light.png"), full_page=True)
    report.append(f"INFO · 모바일 라이트 배경 {light_bg}, 페이지 높이 {m['scrollHeight']}px")

    # ── 2) 다크 모드 토글 ───────────────────────────────
    page.click("#themeToggle")
    page.wait_for_timeout(450)
    page.mouse.move(2, 420)
    page.evaluate("document.activeElement && document.activeElement.blur && document.activeElement.blur()")
    page.wait_for_timeout(120)
    d = audit(page, "mobile-dark")
    check(d["theme"] == "dark", "다크 토글: data-theme=dark")
    check(d["bg"] != light_bg, f"다크 토글: 배경색 변경 ({light_bg} → {d['bg']})")
    check(page.get_attribute("#themeToggle", "aria-pressed") == "true", "다크 토글: aria-pressed=true")
    check(d["scrollWidth"] <= d["innerWidth"], f"모바일 다크: 가로 overflow 없음 ({d['scrollWidth']} <= {d['innerWidth']})")
    dark_colors = page.evaluate(
        """() => {
            const g = (el, prop) => getComputedStyle(el)[prop];
            const pick = sel => {
                const el = document.querySelector(sel);
                if (!el) return null;
                return { bg: g(el, 'backgroundColor'), fg: g(el, 'color'), border: g(el, 'borderTopColor') };
            };
            return {
                body: { bg: g(document.body, 'backgroundColor'), fg: g(document.body, 'color') },
                card: pick('a.card'), icon: pick('a.card .icon-box'), pillLive: pick('.pill--live'),
                reviewCard: pick('.review-card'), reviewFold: pick('.rv-fold > summary'), reviewSubmit: pick('.btn-primary'), reviewStar: pick('.rv-star'),
                contactCard: pick('.contact-card'), contactMail: pick('#contactMail'), copyBtn: pick('#copyEmail')
            };
        }"""
    )
    for name, entry in dark_colors.items():
        for prop, val in entry.items():
            check(is_gray(val), f"모노크롬(다크) {name}.{prop} = {val}")
    check(light_bg == "rgb(255, 255, 255)", f"라이트 배경 = #FFFFFF ({light_bg})")
    check(d["bg"] == "rgb(10, 10, 10)", f"다크 배경 = #0A0A0A ({d['bg']})")
    page.screenshot(path=os.path.join(SHOT_DIR, "mobile-dark.png"), full_page=True)

    # 새로고침 후 유지
    page.reload(wait_until="networkidle")
    page.wait_for_timeout(400)
    after = audit(page, "mobile-dark-reload")
    check(after["theme"] == "dark" and after["bg"] == d["bg"], "다크 모드 새로고침 후 유지")
    # localStorage 저장 확인 대신 화면 상태로만 검증

    # 다시 라이트로 복원
    page.click("#themeToggle")
    page.wait_for_timeout(300)
    check(audit(page, "mobile-light-restore")["theme"] == "light", "라이트 모드로 다시 전환")

    check(not bucket["console"], f"모바일 콘솔 에러 0 (실제 {len(bucket['console'])}: {bucket['console'][:3]})")
    check(not bucket["pageerror"], f"모바일 페이지 에러 0 ({bucket['pageerror'][:3]})")
    check(not bucket["requestfailed"], f"모바일 실패 요청 0 ({bucket['requestfailed'][:3]})")
    ctx.close()

    # ── 3) 데스크톱 1280×800 ───────────────────────────
    ctx2 = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1)
    bucket2 = {"console": [], "pageerror": [], "requestfailed": []}
    page2 = ctx2.new_page()
    attach_listeners(page2, bucket2)
    resp2 = page2.goto(BASE + "/", wait_until="networkidle")
    page2.wait_for_timeout(500)
    check(resp2 is not None and resp2.status == 200, f"데스크톱: HTTP {resp2.status if resp2 else 'no response'}")
    x = audit(page2, "desktop")
    check(x["scrollWidth"] <= x["innerWidth"] and x["bodyScrollWidth"] <= x["innerWidth"],
          f"데스크톱: 가로 overflow 없음 ({x['scrollWidth']} <= {x['innerWidth']})")
    check(x["theme"] == "light", "데스크톱: 기본 테마 light")
    page2.screenshot(path=os.path.join(SHOT_DIR, "desktop-light.png"), full_page=True)
    page2.click("#themeToggle")
    page2.wait_for_timeout(450)
    page2.mouse.move(2, 400)
    page2.evaluate("document.activeElement && document.activeElement.blur && document.activeElement.blur()")
    page2.wait_for_timeout(120)
    xd = audit(page2, "desktop-dark")
    check(xd["theme"] == "dark" and xd["scrollWidth"] <= xd["innerWidth"], "데스크톱 다크: 테마 전환 + overflow 없음")
    page2.screenshot(path=os.path.join(SHOT_DIR, "desktop-dark.png"), full_page=True)
    check(not bucket2["console"], f"데스크톱 콘솔 에러 0 (실제 {len(bucket2['console'])})")
    check(not bucket2["pageerror"], f"데스크톱 페이지 에러 0 ({bucket2['pageerror'][:3]})")
    check(not bucket2["requestfailed"], f"데스크톱 실패 요청 0 ({bucket2['requestfailed'][:3]})")
    ctx2.close()

    browser.close()

print(f"=== choiyongho-hub verify: {BASE} ===")
for line in report:
    print(line)
print("---")
print("RESULT:", "ALL PASS" if not problems else f"FAIL ({len(problems)})")
for f in ["mobile-light.png", "mobile-dark.png", "mobile-review.png", "shared-review-contextB.png", "desktop-light.png", "desktop-dark.png"]:
    path = os.path.join(SHOT_DIR, f)
    if os.path.exists(path):
        print(f"SCREENSHOT {path} ({os.path.getsize(path)} bytes)")
sys.exit(0 if not problems else 1)
