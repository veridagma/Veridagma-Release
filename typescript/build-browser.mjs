import { readFileSync, writeFileSync } from 'node:fs';
import { catalog } from './i18n/messages.mjs';
import { attachEngine } from './i18n/engine.mjs';
attachEngine(catalog);
const modules = ['wire', 'math', 'ed25519-profile', 'verifier', 'key-trust', 'browser-inflate', 'browser-worker'];
const source = modules.map(m => readFileSync(`dist/${m}.js`, 'utf8').replace(/^import .*?;\s*$/gm, '').replace(/^export /gm, '')).join('\n');
const b64 = path => readFileSync(path).toString('base64');
const samples = Object.fromEntries(['dual', 'precision-18', 'packed', 'partition-5000'].map(n => [n, {
  mode: 'envelope',
  envelope: b64(`examples/${n}.povp`)
}]));
samples.feasible = {
  mode: 'report',
  policy: b64('examples/feasible-policy.json'),
  report: b64('examples/feasible-report.json')
};
const ui = readFileSync('i18n/ui.js', 'utf8');
const template = readFileSync('browser-template.html', 'utf8');
function embed(value) {
  return JSON.stringify(value).replace(/</g, '\\u003c').replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029');
}
function lookup(obj, key) {
  let v = obj;
  for (const p of key.split('.')) v = v?.[p];
  if (typeof v !== 'string') throw new Error('missing ' + key);
  return v;
}
function escapeHtml(text) {
  return text.replace(/[&<>"']/g, c => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
  })[c]);
}
if (escapeHtml(`&<>"'`) !== '&amp;&lt;&gt;&quot;&#39;') throw new Error('HTML escaping failed');
function fill(html, lang) {
  const marked = html.replace(/<option value="([a-z]+)">/g, (m, code) => code === lang ? `<option value="${code}" selected>` : m);
  return marked.replace(/\{\{([a-zA-Z0-9_.-]+)\}\}/g, (_, key) => {
    const text = lookup(catalog[lang], key);
    return escapeHtml(text);
  }).replace('/*__WORKER_SOURCE__*/', () => embed(source)).replace('/*__SAMPLES__*/', () => embed(samples)).replace('/*__CATALOG__*/', () => embed(catalog)).replaceAll('/*__LANG__*/', embed(lang)).replace('/*__UI__*/', () => ui);
}
const editions = [['es', 'verifier-offline.html'], ['en', 'verifier-offline-en.html']];
for (const [lang, output] of editions) writeFileSync(output, fill(template, lang));
