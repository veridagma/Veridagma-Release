"""Real Playwright run of the offline verifier.

Chromium, Firefox and WebKit. Offline contexts, no policy changes.
The mathematical engine is not modified here; this only drives the built HTML.
"""
from pathlib import Path
import json, os, subprocess, sys
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / 'examples'
LANGS = ['en', 'es', 'de', 'fr', 'pt', 'it', 'zh', 'ja']
LOCK = {
    'en': ('OPTIMAL', 'FEASIBLE', 'veridagma-local-result.json', 'Evidence not verified'),
    'es': ('ÓPTIMO', 'FACTIBLE', 'veridagma-resultado-local.json', 'Evidencia no verificada'),
    'de': ('OPTIMAL', 'ZULÄSSIG', 'veridagma-ergebnis-lokal.json', 'Evidenz nicht verifiziert'),
    'fr': ('OPTIMAL', 'RÉALISABLE', 'veridagma-resultat-local.json', 'Preuve non vérifiée'),
    'pt': ('ÓTIMO', 'VIÁVEL', 'veridagma-resultado-local-pt.json', 'Evidência não verificada'),
    'it': ('OTTIMALE', 'AMMISSIBILE', 'veridagma-risultato-locale.json', 'Evidenza non verificata'),
    'zh': ('最优', '可行', 'veridagma-local-result-zh.json', '证据未通过验证'),
    'ja': ('最適', '実行可能', 'veridagma-local-result-ja.json', '証拠は検証されませんでした'),
}

def load_catalog():
    raw = subprocess.check_output([
        'node', '--input-type=module', '-e',
        "import {catalog} from './i18n/messages.mjs';"
        "import {attachEngine} from './i18n/engine.mjs';"
        "attachEngine(catalog);"
        "const pick={};"
        "for (const [k,v] of Object.entries(catalog)) pick[k]={htmlLang:v.htmlLang,title:v.title,downloadName:v.downloadName,run:v.ui.run,foot2:v.ui.foot2,optimal:v.msg.optimal,feasible:v.msg.feasible,sigUnsigned:v.msg.sigUnsigned,ctxNo:v.msg.ctxNo,notVerified:v.msg.notVerified,revoked:(v.engine['Revoked key: ']||'')};"
        "process.stdout.write(JSON.stringify(pick));"
    ], cwd=ROOT)
    data = json.loads(raw)
    for code, (optimal, feasible, name, not_verified) in LOCK.items():
        row = data[code]
        if (row['optimal'], row['feasible'], row['downloadName'], row['notVerified']) != (optimal, feasible, name, not_verified):
            raise SystemExit(f'catalog lock mismatch for {code}: {row}')
        if 'Verify before you execute.' not in row['foot2']:
            raise SystemExit(f'slogan missing in {code}')
    return data

FIXTURE_JS = r"""
import {writeFileSync} from 'node:fs';
import {readFileSync} from 'node:fs';
import {generateKeyPairSync, sign} from 'node:crypto';
import {parse, encode, canonical, digest, hash} from './dist/wire.js';
const dir = process.argv[1];
const key=()=>generateKeyPairSync('ed25519'), owner=key(), issuer=key(), root=key();
const pk=k=>k.publicKey.export({format:'der',type:'spki'}).subarray(-32);
const signObj=(o,k,domain)=>{delete o.signature; o.signature=sign(null, encode(domain+'\0'+canonical(o)), k.privateKey).toString('hex');};
const now=BigInt(Math.floor(Date.now()/1000));
const oid=await hash(pk(owner)), iid=await hash(pk(issuer)), rid=await hash(pk(root));
const o=parse(readFileSync('examples/dual.povp'));
const c=o.certificate, p=c.approval.policy;
o.owner_public_key=pk(owner).toString('hex'); o.issuer_public_key=pk(issuer).toString('hex');
c.issuer_key_id=iid; c.approval.owner_key_id=oid;
p.valid_from=now-120n; p.valid_until=now+1200n; c.issued_at=now-30n; c.expires_at=now+600n;
c.report.request.policy_sha256=await digest(p);
signObj(c.approval, owner, 'VERIDAGMA-POVP-POLICY-V2');
signObj(c, issuer, 'VERIDAGMA-POVP-CERTIFICATE-V2');
const pins={schema:'veridagma-povp-trust-v1', owner_key_id:oid, issuer_key_id:iid, request_sha256:await digest(c.report.request)};
const reg={schema:'veridagma-povp-key-registry-v1', registry_id:'browser-i18n', root_key_id:rid, sequence:2n, issued_at:now-5n, expires_at:now+600n, keys:[{key_id:oid,role:'owner',active_from:now-90n,revoked_at:null},{key_id:iid,role:'issuer',active_from:now-90n,revoked_at:now-5n}].sort((a,b)=>a.key_id.localeCompare(b.key_id))};
const anchor={schema:'veridagma-povp-registry-anchor-v1', registry_id:'browser-i18n', root_public_key:pk(root).toString('hex'), sequence:2n, registry_sha256:''};
signObj(reg, root, 'VERIDAGMA-POVP-KEY-REGISTRY-V1');
anchor.registry_sha256=await digest(reg);
writeFileSync(dir+'/cert.json', canonical(o));
writeFileSync(dir+'/pins.json', canonical(pins));
writeFileSync(dir+'/reg.json', canonical(reg));
writeFileSync(dir+'/anchor.json', canonical(anchor));
"""

