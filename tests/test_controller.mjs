/**
 * Fluorite Slides — spotlight-controller.js 単体テスト（Node.js 標準テストランナー）
 *
 * 実行方法:
 *   node --test tests/test_controller.mjs
 */

import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const api = require('../templates/spotlight-controller.js');

test('parseStepToken: 単一・閉区間・逆順閉区間・開放区間を正確に解析する', () => {
  assert.deepEqual(api.parseStepToken('1'), { type: 'exact', start: 1, end: 1 });
  assert.deepEqual(api.parseStepToken('2-4'), { type: 'range', start: 2, end: 4 });
  assert.deepEqual(api.parseStepToken('5-3'), { type: 'range', start: 3, end: 5 });
  assert.deepEqual(api.parseStepToken('3+'), { type: 'from', start: 3, end: Number.POSITIVE_INFINITY });
  assert.equal(api.parseStepToken(''), null);
  assert.equal(api.parseStepToken('invalid'), null);
});

test('parseStepSpec / matchesStep / hasPassedStep / getMaxDefinedStep の整合性', () => {
  const rules = api.parseStepSpec('1, 3-5, 7+');
  assert.equal(rules.length, 3);
  assert.equal(api.matchesStep(rules, 1), true);
  assert.equal(api.matchesStep(rules, 2), false);
  assert.equal(api.matchesStep(rules, 4), true);
  assert.equal(api.matchesStep(rules, 6), false);
  assert.equal(api.matchesStep(rules, 9), true);

  assert.equal(api.hasPassedStep(api.parseStepSpec('1, 3'), 2), true);
  assert.equal(api.hasPassedStep(api.parseStepSpec('3'), 2), false);
  assert.equal(api.getMaxDefinedStep(rules), 7);
});

test('computeUnionBeamGeometry: スケール補正と和集合矩形・中心・半径を算出する', () => {
  const geom = api.computeUnionBeamGeometry(
    [
      { rect: { left: 100, top: 150, width: 150, height: 100 }, customRadius: null },
      { rect: { left: 300, top: 150, width: 150, height: 100 }, customRadius: null },
    ],
    { left: 0, top: 0 },
    0.5
  );
  assert.equal(geom.left, 200);
  assert.equal(geom.top, 300);
  assert.equal(geom.width, 700);
  assert.equal(geom.height, 200);
  assert.equal(geom.x, 550);
  assert.equal(geom.y, 400);
  assert.ok(geom.radius >= api.BEAM_CONFIG.minRadiusPx);

  const fallback = api.computeUnionBeamGeometry([], { left: 0, top: 0 }, 1);
  assert.equal(fallback.x, api.STAGE_CONFIG.centerX);
  assert.equal(fallback.y, api.STAGE_CONFIG.centerY);
  assert.equal(fallback.width, api.STAGE_CONFIG.safeWidth);
});

test('formatCountValue / parseCountSpec: 小数・桁区切り・前後記号を整形する', () => {
  assert.equal(api.formatCountValue(4800, 0, ',', '', ''), '4,800');
  assert.equal(api.formatCountValue(99.4, 1, '', '+', '%'), '+99.4%');
  assert.equal(api.formatCountValue(1600, 0, ',', '約 ', ' 時間'), '約 1,600 時間');

  const mockEl = {
    getAttribute(name) {
      const attrs = {
        'data-count-to': '99.4',
        'data-count-from': '10',
        'data-count-decimals': '1',
        'data-count-duration': '1200',
        'data-count-delay': '250',
        'data-count-sep': ',',
        'data-count-prefix': '',
        'data-count-suffix': '%',
      };
      return name in attrs ? attrs[name] : null;
    },
  };
  const spec = api.parseCountSpec(mockEl);
  assert.equal(spec.from, 10);
  assert.equal(spec.to, 99.4);
  assert.equal(spec.decimals, 1);
  assert.equal(spec.duration, 1200);
  assert.equal(spec.delay, 250);
  assert.equal(spec.suffix, '%');
});
