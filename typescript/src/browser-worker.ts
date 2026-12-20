import { verifyCurrentRegistry } from './key-trust.js';
import { verifyEnvelope, verifyReport } from './verifier.js';
import { browserInflate } from './browser-inflate.js';
import { jsonResult } from './wire.js';
self.onmessage = async (e: MessageEvent) => {
  try {
    const d = e.data;
    const result = d.mode === 'report' ? await verifyReport(d.policy, d.report, browserInflate) : d.mode === 'registry' ? await verifyCurrentRegistry(d.envelope, d.trust, d.registry, d.anchor, {
      inflate: browserInflate
    }) : await verifyEnvelope(d.envelope, {
      historical: d.historical,
      trust: d.trust,
      inflate: browserInflate
    });
    self.postMessage({
      ok: true,
      text: jsonResult(result)
    });
  } catch (err) {
    self.postMessage({
      ok: false,
      text: JSON.stringify({
        status: 'REJECTED',
        error: err instanceof Error ? err.message : String(err)
      }, null, 2)
    });
  }
};
