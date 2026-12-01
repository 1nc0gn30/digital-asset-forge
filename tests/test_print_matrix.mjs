import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const Engine = require('../public/forge-engine.js');

test('auditPrintSizeMatrix covers all 25 catalog sizes with exact DPI math', () => {
  const out = Engine.auditPrintSizeMatrix(7200, 10800);
  assert.equal(out.isValid, true);
  assert.equal(out.total, 25);
  assert.equal(out.rows.length, 25);
  assert.equal(out.pass300, 25, '7200x10800 prints 300+ DPI at every catalog size');
  const big = out.rows.find((r) => r.size === '24"x36"');
  assert.deepEqual([big.dpi, big.rating, big.status], [300, 'MUSEUM_GRADE', 'pass']);
  const a1 = out.rows.find((r) => r.size === 'A1');
  assert.ok(a1.dpi >= 300 && a1.rating === 'MUSEUM_GRADE');
  const small = out.rows.find((r) => r.size === '5"x7"');
  assert.ok(small.dpi > 1000 && small.pass300 === true);
});

test('auditPrintSizeMatrix grades weak sources honestly across bands', () => {
  const out = Engine.auditPrintSizeMatrix(1200, 1800);
  assert.equal(out.isValid, true);
  const tiny = out.rows.find((r) => r.size === '4"x6"');
  assert.deepEqual([tiny.dpi, tiny.rating, tiny.status], [300, 'MUSEUM_GRADE', 'pass']);
  const poster = out.rows.find((r) => r.size === '24"x36"');
  assert.equal(poster.rating, 'DEFICIENT');
  assert.equal(poster.status, 'fail');
  assert.equal(poster.pass300, false);
  assert.ok(out.pass300 < out.total);
  const mid = Engine.auditPrintSizeMatrix(2400, 3600);
  const m46 = mid.rows.find((r) => r.size === '4"x6"');
  assert.deepEqual([m46.dpi, m46.rating], [600, 'MUSEUM_GRADE']);
});

test('auditPrintSizeMatrix rejects invalid dimensions without throwing', () => {
  for (const bad of [[null, null], [0, 100], [-5, 100], ['x', 100], [100, NaN], [Infinity, 100]]) {
    const out = Engine.auditPrintSizeMatrix(bad[0], bad[1]);
    assert.equal(out.isValid, false);
    assert.ok(typeof out.error === 'string' && out.error.length > 0);
  }
});