def write_revoked(dest: Path):
    dest.mkdir(parents=True, exist_ok=True)
    subprocess.check_call(['node', '--input-type=module', '-e', FIXTURE_JS, str(dest)], cwd=ROOT)

def watch(page):
    errors, remote = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: remote.append(r.url) if r.url.startswith(('http://', 'https://')) else None)
    return errors, remote

def assert_clean(errors, remote, label):
    if errors or remote:
        raise AssertionError(f'{label} errors={errors} remote={remote}')

def run_demo(page, name):
    page.locator('#demo').select_option(name)
    page.locator('#demoRun').click()
    expect(page.locator('#run')).to_be_enabled(timeout=180000)

def spanish_matrix(page, viewport):
    page.goto((ROOT / 'verifier-offline.html').as_uri())
    expect(page.locator('#lang')).to_have_value('es')
    for name in ['dual', 'precision-18', 'packed', 'partition-5000']:
        run_demo(page, name)
        assert page.locator('#state').inner_text() == 'ÓPTIMO', (name, page.locator('#explain').inner_text())
        assert page.locator('#contextStatus').inner_text() == 'No'
        assert page.locator('#technicalStatus').inner_text() == 'VALID_EVIDENCE_UNTRUSTED'
    run_demo(page, 'feasible')
    assert page.locator('#state').inner_text() == 'FACTIBLE'
    assert page.locator('#gap').inner_text() == '1'
    assert page.locator('#sigStatus').inner_text() == 'Sin firma'
    assert page.locator('#technicalStatus').inner_text() == 'VALID_UNSIGNED_REPORT'
    with page.expect_download() as dl:
        page.locator('#download').click()
    assert dl.value.suggested_filename == 'veridagma-resultado-local.json'
    page.locator('#reset').click()
    page.locator('#cert').set_input_files(EX / 'dual.povp')
    page.locator('#trust').set_input_files(EX / 'dual.demo-pins.json')
    page.locator('#historical').check()
    page.locator('#run').click()
    expect(page.locator('#run')).to_be_enabled(timeout=180000)
    assert page.locator('#state').inner_text() == 'ÓPTIMO'
    assert page.locator('#technicalStatus').inner_text() == 'VERIFIED_HISTORICAL'
    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1')
    print('PASS', 'es-matrix', viewport, flush=True)

