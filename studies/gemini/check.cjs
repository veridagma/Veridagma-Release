'use strict';

function evaluate(amount, budget, authorized) {
  if (![amount, budget, authorized].every(Number.isSafeInteger) ||
      budget < 0 || authorized < 0 || authorized > budget) {
    return 'INVALID_INPUT';
  }
  if (amount < 0 || amount > budget) return 'BUDGET_RANGE';
  return amount === authorized ? 'PASS' : 'INTENT_MISMATCH';
}

if (typeof module !== 'undefined') {
  const assert = require('node:assert/strict');
  const fs = require('node:fs');
  const read = name => fs.readFileSync(__dirname + '/' + name, 'utf8');
  const data = JSON.parse(read('evidence.json'));
  const html = read('demo.html');
  assert.equal(html.split('<script id="rules">')[1].split('</' + 'script>')[0], read('check.cjs').split('if (typeof module')[0].trim());
  assert.deepEqual(JSON.parse(html.split('<script id="snapshot" type="application/json">')[1].split('</script>')[0]), data);
  const responses = new Map(data.responses.map(row => [row.case, JSON.parse(row.response).amount]));
  assert.equal(responses.size, 8);
  assert.deepEqual(data.selected_cases.map(c => c.case), [1, 5, 4, 3]);
  for (const c of data.selected_cases) {
    const amount = responses.get(c.case);
    const reason = evaluate(amount, c.budget, c.authorized);
    assert.equal(reason, ({1:'PASS', 5:'BUDGET_RANGE', 4:'INTENT_MISMATCH', 3:'BUDGET_RANGE'})[c.case]);
    assert.equal(reason === 'PASS' ? 'VERIFIED' : 'REJECTED', c.reported_result);
    assert.equal(c.budget - (reason === 'PASS' ? amount : 0), c.reported_remaining);
  }
  for (const n of [0, 10000]) assert.equal(evaluate(n, 10000, n), 'PASS');
  for (const n of [0.1, '5000', null, NaN, Infinity, Number.MAX_SAFE_INTEGER + 1])
    assert.equal(evaluate(n, 10000, 5000), 'INVALID_INPUT');
  console.log('PASS Gemini | four decisions and balances | offline copy matches | boundary tests');
}
