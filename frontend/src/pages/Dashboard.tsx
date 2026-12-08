import { Link } from 'react-router-dom';
import { ArrowRight, PawPrint, Plus, ClipboardCheck, TriangleAlert, HeartPulse, CalendarDays, Users, BookOpen, type LucideIcon } from 'lucide-react';
import ResourceOverview from '../components/common/ResourceOverview';
import LlmUsage from '../components/common/LlmUsage';
import {useQuery} from '@tanstack/react-query';
import {api} from '../services/api';
import {displayTaskLabel} from '../components/common/taskPresentation';

function OverviewCard({title,value,description,Icon,tone,to}:{title:string;value:number|string;description:string;Icon:LucideIcon;tone?:'amber'|'rose';to:string}){
 return <Link to={to} className="shelter-stat-card"><div className="shelter-stat-top"><span>{title}</span><span className={'shelter-stat-icon '+(tone??'')}><Icon size={22} strokeWidth={1.8} aria-hidden="true"/></span></div><strong>{value}</strong><small>{description}</small></Link>;
}
export default function Dashboard() {
 const overview=useQuery({queryKey:['resource-overview'],queryFn:api.resourceOverview,refetchInterval:30000});
 const amendments=useQuery({queryKey:['report-amendments','admin'],queryFn:api.amendments,refetchInterval:15000});
 const date=overview.data?.date??'';
 // Use the same existing query key as ResourcePage; count actual assigned tasks for the server's Taipei date.
 const week=useQuery({queryKey:['schedule-week',date],queryFn:()=>api.week(date),enabled:!!date,refetchInterval:30000});
 const today=week.data?.tasks.filter(t=>t.day===date&&t.state!=='cancelled');
 const done=today?.filter(t=>t.state==='done').length;
 const total=today?.length;
 const pending=amendments.data?.filter(a=>['pending','awaiting_impact'].includes(a.status)).length;
 const progress=total===undefined||done===undefined?undefined:total?Math.round(done/total*100):0;
 const upcoming=today?.filter(t=>t.state!=='done').sort((a,b)=>(a.start_time??'99:99').localeCompare(b.start_time??'99:99')).slice(0,3);
 // One bounded catalog page, shared by the hero and recent-intake list.
 const recent=useQuery({queryKey:['animals','dashboard-recent',3],queryFn:({signal})=>api.animalPage({q:'',species:'',health:'',stay:'0',sort:'intake',task:'',skip:'0',page_size:'3'},signal),staleTime:60000,refetchOnWindowFocus:false,retry:false});
 const recentAnimals=recent.data?.items??[];
 const heroAnimal=recentAnimals.find(a=>a.photo_url);
 const weekData=week.data;
 const weeklyCounts=weekData?weekData.days.map(day=>({day,count:weekData.tasks.filter(t=>t.day===day&&t.state!=='cancelled'&&t.staff_id!==null).length})):[];
 const maxCount=Math.max(1,...weeklyCounts.map(d=>d.count));
 const pool=week.data?.tasks.filter(t=>t.state==='pending'&&t.staff_id===null).length;
 const status=(error:unknown)=>error?'查詢失敗':'載入中';
 return <section className="shelter-dashboard space-y-5">
  <div className="shelter-page-heading"><div><span className="shelter-kicker">SHELTER WORKSPACE</span><h1>營運總覽</h1><p className="muted">掌握收容動物、照護工作及今日需要處理的事項。</p></div><Link className="action-link shelter-heading-action" to="/animals/new"><Plus size={18} aria-hidden="true"/>新增動物</Link></div>
  <div className="hero shelter-dashboard-hero"><div className="shelter-hero-copy"><span className="eyebrow">TODAY · 收容所營運</span><h2>每一份照護，<br/>都是家的起點。</h2><p>今日照護工作持續進行中，優先處理待審核與健康異常事項。</p><Link className="shelter-hero-action" to="/resources"><ArrowRight size={20} aria-hidden="true"/>查看今日工作</Link></div>{heroAnimal?.photo_url?<img className="shelter-hero-photo" src={heroAnimal.photo_url} alt={heroAnimal.name+' 的照片'}/>:<div className="shelter-hero-medallion" aria-hidden="true"><PawPrint size={52} strokeWidth={1.4}/></div>}</div>
  <div className="shelter-stat-grid">
   <OverviewCard title="收容動物" value={overview.data?.current_count??status(overview.error)} description={overview.data?`剩餘 ${overview.data.remaining_capacity} 個名額`:'收容資源概況'} Icon={PawPrint} to="/animals"/>
   <OverviewCard title="今日任務" value={total??status(week.error||overview.error)} description={done===undefined?'今日已排入行事曆的任務':`${done} 項已完成`} Icon={ClipboardCheck} to="/resources"/>
   <OverviewCard title="待審核回報" value={pending??status(amendments.error)} description="需要管理者確認" Icon={TriangleAlert} tone="amber" to="/resources"/>
   <OverviewCard title="健康異常" value={overview.data?.open_issues??status(overview.error)} description="待行政核對" Icon={HeartPulse} tone="rose" to="/health"/>
  </div>
  <div className="shelter-dashboard-columns">
  <section className="panel shelter-progress-card"><div className="shelter-progress-title"><h2>今日照護進度</h2>{progress!==undefined&&<span className="status">{progress}% 已完成</span>}</div>
   {progress===undefined?<p role={week.error||overview.error?'alert':'status'} className="muted">{status(week.error||overview.error)}，可前往週派工查看任務。</p>:<><progress aria-label="今日照護任務完成進度" value={done} max={total||1}/><div className="shelter-progress-meta"><span>已完成 {done} / {total} 項</span><span>待完成 {total!-done!} 項</span></div>{total===0&&<p className="muted">今日尚無已排定任務，未排定任務請至任務池查看。</p>}</>}
   <div className="shelter-today-task-list" role="region" aria-label="今日任務清單" tabIndex={0}>{today?.slice().sort((a,b)=>(a.start_time??'99:99').localeCompare(b.start_time??'99:99')).map(t=><Link className="shelter-pending-row" key={t.task_id} to="/resources"><span className="shelter-stat-icon"><ClipboardCheck size={20} aria-hidden="true"/></span><span><strong>{displayTaskLabel(t.label)}</strong><small>{t.animal_name} · {t.start_time??'尚未設定時間'} · {t.state==='done'?'已完成':'待完成'}</small></span><ArrowRight size={17} aria-hidden="true"/></Link>)}</div>
   <Link to="/resources" className="shelter-text-link">查看完整週派工 <ArrowRight size={17} aria-hidden="true"/></Link>
  </section>
  <section className="panel shelter-pending-card"><div className="shelter-progress-title"><h2>待處理事項</h2><Link className="shelter-text-link" to="/resources">查看全部 <ArrowRight size={16} aria-hidden="true"/></Link></div>
   <Link className="shelter-pending-row" to="/resources"><span className="shelter-stat-icon amber"><TriangleAlert size={21} aria-hidden="true"/></span><span><strong>異常回報審核</strong><small>{pending===undefined?status(amendments.error):`${pending} 件待處理`}</small></span><ArrowRight size={18} aria-hidden="true"/></Link>
   <Link className="shelter-pending-row" to="/health"><span className="shelter-stat-icon rose"><HeartPulse size={21} aria-hidden="true"/></span><span><strong>健康行政核對</strong><small>{overview.data?`${overview.data.open_issues} 件待處理異常`:status(overview.error)}</small></span><ArrowRight size={18} aria-hidden="true"/></Link>
   <Link className="shelter-pending-row" to="/resources"><span className="shelter-stat-icon"><CalendarDays size={21} aria-hidden="true"/></span><span><strong>待指派任務池</strong><small>{pool===undefined?status(week.error):`${pool} 件待指派`}</small></span><ArrowRight size={18} aria-hidden="true"/></Link>
   {upcoming?.map(t=><Link className="shelter-pending-row" key={t.task_id} to="/resources"><span className="shelter-stat-icon"><CalendarDays size={21} aria-hidden="true"/></span><span><strong>{t.animal_name} · {displayTaskLabel(t.label)}</strong><small>{t.start_time??'尚未設定時間'} · 今日照護</small></span><ArrowRight size={18} aria-hidden="true"/></Link>)}
  </section>
  </div>
  <div className="shelter-dashboard-columns">
   <section className="panel shelter-week-chart"><div className="shelter-progress-title"><h2>本週照護任務</h2><Link className="shelter-text-link" to="/resources">查看派工 <ArrowRight size={16} aria-hidden="true"/></Link></div><p className="muted">未來七天已指派、未取消的任務</p>
    {week.data?<div className="shelter-chart-bars" role="group" aria-label="七天照護任務數">{weeklyCounts.map(({day,count})=><div key={day} className="shelter-chart-day" data-day={day} data-count={count}><div className="shelter-chart-track"><span>{count}</span><div className={day===date?'shelter-chart-bar current':'shelter-chart-bar'} style={{height:(count/maxCount*100)+'%'}} aria-hidden="true"/></div><small>{day.slice(5).replace('-','/')}</small></div>)}</div>:<p role={week.error?'alert':'status'} className="muted">{status(week.error||overview.error)}</p>}
   </section>
   <section className="panel shelter-recent"><div className="shelter-progress-title"><h2>最近建檔</h2><Link className="shelter-text-link" to="/animals?sort=intake">全部 <ArrowRight size={16} aria-hidden="true"/></Link></div>
    {recent.isPending?<p role="status">載入中</p>:recent.isError?<p role="alert">暫時無法載入最近建檔</p>:recentAnimals.length===0?<p className="muted">目前沒有在養動物</p>:recentAnimals.map(a=><Link key={a.id} className="shelter-recent-row" to={'/animals/'+a.id}>{a.photo_url?<img src={a.photo_url} alt="" loading="lazy"/>:<span className="shelter-stat-icon"><PawPrint size={20} aria-hidden="true"/></span>}<span><strong>{a.name}</strong><small>{a.intake_date} · #{a.id}</small></span><ArrowRight size={16} aria-hidden="true"/></Link>)}
   </section>
  </div>
  <section><h2>快速操作</h2><div className="shelter-shortcut-grid">{([{to:'/animals',title:'動物管理',Icon:PawPrint},{to:'/resources',title:'週派工',Icon:CalendarDays},{to:'/employees',title:'員工設定',Icon:Users},{to:'/ai-tools',title:'使用說明',Icon:BookOpen}]).map(({to,title,Icon})=><Link key={to} to={to} className="shelter-shortcut"><Icon size={23} aria-hidden="true"/><strong>{title}</strong><ArrowRight size={16} aria-hidden="true"/></Link>)}</div></section>
  <ResourceOverview/>
  <LlmUsage/>
 </section>;
}