def language_sweep(page, catalog, revoked: Path):
    page.set_viewport_size({'width': 1280, 'height': 1000})
    page.goto((ROOT / 'verifier-offline.html').as_uri())
    csp = page.locator('meta[http-equiv="Content-Security-Policy"]').get_attribute('content')
    assert "default-src 'none'" in csp and "connect-src 'none'" in csp
    for code in LANGS:
        row = catalog[code]
        page.locator('#lang').select_option(code)
        assert page.locator('#run').inner_text() == row['run'], code
        assert page.evaluate('document.documentElement.lang') == row['htmlLang'], code
        assert 'Verify before you execute.' in page.locator('#foot2').inner_text()
        run_demo(page, 'dual')
        assert page.locator('#state').inner_text() == row['optimal'], code
        assert page.locator('#contextStatus').inner_text() == row['ctxNo'], code
        run_demo(page, 'feasible')
        assert page.locator('#state').inner_text() == row['feasible'], code
        assert page.locator('#gap').inner_text() == '1', code
        assert page.locator('#sigStatus').inner_text() == row['sigUnsigned'], code
        assert page.locator('#technicalStatus').inner_text() == 'VALID_UNSIGNED_REPORT', code
        with page.expect_download() as dl:
            page.locator('#download').click()
        assert dl.value.suggested_filename == row['downloadName'], code
        page.locator('#reset').click()
        page.locator('#cert').set_input_files(EX / 'legacy-v1.povp')
        page.locator('#run').click()
        expect(page.locator('#run')).to_be_enabled(timeout=60000)
        explain = page.locator('#explain').inner_text()
        assert page.locator('#state').inner_text() == row['notVerified'], (code, explain)
        assert 'Unsupported certificate version: use Python for PoVP v1' in explain, explain
        if code != 'en':
            assert ' — Unsupported certificate version: use Python for PoVP v1' in explain, explain
        page.locator('#reset').click()
        page.locator('#mode').select_option('registry')
        page.locator('#cert').set_input_files(revoked / 'cert.json')
        page.locator('#trust').set_input_files(revoked / 'pins.json')
        page.locator('#registry').set_input_files(revoked / 'reg.json')
        page.locator('#anchor').set_input_files(revoked / 'anchor.json')
        page.locator('#run').click()
        expect(page.locator('#run')).to_be_enabled(timeout=60000)
        explain = page.locator('#explain').inner_text()
        assert page.locator('#state').inner_text() == row['notVerified'], (code, explain)
        assert 'Revoked key: issuer' in explain, explain
        if code != 'en':
            prefix = row['revoked'].rstrip()
            assert prefix in explain and ' — Revoked key: issuer' in explain, explain
        page.locator('#reset').click()
        page.locator('#mode').select_option('envelope')
        print('PASS', 'lang', code, flush=True)

def english_file(page):
    page.goto((ROOT / 'verifier-offline-en.html').as_uri())
    expect(page.locator('#lang')).to_have_value('en')
    assert page.evaluate('document.documentElement.lang') == 'en'
    run_demo(page, 'dual')
    assert page.locator('#state').inner_text() == 'OPTIMAL'
    with page.expect_download() as dl:
        page.locator('#download').click()
    assert dl.value.suggested_filename == 'veridagma-local-result.json'
    print('PASS', 'en-file', flush=True)

def main():
    catalog = load_catalog()
    revoked = Path(os.environ.get('REVOKED_DIR', '/tmp/veridagma-revoked'))
    write_revoked(revoked)
    names = [n for n in os.environ.get('BROWSERS', 'chromium,firefox,webkit').split(',') if n]
    with sync_playwright() as p:
        for name in names:
            browser_type = getattr(p, name)
            browser = browser_type.launch(headless=True, env=os.environ.copy())
            print('BROWSER', name, browser.version, flush=True)
            try:
                for viewport in ({'width': 1280, 'height': 1000}, {'width': 390, 'height': 844}):
                    ctx = browser.new_context(offline=True, viewport=viewport, accept_downloads=True)
                    page = ctx.new_page()
                    errors, remote = watch(page)
                    spanish_matrix(page, viewport)
                    assert_clean(errors, remote, f'{name} {viewport}')
                    ctx.close()
                ctx = browser.new_context(offline=True, viewport={'width': 1280, 'height': 1000}, accept_downloads=True)
                page = ctx.new_page()
                errors, remote = watch(page)
                english_file(page)
                language_sweep(page, catalog, revoked)
                assert_clean(errors, remote, name+' sweep')
                ctx.close()
            finally:
                browser.close()
            print('PASS', 'browser', name, flush=True)
    print('PASS browser-i18n', ','.join(names), flush=True)

if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print('FAIL', exc, file=sys.stderr)
        raise
