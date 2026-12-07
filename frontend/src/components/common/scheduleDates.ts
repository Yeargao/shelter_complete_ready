
export function taipeiToday() {
 return new Intl.DateTimeFormat('fr-CA',{timeZone:'Asia/Taipei',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
}
export function addDays(day:string, offset:number) {
 const date = new Date(day+'T00:00:00Z');
 date.setUTCDate(date.getUTCDate()+offset);
 return date.toISOString().slice(0,10);
}
export function gridTime(quarter:number) {
 return String(Math.floor(quarter/4)).padStart(2,'0')+':'+String(quarter%4*15).padStart(2,'0');
}
export function timeGrid(time:string|null) {
 if(!time)return 0;
 const [h,m]=time.split(':').map(Number);
 return h*4+m/15;
}

export const lunchBreak = [46,54] as const;
const taipeiDateTime = new Intl.DateTimeFormat('en-CA',{
 timeZone:'Asia/Taipei',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'
});
export function formatTaipeiDateTime(value:string|null|undefined):string {
 if(!value)return '—';
 // Calendar dates must not be interpreted as timestamps.
 if(/^\d{4}-\d{2}-\d{2}$/.test(value))return value;
 // Offset-free database timestamps have no reliable timezone; do not guess.
 if(!/(?:Z|[+-]\d{2}:?\d{2})$/i.test(value))return '時間未確認';
 const date=new Date(value);
 if(!Number.isFinite(date.getTime()))return '時間未確認';
 const parts=Object.fromEntries(taipeiDateTime.formatToParts(date).map(p=>[p.type,p.value]));
 return `${parts.year}-${parts.month}-${parts.day} ${parts.hour}:${parts.minute}`;
}

