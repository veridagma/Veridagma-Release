"""Real browser test: run on a computer that permits local file navigation.
Requires Playwright and a Chromium installation. No policy modifications.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import os
root = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    options = {'executable_path': os.environ.get('CHROMIUM', '/usr/bin/chromium')}
    browser = p.chromium.launch(**options)
    for viewport in [{'width': 1280, 'height': 1000}, {'width': 390, 'height': 844}]:
        ctx = browser.new_context(offline=True, viewport=viewport, accept_downloads=True)
        page = ctx.new_page()
        errors = []
        remote = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: remote.append(r.url) if r.url.startswith(('http://', 'https://')) else None)
        page.goto((root / 'verifier-offline.html').as_uri())
        for name, expected in [('dual', 'ÓPTIMO'), ('precision-18', 'ÓPTIMO'), ('packed', 'ÓPTIMO'), ('partition-5000', 'ÓPTIMO'), ('feasible', 'FACTIBLE')]:
            page.locator('#demo').select_option(name)
            page.locator('#demoRun').click()
            expect(page.locator('#run')).to_be_enabled(timeout=95000)
            assert page.locator('#state').inner_text() == expected, (name, page.locator('#explain').inner_text())
            assert page.locator('#contextStatus').inner_text() == 'No'
        assert page.locator('#gap').inner_text() == '1'
        with page.expect_download() as dl:
            page.locator('#download').click()
        assert dl.value.suggested_filename == 'veridagma-resultado-local.json'
        page.locator('#reset').click()
        page.locator('#cert').set_input_files(root / 'examples' / 'dual.povp')
        page.locator('#trust').set_input_files(root / 'examples' / 'dual.demo-pins.json')
        page.locator('#historical').check()
        page.locator('#run').click()
        expect(page.locator('#run')).to_be_enabled(timeout=95000)
        assert page.locator('#technicalStatus').inner_text() == 'VERIFIED_HISTORICAL'
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
        page.locator('#reset').click()
        page.locator('#mode').select_option('report')
        for field in ('policy', 'report'):
            page.locator('#' + field).set_input_files(root.parent / 'studies' / f'stip-{field}.json')
        page.locator('#run').click()
        expect(page.locator('#run')).to_be_enabled(timeout=95000)
        assert page.locator('#technicalStatus').inner_text() == 'VALID_UNSIGNED_REPORT'
        assert page.locator('#state').inner_text() == 'ÓPTIMO'
        assert page.locator('#gap').inner_text() == '0'
        assert page.locator('#contextStatus').inner_text() == 'No'
        page.goto((root.parent / 'studies' / 'gemini' / 'demo.html').as_uri())
        for lang in ('en', 'es'):
            page.locator('#lang').select_option(lang)
            for i, code in enumerate(['PASS', 'BUDGET_RANGE', 'INTENT_MISMATCH', 'BUDGET_RANGE']):
                page.locator('#cases button').nth(i).click()
                expect(page.locator('#result')).to_have_attribute('data-code', code)
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
            page.locator('#cases button').nth(2).click()
            page.locator('#amount').fill('3500')
            expect(page.locator('#result')).to_have_attribute('data-code', 'PASS')
            page.locator('#reset').click()
            expect(page.locator('#result')).to_have_attribute('data-code', 'INTENT_MISMATCH')
        print('PASS Gemini offline EN and ES', viewport, flush=True)
        assert not errors, errors
        assert not remote, remote
        print('PASS browser fixtures and STIP', viewport, flush=True)
        ctx.close()
    browser.close()
