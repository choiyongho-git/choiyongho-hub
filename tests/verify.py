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
"""
import os
import sys

from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://localhost:8080"
SHOT_DIR = sys.argv[2] if len(sys.argv) > 2 else "/workspace/screenshots/choiyongho-hub"

EXPECT_LINKS = {
    "place": "https://ganeunjung-cyh.vercel.app",
    "cau": "https://caumajor-pro-cyh.vercel.app",
}
FORBIDDEN = ["010-", "2423-6737", "2005-04-04", "2005.04.04", "철원", "@naver.com", "@gmail.com", "cyh050404"]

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
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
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
    check(m["avatar"].strip() == "CYH", f"아바타 모노그램 = {m['avatar']!r}")
    for word in ["일상에서 필요한 걸 직접 만들고 있어요.", "CYH · BUILD & MAKE", "가는중인곳", "CAU Major Pro", "다음 프로젝트 준비 중", "LIVE", "SOON", "동네만 찍으면 코스·맛집·놀거리 바로 추천", "중앙대 복수전공·전과 학점·재수강·포기 계산기", "곧 추가될 서비스"]:
        check(word in m["text"], f"문구 노출: {word}")
    for bad in FORBIDDEN:
        check(bad not in m["text"], f"개인정보 미노출: {bad!r}")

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
                avatar: pick('.avatar'), card: pick('a.card'), icon: pick('a.card .icon-box'),
                pillLive: pick('.pill--live'), pillSoon: pick('.pill--soon'), tagline: pick('.tagline'), soon: pick('.card--soon')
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
    check(len(cards) == 3, f"카드 3개 (실제 {len(cards)})")
    check(cards[0]["tag"] == "A" and cards[0]["link"] == "place" and cards[0]["href"] == EXPECT_LINKS["place"]
          and cards[0]["target"] == "_blank" and "noopener" in (cards[0]["rel"] or ""),
          f"카드1 가는중인곳 링크 = {cards[0]['href']}")
    check(cards[1]["tag"] == "A" and cards[1]["link"] == "cau" and cards[1]["href"] == EXPECT_LINKS["cau"]
          and cards[1]["target"] == "_blank" and "noopener" in (cards[1]["rel"] or ""),
          f"카드2 CAU Major Pro 링크 = {cards[1]['href']}")
    check(cards[2]["tag"] != "A" and cards[2]["href"] is None, "카드3 준비 중은 비링크")
    check("LIVE" in (cards[0]["pill"] or "") and "LIVE" in (cards[1]["pill"] or "") and "SOON" in (cards[2]["pill"] or ""),
          "상태 pill: LIVE / LIVE / SOON")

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
                avatar: pick('.avatar'), card: pick('a.card'), icon: pick('a.card .icon-box'),
                pillLive: pick('.pill--live'), pillSoon: pick('.pill--soon'), tagline: pick('.tagline'), soon: pick('.card--soon')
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
for f in ["mobile-light.png", "mobile-dark.png", "desktop-light.png", "desktop-dark.png"]:
    path = os.path.join(SHOT_DIR, f)
    if os.path.exists(path):
        print(f"SCREENSHOT {path} ({os.path.getsize(path)} bytes)")
sys.exit(0 if not problems else 1)
