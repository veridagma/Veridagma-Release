"""Real Chromium layout smoke test; intentionally does not claim WebCrypto/Worker verification.
Requires Playwright and Chromium. Uses in-memory about:blank content because managed policy blocks local navigation.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
root = Path(__file__).resolve().parents[1]
html = (root / 'verifier-offline.html').read_text(encoding='utf-8')
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium')
    try:
        for viewport in ({'width': 1280, 'height': 1000}, {'width': 390, 'height': 844}):
            page = browser.new_page(viewport=viewport)
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto('about:blank')
            page.set_content(html, wait_until='load')
            facts = page.evaluate('() => ({\n                width: document.documentElement.scrollWidth,\n                innerWidth: window.innerWidth,\n                title: document.title,\n                originalWordmark: !!document.querySelector(\'.brand-word\'),\n                localOnlyCsp: document.querySelector(\'meta[http-equiv="Content-Security-Policy"]\')?.content.includes("connect-src \'none\'") === true,\n                secureContext: isSecureContext,\n                webCrypto: !!crypto.subtle\n            })')
            assert facts['width'] <= facts['innerWidth'], facts
            assert facts['originalWordmark'], facts
            assert facts['localOnlyCsp'], facts
            assert not errors, errors
            print('PASS Chromium DOM/layout', viewport, facts, flush=True)
            page.close()
    finally:
        browser.close()
