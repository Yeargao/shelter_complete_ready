import { Link } from 'react-router-dom';
import { ArrowRight, PawPrint, Plus, ClipboardCheck, TriangleAlert, HeartPulse, CalendarDays, Users, BookOpen, HeartHandshake, House, type LucideIcon } from 'lucide-react';
import LlmUsage from '../components/common/LlmUsage';
import {useQuery} from '@tanstack/react-query';
import {api} from '../services/api';
import {displayTaskLabel} from '../components/common/taskPresentation';

function OverviewCard({title,value,description,Icon,tone,to}:{title:string;value:number|string;description:string;Icon:LucideIcon;tone?:'amber'|'rose';to:string}){
 return <Link to={to} className="shelter-stat-card"><div className="shelter-stat-top"><span>{title}</span><span className={'shelter-stat-icon '+(tone??'')}><Icon size={22} strokeWidth={1.8} aria-hidden="true"/></span></div><strong>{value}</strong><div className="shelter-stat-foot"><small>{description}</small><span className="shelter-stat-arrow" aria-hidden="true"><ArrowRight size={16}/></span></div></Link>;
}
function BannerArt({photo,Icon}:{photo?:string|null;Icon:LucideIcon}){
 return <div className="shelter-progress-art" aria-hidden="true">{photo?<img src={photo} alt="" loading="lazy"/>:<Icon size={58} strokeWidth={1.2}/>}</div>;
}
export default function Dashboard() {
 const overview=useQuery({queryKey:['resource-overview'],queryFn:api.resourceOverview,refetchInterval:30000});
 const amendments=useQuery({queryKey:['report-amendments','admin'],queryFn:api.amendments,refetchInterval:15000});
 const date=overview.data?.date??'';
 const week=useQuery({queryKey:['schedule-week',date],queryFn:()=>api.week(date),enabled:!!date,refetchInterval:30000});
 // A bounded, on-demand thumbnail page; never fetch the complete photo collection.
 const recent=useQuery({queryKey:['animals','dashboard-recent'],queryFn:({signal})=>api.animalPage({q:'',species:'',health:'',stay:'0',sort:'intake',task:'',skip:'0',page_size:'3'},signal),enabled:!!overview.data,staleTime:30000,gcTime:0,retry:false});
 const recentAnimals=recent.data?.items??[];
 const weekData=week.data;
 const weeklyCounts=weekData?weekData.days.map(day=>({day,count:weekData.tasks.filter(t=>t.day===day&&t.state!=='cancelled'&&t.staff_id!==null).length})):[];
 const maxCount=Math.max(1,...weeklyCounts.map(d=>d.count));

 const photos=recentAnimals.flatMap(a=>a.photo_url?[a.photo_url]:[]);
 const today=week.data?.tasks.filter(t=>t.day===date&&t.state!=='cancelled');
 const done=today?.filter(t=>t.state==='done').length;
 const total=today?.length;
 const pending=amendments.data?.filter(a=>['pending','awaiting_impact'].includes(a.status)).length;
 const progress=total===undefined||done===undefined?undefined:total?Math.round(done/total*100):0;
 const capacity=overview.data?.capacity;
 const current=overview.data?.current_count;
 const occupancy=capacity!==undefined&&capacity>0&&current!==undefined?Math.round(current/capacity*1000)/10:undefined;
 const status=(error:unknown)=>error?'查詢失敗':'載入中';
 return <section className="shelter-dashboard shelter-dashboard-recovered space-y-5">
  <div className="shelter-page-heading"><div><span className="shelter-kicker">SHELTER WORKSPACE</span><h1>營運總覽</h1><p className="muted">收容、照護、健康與領養的整合管理中心。</p></div><Link className="action-link shelter-heading-action" to="/animals/new"><Plus size={18} aria-hidden="true"/>新增動物</Link></div>
  <section className="panel shelter-progress-card shelter-progress-banner" aria-labelledby="shelter-occupancy-title">
   <BannerArt photo={photos[0]} Icon={House}/>
   <div className="shelter-progress-body"><div className="shelter-progress-title"><h2 id="shelter-occupancy-title"><House size={22} aria-hidden="true"/> 收容率</h2></div>
    {occupancy===undefined?<p role={overview.error?'alert':'status'} className="muted">{overview.data?'尚未設定有效收容容量':status(overview.error)}</p>:<><div className="shelter-progress-number"><strong>{occupancy.toFixed(1)}%</strong><span>已收容 {current} / {capacity} 隻</span></div><progress aria-label="收容容量使用率" max={capacity} value={Math.min(current!,capacity!)}/></>}
    <Link to="/animals" className="shelter-text-link">查看收容動物 <ArrowRight size={17} aria-hidden="true"/></Link>
   </div>
  </section>
  <div className="shelter-stat-grid">
   <OverviewCard title="收容動物" value={current??status(overview.error)} description={overview.data?`剩餘 ${overview.data.remaining_capacity} 個名額`:'收容資源概況'} Icon={PawPrint} to="/animals"/>
   <OverviewCard title="今日任務" value={total??status(week.error||overview.error)} description={done===undefined?'今日已排入行事曆的任務':`${done} 項已完成`} Icon={ClipboardCheck} to="/resources"/>
   <OverviewCard title="待審核回報" value={pending??status(amendments.error)} description="需要管理者確認" Icon={TriangleAlert} tone="amber" to="/resources"/>
   <OverviewCard title="健康異常" value={overview.data?.open_issues??status(overview.error)} description="待行政核對" Icon={HeartPulse} tone="rose" to="/health"/>
  </div>
  <section className="panel shelter-progress-card shelter-progress-banner" aria-labelledby="shelter-care-title">
   <BannerArt photo={photos[1]??photos[0]} Icon={CalendarDays}/>
   <div className="shelter-progress-body"><div className="shelter-progress-title"><h2 id="shelter-care-title"><CalendarDays size={22} aria-hidden="true"/> 今日照護進度</h2></div>
    {progress===undefined?<p role={week.error||overview.error?'alert':'status'} className="muted">{status(week.error||overview.error)}，可前往週派工查看任務。</p>:<><div className="shelter-progress-number"><strong>{progress}%</strong><span>已完成 {done} / {total} 項</span></div><progress aria-label="今日照護任務完成進度" value={done} max={total||1}/><div className="shelter-progress-meta"><span>待完成 {total!-done!} 項</span></div>{total===0&&<p className="muted">今日尚無已排定任務，未排定任務請至任務池查看。</p>}</>}
    <Link to="/resources" className="shelter-text-link">查看完整週派工 <ArrowRight size={17} aria-hidden="true"/></Link>
   </div>
  </section>
  <div className="shelter-dashboard-lower">
   <section className="panel shelter-recent-card"><div className="shelter-progress-title"><h2>最近建檔</h2><Link className="shelter-text-link" to="/animals?sort=intake">查看全部 <ArrowRight size={16} aria-hidden="true"/></Link></div>
    {recent.isError?<p role="alert" className="muted">最近建檔暫時無法載入。</p>:recent.isPending?<p role="status" className="muted">載入中</p>:recentAnimals.length===0?<p className="muted">目前沒有收容動物。</p>:recentAnimals.map(a=><Link className="shelter-recent-row" to={'/animals/'+a.id} key={a.id}>{a.photo_url?<img src={a.photo_url} alt="" loading="lazy"/>:<span className="shelter-recent-placeholder" aria-hidden="true"><PawPrint size={20}/></span>}<span><strong>{a.name} #{a.id}</strong><small>入所 {a.intake_date}</small></span><ArrowRight size={16} aria-hidden="true"/></Link>)}
   </section>
   <section className="panel shelter-quick-card"><h2>快速操作</h2><div className="shelter-shortcut-grid">{([{to:'/animals',title:'動物管理',Icon:PawPrint},{to:'/resources',title:'週派工',Icon:CalendarDays},{to:'/employees',title:'員工設定',Icon:Users},{to:'/adoption',title:'領養',Icon:HeartHandshake},{to:'/ai-tools',title:'使用說明',Icon:BookOpen}]).map(({to,title,Icon})=><Link key={to} to={to} className="shelter-shortcut"><Icon size={23} aria-hidden="true"/><strong>{title}</strong><ArrowRight size={16} aria-hidden="true"/></Link>)}</div></section>
  </div>
  <div className="shelter-dashboard-columns">
   <section className="panel shelter-week-chart"><div className="shelter-progress-title"><h2>本週照護任務</h2><Link className="shelter-text-link" to="/resources">查看派工 <ArrowRight size={16} aria-hidden="true"/></Link></div><p className="muted">未來七天已指派、未取消的任務</p>
    {week.data?<div className="shelter-chart-bars" role="group" aria-label="七天照護任務數">{weeklyCounts.map(({day,count})=><div key={day} className="shelter-chart-day" data-day={day} data-count={count}><div className="shelter-chart-track"><span>{count}</span><div className={day===date?'shelter-chart-bar current':'shelter-chart-bar'} style={{height:(count/maxCount*100)+'%'}} aria-hidden="true"/></div><small>{day.slice(5).replace('-','/')}</small></div>)}</div>:<p role={week.error?'alert':'status'} className="muted">{status(week.error||overview.error)}</p>}
   </section>
   <details className="panel shelter-progress-card"><summary>今日任務清單</summary>
   <div className="shelter-today-task-list" role="region" aria-label="今日任務清單" tabIndex={0}>{today?.slice().sort((a,b)=>(a.start_time??'99:99').localeCompare(b.start_time??'99:99')).map(t=><Link className="shelter-pending-row" key={t.task_id} to="/resources"><span className="shelter-stat-icon"><ClipboardCheck size={20} aria-hidden="true"/></span><span><strong>{displayTaskLabel(t.label)}</strong><small>{t.animal_name} · {t.start_time??'尚未設定時間'} · {t.state==='done'?'已完成':'待完成'}</small></span><ArrowRight size={17} aria-hidden="true"/></Link>)}</div>
   <Link to="/resources" className="shelter-text-link">查看完整週派工 <ArrowRight size={17} aria-hidden="true"/></Link></details>
  </div>
  <LlmUsage/>
 </section>;
}
