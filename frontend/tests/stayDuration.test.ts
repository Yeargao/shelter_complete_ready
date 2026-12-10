import {describe, expect, it} from 'vitest';
import {stayLabel} from '../src/services/stayDuration';

describe('stay duration', () => {
 it('clamps the monthly anniversary to month end, including leap years', () => {
  expect(stayLabel('2025-01-31','2025-02-28')).toBe('已收容 1 個月 0 天');
  expect(stayLabel('2024-01-31','2024-03-01')).toBe('已收容 1 個月 1 天');
 });
 it('uses the Taipei date and rejects invalid or future intakes', () => {
  const now = new Date('2026-12-09T16:00:00Z');
  expect(stayLabel('2026-12-09',null,now)).toBe('已收容 0 個月 1 天');
  expect(stayLabel('2026-12-11',null,now)).toBe('收容時間未提供');
  expect(stayLabel('2026-02-30',null,now)).toBe('收容時間未提供');
  expect(stayLabel(null,null,now)).toBe('收容時間未提供');
 });
});
