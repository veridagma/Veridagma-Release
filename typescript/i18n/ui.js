// Offline verifier UI. Strings come from the embedded catalog. The worker and
// verifier stay language-neutral; this file only presents their results.
let lang = defaultLang;
let active = null,
  last = null,
  banner = {
    title: 'idle',
    explain: 'idleExplain',
    kind: ''
  };
const state = $('state');
function L() {
  return catalog[lang];
}
function setText(id, value) {
  const el = $(id);
  if (el && value != null) el.textContent = value;
}
function labelOptions(id, map) {
  const el = $(id);
  const opts = el && el.options;
  if (!opts || !map) return;
  for (const opt of opts) if (Object.prototype.hasOwnProperty.call(map, opt.value)) opt.textContent = map[opt.value];
}
function engineText(message) {
  const d = L();
  if (!message) return d.msg.rejectedInput;
  const table = d.engine || {};
  if (Object.prototype.hasOwnProperty.call(table, message)) {
    const localized = table[message];
    return !localized || localized === message ? message : localized + ' — ' + message;
  }
  const prefixes = Object.keys(table).filter(k => k.endsWith(': ') || k.endsWith(' ')).sort((a, b) => b.length - a.length);
  for (const k of prefixes) if (message.startsWith(k)) {
    const localized = table[k] + message.slice(k.length);
    return localized === message ? message : localized + ' — ' + message;
  }
  return message;
}
function paintBanner() {
  const d = L();
  if (banner.math) state.textContent = banner.math === 'OPTIMAL' ? d.msg.optimal : banner.math === 'FEASIBLE' ? d.msg.feasible : d.msg.rejectedProposal;else state.textContent = d.msg[banner.title] || '';
  state.dataset.result = banner.kind || '';
  let explain = '';
  if (banner.engine != null) explain = engineText(banner.engine);else if (banner.explainRaw != null) explain = banner.explainRaw;else explain = d.msg[banner.explain] || '';
  if (banner.demo) explain = d.msg.demoPrefix + explain;
  $('explain').textContent = explain;
}
function show(spec) {
  banner = spec;
  paintBanner();
}
function setBusy(b) {
  $('resultPanel').setAttribute('aria-busy', String(b));
  for (const id of ['run', 'demoRun', 'mode', 'cert', 'trust', 'registry', 'anchor', 'policy', 'report', 'historical', 'demo']) $(id).disabled = b;
  $('cancel').disabled = !b;
}
function clearResult() {
  last = null;
  $('details').hidden = true;
  $('raw').hidden = true;
  $('raw').open = false;
  $('result').textContent = '';
  $('exportActions').hidden = true;
  $('downloadHint').hidden = true;
}
function finish(job) {
  if (active !== job) return false;
  active = null;
  if (job.worker) job.worker.terminate();
  if (job.url) URL.revokeObjectURL(job.url);
  clearTimeout(job.timer);
  setBusy(false);
  return true;
}
function stop(title, explain) {
  if (active) finish(active);
  clearResult();
  show({
    title,
    explain,
    kind: 'warn'
  });
}
function modeChanged() {
  const m = $('mode').value;
  $('certFields').hidden = m === 'report';
  $('reportFields').hidden = m !== 'report';
  $('registryFields').hidden = m !== 'registry';
  $('historyFields').hidden = m === 'registry';
}
// Fixed grouping dot. Exact integers stay unambiguous and identical in every language.
function format(v) {
  if (v === null || v === undefined) return '—';
  return String(v).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
}
function fact(id, text, cls = '') {
  $(id).textContent = text;
  $(id).className = cls;
}
function display(r, job) {
  if (!job.keep) last = {
    schema: 'veridagma-local-verification-result-v1',
    signed: false,
    verifier: 'TypeScript 0.6-alpha (DoS resource profile)',
    source: job.demo ? 'demo' : 'user-file',
    checked_at: new Date().toISOString(),
    result: r
  };
  $('result').textContent = JSON.stringify(last, null, 2);
  $('raw').hidden = false;
  $('exportActions').hidden = false;
  $('downloadHint').hidden = false;
  const d = L().msg;
  const s = r.summary;
  const math = s.status === 'OPTIMAL' ? d.optimal : s.status === 'FEASIBLE' ? d.feasible : d.rejectedProposal;
  const explanations = {
    VERIFIED_CURRENT_REGISTRY: 'exRegistry',
    VERIFIED_CURRENT: 'exCurrent',
    VERIFIED_HISTORICAL: 'exHistorical',
    VALID_EVIDENCE_UNTRUSTED: 'exUntrusted',
    VALID_UNSIGNED_REPORT: 'exUnsigned'
  };
  show({
    kind: s.status === 'REJECTED' ? 'bad' : s.status === 'OPTIMAL' && r.context_verified && r.registry_checked ? 'ok' : 'warn',
    math: s.status,
    explain: explanations[r.status] || 'evidenceChecked',
    demo: !!job.demo
  });
  $('value').textContent = format(s.value);
  $('upper').textContent = format(s.upper_bound);
  $('gap').textContent = format(s.gap);
  $('violations').textContent = format(s.violations.length);
  fact('mathStatus', math, s.status === 'OPTIMAL' ? 'good' : s.status === 'FEASIBLE' ? 'warn' : 'bad');
  fact('sigStatus', r.signatures_verified ? d.sigValid : d.sigUnsigned, r.signatures_verified ? 'good' : 'warn');
  fact('pinStatus', r.external_pins_matched ? d.pinMatch : d.pinUnchecked, r.external_pins_matched ? 'good' : 'warn');
  fact('timeStatus', r.status === 'VALID_UNSIGNED_REPORT' ? d.timeNA : r.historical_mode ? d.timeHistorical : r.time_window_current ? d.timeCurrent : d.timeNotEstablished, r.context_verified ? 'good' : 'warn');
  fact('contextStatus', r.context_verified ? r.registry_checked ? d.ctxRegistry : d.ctxNoRevocation : d.ctxNo, r.context_verified && r.registry_checked ? 'good' : 'warn');
  fact('eligible', s.eligible ? d.eligibleYes : d.eligibleNo, s.eligible ? '' : 'warn');
  fact('technicalStatus', r.status);
  $('details').hidden = false;
}
async function files(ids) {
  const chosen = {};
  let total = 0;
  for (const id of ids) {
    const f = $(id).files[0];
    if (!f) throw Error('needFile');
    if (f.size > MAX) throw Error('limitFile');
    total += f.size;
    if (total > MAX_TOTAL) throw Error('limitTotal');
    chosen[id] = f;
  }
  const out = {};
  for (const id of ids) out[id] = new Uint8Array(await chosen[id].arrayBuffer());
  return out;
}
function decode(b64) {
  return Uint8Array.from(atob(b64), c => c.charCodeAt(0));
}
async function request(demo) {
  if (demo) {
    const s = samples[$('demo').value];
    if (!s) throw Error('exampleMissing');
    const d = s.mode === 'report' ? {
      mode: 'report',
      policy: decode(s.policy),
      report: decode(s.report)
    } : {
      mode: 'envelope',
      envelope: decode(s.envelope),
      historical: true
    };
    const total = Object.values(d).filter(x => x instanceof Uint8Array).reduce((n, x) => n + x.length, 0);
    if (total > MAX_TOTAL) throw Error('limitTotal');
    return d;
  }
  const mode = $('mode').value;
  if (mode === 'report') {
    const f = await files(['policy', 'report']);
    return {
      mode,
      policy: f.policy,
      report: f.report
    };
  }
  if (mode === 'registry') {
    const f = await files(['cert', 'trust', 'registry', 'anchor']);
    return {
      mode,
      envelope: f.cert,
      trust: f.trust,
      registry: f.registry,
      anchor: f.anchor
    };
  }
  const ids = ['cert'];
  if ($('trust').files[0]) ids.push('trust');
  const f = await files(ids);
  return {
    mode,
    envelope: f.cert,
    trust: f.trust,
    historical: $('historical').checked
  };
}
function knownExplain(error) {
  const key = error && error.message;
  if (key && Object.prototype.hasOwnProperty.call(L().msg, key)) return key;
  return null;
}
async function run(demo = false) {
  if (active) return;
  clearResult();
  const job = {
    demo
  };
  active = job;
  setBusy(true);
  show({
    title: 'preparing',
    explain: 'preparingExplain',
    kind: ''
  });
  job.timer = setTimeout(() => {
    if (active === job) stop('timedOut', 'timedOutExplain');
  }, TIMEOUT);
  try {
    const d = await request(demo);
    if (active !== job) return;
    if (!globalThis.crypto?.subtle || !globalThis.Worker || typeof BigInt !== 'function') throw Error('browserApi');
    job.url = URL.createObjectURL(new Blob([workerSource], {
      type: 'text/javascript'
    }));
    job.worker = new Worker(job.url);
    show({
      title: 'verifying',
      explain: 'verifyingExplain',
      kind: ''
    });
    job.worker.onmessage = e => {
      if (active !== job) return;
      try {
        const r = JSON.parse(e.data.text);
        if (!e.data.ok) {
          show({
            title: 'notVerified',
            engine: r.error || '',
            kind: 'bad'
          });
          $('result').textContent = e.data.text;
          $('raw').hidden = false;
        } else display(r, job);
      } catch (err) {
        clearResult();
        show({
          title: 'interpret',
          explainRaw: String(err),
          kind: 'bad'
        });
      } finally {
        finish(job);
      }
    };
    job.worker.onerror = () => {
      if (!finish(job)) return;
      clearResult();
      show({
        title: 'couldNotComplete',
        explain: 'envError',
        kind: 'warn'
      });
    };
    job.worker.postMessage(d, Object.values(d).filter(v => v instanceof Uint8Array).map(v => v.buffer));
  } catch (e) {
    if (!finish(job)) return;
    clearResult();
    const key = knownExplain(e);
    if (key) show({
      title: 'couldNotStart',
      explain: key,
      kind: 'warn'
    });else show({
      title: 'couldNotStart',
      explainRaw: e && e.message || String(e),
      kind: 'warn'
    });
  }
}
function remember(code) {
  try {
    if (typeof location === 'undefined' || !location) return;
    const base = location.pathname + location.search;
    if (typeof history !== 'undefined' && history.replaceState) history.replaceState(null, '', base + '#' + code);else location.hash = code;
  } catch (e) {}
}
function readHash() {
  try {
    if (typeof location === 'undefined' || !location || !location.hash) return '';
    return String(location.hash).replace(/^#/, '');
  } catch (e) {
    return '';
  }
}
function applyLanguage() {
  const d = L();
  if (document.documentElement) document.documentElement.lang = d.htmlLang;
  try {
    document.title = d.title;
  } catch (e) {}
  setText('docTitle', d.title);
  for (const [id, text] of Object.entries(d.ui)) setText(id, text);
  labelOptions('mode', d.mode);
  labelOptions('demo', d.demo);
  $('demo').setAttribute('aria-label', d.demoAria);
  const picker = $('lang');
  if (picker) {
    picker.setAttribute('aria-label', d.langLabel);
    picker.value = lang;
  }
  if (last) display(last.result, {
    demo: last.source === 'demo',
    keep: true
  });else paintBanner();
}
(function () {
  const hash = readHash();
  if (catalog[hash]) lang = hash;
  $('lang').value = lang;
  applyLanguage();
})();
$('lang').onchange = () => {
  const next = $('lang').value;
  if (!catalog[next] || next === lang) return;
  lang = next;
  remember(lang);
  applyLanguage();
};
$('mode').onchange = () => {
  modeChanged();
  clearResult();
  show({
    title: 'idle',
    explain: 'modeExplain',
    kind: ''
  });
};
for (const id of ['cert', 'trust', 'registry', 'anchor', 'policy', 'report', 'historical']) $(id).onchange = () => {
  clearResult();
  show({
    title: 'idle',
    explain: 'changedExplain',
    kind: ''
  });
};
$('cancel').onclick = () => stop('cancelled', 'cancelledExplain');
$('reset').onclick = () => {
  if (active) finish(active);
  for (const id of ['cert', 'trust', 'registry', 'anchor', 'policy', 'report']) $(id).value = '';
  $('historical').checked = false;
  $('mode').value = 'envelope';
  modeChanged();
  clearResult();
  show({
    title: 'idle',
    explain: 'idleExplain',
    kind: ''
  });
};
$('run').onclick = () => run(false);
$('demoRun').onclick = () => run(true);
$('download').onclick = () => {
  if (!last) return;
  const u = URL.createObjectURL(new Blob([JSON.stringify(last, null, 2) + '\n'], {
    type: 'application/json'
  }));
  const a = document.createElement('a');
  a.href = u;
  a.download = L().downloadName;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(u), 1000);
};
