#!/usr/bin/env python3
"""choiyongho.kr 허브 라이브 검증 스크립트.

사용법:
    python3 tests/verify.py https://choiyongho-hub.vercel.app [스크린샷 저장 폴더]

검증 항목:
  - 390×844 모바일 라이트/다크, 1280×800 데스크톱
  - 콘솔 에러 0 / 페이지 에러 0 / 실패한 요청 0
  - 가로 overflow 없음 (documentElement.scrollWidth <= innerWidth)
  - 다크 모드 토글 동작 + 새로고침 후 유지
  - 프로젝트 카드 2개 링크(href, target=_blank), 준비 중 카드 비링크
  - 핵심 문구·모노그램 노출, 개인정보 문자열 미노출
  - 리뷰 섹션(별점·저장·새로고침 유지·삭제·메일 링크) / 관리자 문의(복사·메일 링크)
"""
import os
import re
import sys
import urllib.parse

from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://localhost:8080"
SHOT_DIR = sys.argv[2] if len(sys.argv) > 2 else "/workspace/screenshots/choiyongho-hub"

EXPECT_LINKS = {
    "place": "https://place.choiyongho.kr",
    "cau": "https://cau.choiyongho.kr",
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
    for word in ["가는중인곳", "CAU Major Pro", "LIVE", "동네만 찍으면 코스·맛집·놀거리 바로 추천", "중앙대 복수전공·전과 학점·재수강·포기 계산기"]:
        check(word in m["text"], f"문구 노출: {word}")
    for gone in ["일상에서 필요한 걸 직접 만들고 있어요.", "CYH · BUILD & MAKE", "다음 프로젝트 준비 중", "SOON", "곧 추가될 서비스"]:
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
            bio: !!document.querySelector('.bio'),
            tagline: !!document.querySelector('.tagline'),
            soonCard: !!document.querySelector('.card--soon'),
            foldOpen: (document.getElementById('rvFold') || {}).open,
        })"""
    )
    check(meta["title"] == "최용호 · choiyongho.kr", f"title = {meta['title']!r}")
    for key in ["desc", "og", "tw"]:
        check("일상에서 필요한 걸 직접 만들고 있어요" not in meta[key] and "가는중인곳" in meta[key] and "CAU Major Pro" in meta[key]
              and meta[key].startswith("최용호"), f"메타 {key} 정리 = {meta[key]!r}")
    check("CYH" not in meta["ogTitle"] and "Build" not in meta["ogTitle"] and "최용호" in meta["ogTitle"], f"og:title = {meta['ogTitle']!r}")
    check("CYH" not in meta["twTitle"] and "Build" not in meta["twTitle"] and "최용호" in meta["twTitle"], f"twitter:title = {meta['twTitle']!r}")
    check((not meta["avatar"]) and (not meta["bio"]) and (not meta["tagline"]), "히어로 미니멀: 아바타·바이오·태그라인 제거")
    check(not meta["soonCard"], "SOON 준비 중 카드 제거")
    check(meta["foldOpen"] is False, "리뷰 작성 폼은 기본 접힘")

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
                contactCard: pick('.contact-card'), contactMail: pick('.contact-mail'), copyBtn: pick('#copyEmail')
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
    check(len(cards) == 2, f"사이트 카드 2개 (실제 {len(cards)})")
    check(cards[0]["tag"] == "A" and cards[0]["link"] == "place" and cards[0]["href"] == EXPECT_LINKS["place"]
          and cards[0]["target"] == "_blank" and "noopener" in (cards[0]["rel"] or ""),
          f"카드1 가는중인곳 링크 = {cards[0]['href']}")
    check(cards[1]["tag"] == "A" and cards[1]["link"] == "cau" and cards[1]["href"] == EXPECT_LINKS["cau"]
          and cards[1]["target"] == "_blank" and "noopener" in (cards[1]["rel"] or ""),
          f"카드2 CAU Major Pro 링크 = {cards[1]['href']}")
    check("LIVE" in (cards[0]["pill"] or "") and "LIVE" in (cards[1]["pill"] or ""), "상태 pill: LIVE / LIVE")

    # ── 노출 이메일은 관리자 문의 1개뿐 ─────────────────────
    emails = sorted(set(EMAIL_RE.findall(m["text"])))
    check(emails == [ADMIN_EMAIL], f"노출 이메일 = {ADMIN_EMAIL} 하나뿐 (실제 {emails})")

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
            reviewNote: (document.querySelector('.rv-note') || {}).textContent || '',
            reviewMailHref: (document.getElementById('rvMail') || {}).getAttribute('href') || '',
            maxLen: (document.getElementById('rvText') || {}).getAttribute('maxlength'),
            projectOpts: Array.from(document.querySelectorAll('#rvProject option')).map(o => o.textContent.trim()),
            headings: Array.from(document.querySelectorAll('.section-title')).map(h => h.textContent.trim()),
            footer: (document.querySelector('.footer') || {}).textContent || '',
            starCount: document.querySelectorAll('#rvStars .rv-star').length,
        })"""
    )
    check(contact["email"].strip() == ADMIN_EMAIL, f"관리자 문의 이메일 = {contact['email'].strip()!r}")
    check(contact["mailto"] == "mailto:" + ADMIN_EMAIL, f"관리자 문의 메일 보내기 = {contact['mailto']!r}")
    check(contact["hasCopy"], "관리자 문의 복사 버튼 존재")
    check(contact["headings"] == ["Projects", "Review", "Contact"], f"섹션 제목 = {contact['headings']}")
    check(contact["starCount"] == 5, f"별점 버튼 5개 (실제 {contact['starCount']})")
    check(contact["maxLen"] == "300", f"리뷰 textarea maxlength = {contact['maxLen']}")
    check(contact["projectOpts"] == ["전체", "가는중인곳", "CAU Major Pro"], f"프로젝트 선택지 = {contact['projectOpts']}")
    check("작성한 리뷰는 현재 이 브라우저에 저장돼요" in contact["reviewNote"], "정직 안내 문구 노출")
    check("© 2026 최용호 · choiyongho.kr" in contact["footer"], f"푸터 문구 = {contact['footer'].strip()!r}")
    check(contact["reviewMailHref"].startswith("mailto:" + ADMIN_EMAIL), "리뷰 메일 버튼 mailto 링크")

    # ── 관리자 문의: 복사 버튼 → 토스트 '복사됨' + 클립보드 ──
    page.locator("#copyEmail").scroll_into_view_if_needed()
    page.click("#copyEmail")
    page.wait_for_timeout(250)
    toast = page.evaluate("() => ({text: document.getElementById('toast').textContent, show: document.getElementById('toast').classList.contains('show')})")
    check(toast["show"] and toast["text"] == "복사됨", f"복사 토스트 = {toast}")
    clip = page.evaluate("() => navigator.clipboard.readText().catch(() => '')")
    check(clip == ADMIN_EMAIL, f"클립보드에 이메일 복사됨 ({clip!r})")

    # ── 리뷰: 접힌 폼 펼치기 → 별점 미선택 안내 → 작성 → 저장·평균·목록·메일 본문 ──
    page.locator("#reviewSection").scroll_into_view_if_needed()
    page.click("#rvFold > summary")
    page.wait_for_timeout(200)
    check(page.evaluate("() => document.getElementById('rvFold').open"), "★ 리뷰 남기기 펼침")
    page.locator("#reviewForm").scroll_into_view_if_needed()
    page.click("#rvSubmit")
    page.wait_for_timeout(120)
    err = page.evaluate("() => { const e = document.getElementById('rvError'); return {hidden: e.hidden, text: e.textContent}; }")
    check((not err["hidden"]) and "별점" in err["text"], f"별점 미선택 검증 = {err}")

    page.click("#rvStars .rv-star[data-star='4']")
    page.fill("#rvNick", "테스터")
    page.select_option("#rvProject", label="CAU Major Pro")
    page.fill("#rvText", "계산기가 깔끔해요")
    page.wait_for_timeout(120)
    check(page.inner_text("#rvCount") == str(len("계산기가 깔끔해요")), f"글자 수 카운터 = {page.inner_text('#rvCount')}")
    mail_href = page.get_attribute("#rvMail", "href") or ""
    mail_decoded = urllib.parse.unquote(mail_href)
    check(mail_href.startswith("mailto:" + ADMIN_EMAIL + "?subject="), "리뷰 메일 링크 mailto 형식")
    check("[choiyongho.kr 리뷰]" in mail_decoded and "CAU Major Pro" in mail_decoded and "계산기가 깔끔해요" in mail_decoded,
          f"리뷰 메일 제목·본문 미리 채움: {mail_decoded[:160]}")

    page.click("#rvSubmit")
    page.wait_for_timeout(300)
    rv = page.evaluate(
        """() => {
            const items = Array.from(document.querySelectorAll('#rvList .rv-item'));
            let stored = null;
            try { stored = JSON.parse(localStorage.getItem('choiyongho-reviews-v1')); } catch (e) {}
            return {
                count: items.length,
                texts: items.map(i => i.textContent),
                summaryHidden: document.getElementById('rvSummary').hidden,
                summaryDisplay: getComputedStyle(document.getElementById('rvSummary')).display,
                avg: document.getElementById('rvAvgScore').textContent,
                avgCount: document.getElementById('rvAvgCount').textContent,
                stored: stored,
                textCleared: document.getElementById('rvText').value === '',
                starsOn: document.querySelectorAll('#rvStars .rv-star.on').length,
                toast: document.getElementById('toast').textContent,
            };
        }"""
    )
    check(rv["count"] == 1, f"리뷰 목록 1개 (실제 {rv['count']})")
    one = rv["texts"][0] if rv["texts"] else ""
    check("★★★★☆" in one and "테스터" in one and "CAU Major Pro" in one and "계산기가 깔끔해요" in one and "삭제" in one,
          f"리뷰 항목 내용 = {one!r}")
    check(not rv["summaryHidden"] and rv["summaryDisplay"] == "flex" and rv["avg"] == "4.0" and rv["avgCount"] == "1개", f"평균·개수 = {rv['avg']} / {rv['avgCount']} ({rv['summaryDisplay']})")
    st = rv["stored"]
    check(isinstance(st, list) and len(st) == 1 and st[0].get("rating") == 4 and st[0].get("nick") == "테스터"
          and st[0].get("project") == "CAU Major Pro" and st[0].get("text") == "계산기가 깔끔해요",
          f"localStorage choiyongho-reviews-v1 저장 = {st}")
    check(rv["textCleared"] and rv["starsOn"] == 0, "제출 후 입력 폼 초기화")

    # 두 번째 리뷰 → 최신순 맨 위 · 평균 4.5
    page.wait_for_timeout(60)
    page.click("#rvStars .rv-star[data-star='5']")
    page.fill("#rvText", "두 번째 리뷰")
    page.click("#rvSubmit")
    page.wait_for_timeout(250)
    two = page.evaluate(
        """() => ({
            texts: Array.from(document.querySelectorAll('#rvList .rv-item')).map(i => i.textContent),
            avg: document.getElementById('rvAvgScore').textContent,
            avgCount: document.getElementById('rvAvgCount').textContent,
        })"""
    )
    check(len(two["texts"]) == 2 and "두 번째 리뷰" in two["texts"][0] and "계산기가 깔끔해요" in two["texts"][1],
          "리뷰 최신순 정렬")
    check(two["avg"] == "4.5" and two["avgCount"] == "2개", f"평균 4.5 · 2개 ({two['avg']} / {two['avgCount']})")
    check("익명" in two["texts"][0], "닉네임 미입력 시 기본값 익명")
    page.wait_for_timeout(2300)  # 토스트 사라진 뒤 깨끗한 스크린샷
    page.locator("#rvList").scroll_into_view_if_needed()
    page.screenshot(path=os.path.join(SHOT_DIR, "mobile-review.png"), full_page=True)

    # 새로고침 후 리뷰 유지
    page.reload(wait_until="networkidle")
    page.wait_for_timeout(450)
    persisted = page.evaluate(
        """() => ({
            count: document.querySelectorAll('#rvList .rv-item').length,
            text: (document.getElementById('rvList') || {}).textContent || '',
            avg: document.getElementById('rvAvgScore').textContent,
            avgCount: document.getElementById('rvAvgCount').textContent,
            summaryHidden: document.getElementById('rvSummary').hidden,
        })"""
    )
    check(persisted["count"] == 2 and "계산기가 깔끔해요" in persisted["text"] and "두 번째 리뷰" in persisted["text"],
          "리뷰 새로고침 후 유지")
    check(not persisted["summaryHidden"] and persisted["avg"] == "4.5" and persisted["avgCount"] == "2개",
          f"새로고침 후 평균·개수 = {persisted['avg']} / {persisted['avgCount']}")

    # 삭제: 내 브라우저 리뷰의 삭제 버튼 동작 → 모두 삭제 시 빈 상태 + 저장 비움
    page.locator("#rvList .rv-item-del").first.click()
    page.wait_for_timeout(200)
    after_del = page.evaluate("() => ({n: document.querySelectorAll('#rvList .rv-item').length, stored: JSON.parse(localStorage.getItem('choiyongho-reviews-v1') || '[]').length})")
    check(after_del["n"] == 1 and after_del["stored"] == 1, f"리뷰 1건 삭제 = {after_del}")
    page.locator("#rvList .rv-item-del").first.click()
    page.wait_for_timeout(200)
    after_del2 = page.evaluate(
        """() => ({
            n: document.querySelectorAll('#rvList .rv-item').length,
            stored: JSON.parse(localStorage.getItem('choiyongho-reviews-v1') || '[]').length,
            summaryHidden: document.getElementById('rvSummary').hidden,
            summaryDisplay: getComputedStyle(document.getElementById('rvSummary')).display,
            emptyText: (document.getElementById('rvList') || {}).textContent || '',
        })"""
    )
    check(after_del2["n"] == 0 and after_del2["stored"] == 0 and after_del2["summaryHidden"]
          and after_del2["summaryDisplay"] == "none" and "아직 리뷰가 없어요" in after_del2["emptyText"],
          f"리뷰 전체 삭제 후 빈 상태 = {after_del2}")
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
                contactCard: pick('.contact-card'), contactMail: pick('.contact-mail'), copyBtn: pick('#copyEmail')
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
for f in ["mobile-light.png", "mobile-dark.png", "mobile-review.png", "desktop-light.png", "desktop-dark.png"]:
    path = os.path.join(SHOT_DIR, f)
    if os.path.exists(path):
        print(f"SCREENSHOT {path} ({os.path.getsize(path)} bytes)")
sys.exit(0 if not problems else 1)
