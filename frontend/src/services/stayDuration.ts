function civilDate(value: string) {
 const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
 if (!match) return null;
 const date = new Date(value + 'T00:00:00Z');
 return Number.isFinite(date.getTime()) && date.toISOString().slice(0, 10) === value ? date : null;
}

export function stayLabel(intake?: string | null, exit?: string | null, now = new Date()) {
 const parts = new Intl.DateTimeFormat('en-GB', {
  timeZone: 'Asia/Taipei', year: 'numeric', month: '2-digit', day: '2-digit',
 }).formatToParts(now);
 const field = (type: string) => parts.find(part => part.type === type)?.value;
 const start = civilDate(intake ?? '');
 const end = civilDate(exit ?? `${field('year')}-${field('month')}-${field('day')}`);
 if (!start || !end || start > end) return '收容時間未提供';
 let months = (end.getUTCFullYear() - start.getUTCFullYear()) * 12
  + end.getUTCMonth() - start.getUTCMonth();
 const anniversary = (offset: number) => {
  const date = new Date(start);
  date.setUTCDate(1);
  date.setUTCMonth(date.getUTCMonth() + offset + 1, 0);
  date.setUTCDate(Math.min(date.getUTCDate(), start.getUTCDate()));
  return date;
 };
 if (anniversary(months) > end) months--;
 const days = (end.getTime() - anniversary(months).getTime()) / 86400000;
 return `已收容 ${months} 個月 ${days} 天`;
}
