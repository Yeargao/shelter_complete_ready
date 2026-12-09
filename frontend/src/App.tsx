import {LayoutDashboard,PawPrint,HeartPulse,CalendarDays,Users,BookOpen,HeartHandshake,ClipboardCheck,ChevronLeft,ChevronRight,Menu,X} from 'lucide-react';
import {ConsistencySync} from './components/common/SmartPanels';
import AgentEvaluation from './pages/AgentEvaluation';
import AdoptionPage,{AdoptionResearchQuestionnaire} from './pages/AdoptionPage';
import NotificationCenter from './components/common/NotificationCenter';
import './mobile.css';
import {api} from './services/api';
import ShelterChat from './components/common/ShelterChat';
import {useEffect,useRef,useState,type FormEvent} from 'react';
import {useQueryClient} from '@tanstack/react-query';
import { NavLink,Route,Routes,Navigate,useLocation } from 'react-router-dom';
import AnimalCreate from './pages/AnimalCreate';import AnimalDetail from './pages/AnimalDetail';import AnimalList from './pages/AnimalList';import Dashboard from './pages/Dashboard';import HealthPage from './pages/HealthPage';import ResourcePage from './pages/ResourcePage';import StaffHome from './pages/StaffHome';
const links=[['/','總覽',LayoutDashboard,'總覽'],['/animals','動物列表',PawPrint,'動物'],['/health','健康行政核對',HeartPulse,'健康核對'],['/resources','資源配置',CalendarDays,'派工'],['/employees','員工設定',Users,'員工'],['/ai-tools','使用說明',BookOpen,'使用說明'],['/adoption','領養',HeartHandshake,'領養']] as const;
const staffLinks=[['/','照護人員工作台',ClipboardCheck,'工作台'],['/animals','動物列表',PawPrint,'動物']] as const;
function pageLabel(path:string,manager:boolean){
 if(path==='/animals/new'&&manager)return '新增動物';
 if(/^\/animals\/[^/]+$/.test(path))return '動物詳細資料';
 if(path==='/evaluation'&&manager)return '使用說明';
 if(path==='/'&&manager)return '營運總覽';
 return (manager?links:staffLinks).find(([to])=>to===path)?.[1]??(manager?'總覽':'照護人員工作台');
}
export default function App(){
 const queries=useQueryClient();
 const {pathname}=useLocation();
 const mainRef=useRef<HTMLElement>(null);
 const previousPath=useRef(pathname);
 const drawerRef=useRef<HTMLDialogElement>(null),drawerTrigger=useRef<HTMLButtonElement|null>(null);
 const [drawerOpen,setDrawerOpen]=useState(false);
 const [session,setSession]=useState<{token:string;role:string;user_id:number}|null>(()=>{try{return JSON.parse(sessionStorage.getItem('shelter_session')||'null')}catch{return null}});
 const [sidebarCollapsed,setSidebarCollapsed]=useState(false);
 const [password,setPassword]=useState('');const [error,setError]=useState('');
 const [warming,setWarming]=useState(false);
 const [backendReady,setBackendReady]=useState(false);
 const [loggingIn,setLoggingIn]=useState(false);
 const [slowLogin,setSlowLogin]=useState(false);
 const inFlight=useRef(false);
 const warmRequest=useRef<Promise<boolean>|null>(null);
 const apiOrigin=(import.meta.env.VITE_API_URL||'').replace(/\/+$/,'');
 const loggedIn=!!session;
 const manager=session?.role==='manager';
 const attemptedSchedule=useRef(new Set<string>());
 const dispatchGeneration=useRef(0);
 const [initialSchedule,setInitialSchedule]=useState<'idle'|'running'|'done'|'failed'>('idle');
 useEffect(()=>{
  if(!session||session.role!=='manager')return;
  const token=session.token;
  const marker='shelter-smart-v1:initial-dispatch';
  if(attemptedSchedule.current.has(token))return;
  const prior=sessionStorage.getItem(marker);
  if(prior){setInitialSchedule(prior==='done'?'done':'failed');return;}
  attemptedSchedule.current.add(token);sessionStorage.setItem(marker,'started');
  const generation=++dispatchGeneration.current;
  setInitialSchedule('running');
  const stillCurrent=()=>dispatchGeneration.current===generation&&sessionStorage.getItem('shelter_token')===token;
  void (async()=>{
   try{
    const outcome=await api.initialPreview();
    if(!stillCurrent())return;
    if(outcome.initial_status==='ready'){
     const plan=outcome.plan;
     if(!plan.plan_id||!['OPTIMAL','FEASIBLE'].includes(plan.solver_status)||plan.change_count<1)throw Error('沒有可套用方案');
     await api.initialApply(plan.plan_id);
    }
    if(stillCurrent()){
     sessionStorage.setItem(marker,'done');setInitialSchedule('done');
     await Promise.all([queries.invalidateQueries({queryKey:['schedule-week']}),queries.invalidateQueries({queryKey:['resource-overview']}),queries.invalidateQueries({queryKey:['tasks']}),queries.invalidateQueries({queryKey:['resource-impact']})]);
    }
   }catch{if(stillCurrent()){sessionStorage.setItem(marker,'failed');setInitialSchedule('failed');}}
  })();
 },[session,queries]);
 const currentPage=pageLabel(pathname,manager);
 useEffect(()=>{
  document.title=loggedIn?`${currentPage} | Shelter AI`:'智慧收容所登入 | Shelter AI';
  if(loggedIn&&previousPath.current!==pathname){
   mainRef.current?.closest('.main-column')?.scrollTo({top:0});
   mainRef.current?.focus({preventScroll:true});
  }
  if(previousPath.current!==pathname&&drawerRef.current?.open)drawerRef.current.close('navigate');
  previousPath.current=pathname;
 
 },[loggedIn,pathname,currentPage]);

 useEffect(()=>{
  const media=window.matchMedia('(max-width:680px)');
  const closeOnDesktop=()=>{if(!media.matches&&drawerRef.current?.open)drawerRef.current.close('resize')};
  media.addEventListener('change',closeOnDesktop);return()=>media.removeEventListener('change',closeOnDesktop);
 },[]);
 function openDrawer(trigger:HTMLButtonElement){
  const drawer=drawerRef.current;if(!drawer||drawer.open)return;
  drawerTrigger.current=trigger;drawer.returnValue='';drawer.showModal();setDrawerOpen(true);
 }
 function logout(){Object.keys(sessionStorage).filter(k=>k.startsWith('shelter-smart-v1:')).forEach(k=>sessionStorage.removeItem(k));sessionStorage.removeItem('shelter_token');sessionStorage.removeItem('shelter_session');queries.clear();warmRequest.current=null;setError('');setPassword('');setDrawerOpen(false);dispatchGeneration.current++;attemptedSchedule.current.clear();setInitialSchedule('idle');setSession(null)}
 useEffect(()=>{
  if(loggedIn)return;
  // Warm only on entry to the login page. Reuse the request under React StrictMode.
  let active=true;
  setWarming(true);
  setBackendReady(false);
  if(!warmRequest.current){
   const controller=new AbortController();
   const timer=window.setTimeout(()=>controller.abort(),75000);
   warmRequest.current=fetch(apiOrigin+'/healthz',{cache:'no-store',signal:controller.signal})
    .then(async r=>r.ok&&(await r.json()).status==='ok')
    .catch(()=>false)
    .finally(()=>window.clearTimeout(timer));
  }
  const pending=warmRequest.current;
  void pending.then(ok=>{
   if(active){setWarming(false);setBackendReady(ok);}
  });
  return ()=>{active=false;};
 },[loggedIn,apiOrigin]);

 async function login(e:FormEvent<HTMLFormElement>){
  e.preventDefault();
  if(inFlight.current)return;
  inFlight.current=true;
  setLoggingIn(true);setSlowLogin(false);setError('');
  const slowTimer=window.setTimeout(()=>setSlowLogin(true),8000);
  const controller=new AbortController();
  const timeout=window.setTimeout(()=>controller.abort(),90000);
  try{
   // Let an already-started cold boot finish before sending credentials.
   if(warmRequest.current)await warmRequest.current;
   // A single deadline covers both waiting for prewarm and login.
   const r=await fetch(apiOrigin+'/api/auth/login',{
    method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({password}),signal:controller.signal
   });
   if(!r.ok)throw Error(r.status===401?'密碼錯誤':`登入 API 請求失敗（HTTP ${r.status}）`);
   if(!r.headers.get('content-type')?.includes('application/json'))throw Error('登入 API 未回傳 JSON，請檢查 Vercel API 轉送設定');
   const data=await r.json();
   if(typeof data.token!=='string'||typeof data.role!=='string'||typeof data.user_id!=='number')throw Error('登入 API 回傳格式錯誤');
   sessionStorage.setItem('shelter_token',data.token);
   sessionStorage.setItem('shelter_session',JSON.stringify(data));
   setPassword('');setSession(data);
  }catch(e){
   setError(controller.signal.aborted?'登入連線逾時，後端可能仍在啟動，請稍後再試。':e instanceof Error?e.message:String(e));
  }finally{
   window.clearTimeout(slowTimer);
   window.clearTimeout(timeout);
   inFlight.current=false;setLoggingIn(false);setSlowLogin(false);
  }
 }

 if(!session)return <main className="min-h-screen flex items-center justify-center bg-slate-50 p-5">
  <form className="panel w-full max-w-sm space-y-4" onSubmit={login} aria-busy={loggingIn}>
   <h1>智慧收容所登入</h1>
   {import.meta.env.VITE_SHELTER_DEMO!=='false'&&<p className="muted">展示帳號：管理者 01；照護人員 02～06</p>}
   <label>密碼<input type="password" value={password} onChange={e=>setPassword(e.target.value)} required disabled={loggingIn} autoComplete="current-password"/></label>
   {error&&<p role="alert" className="text-red-700">{error}</p>}
   <button type="submit" disabled={loggingIn} className="flex items-center justify-center gap-2 disabled:opacity-60 disabled:cursor-not-allowed">
    {loggingIn&&<span aria-hidden="true" className="inline-block h-4 w-4 rounded-full border-2 border-current border-r-transparent animate-spin"/>}
    {loggingIn?'登入中…':'登入'}
   </button>
   <div role="status" aria-live="polite" className="text-sm muted">
    {loggingIn?(slowLogin?'正在連線至後端伺服器。若後端剛從休眠喚醒，首次登入可能需要約一分鐘，請勿重複送出。':'正在驗證登入…'):
      warming?'正在預先連線至後端，您可以先輸入密碼。':
      backendReady?'後端已連線。':'尚未確認後端連線；仍可嘗試登入。'}
   </div>
  </form>
 </main>;
 const roleLinks=manager?links:staffLinks;
 const mobileLinks=manager?['/','/animals','/adoption','/resources']:['/','/animals'];
 const renderLinks=(inDrawer=false)=>roleLinks.map(([to,label,Icon,compact])=><NavLink key={to} to={to} end={to!=='/animals'} title={label} aria-label={label} data-compact-label={compact} onClick={()=>{if(inDrawer&&pathname===to)drawerRef.current?.close('navigate')}} className={({isActive})=>isActive?'nav-item active':'nav-item'}><span aria-hidden="true"><Icon size={20} strokeWidth={1.8}/></span>{label}</NavLink>);
 const logoutLabel=manager?'登出管理者':'登出照護人員';
 const roleLabel=manager?'管理者':`照護人員 ${String(session.user_id).padStart(2,'0')}`;
 const brand=<div className="brand"><div className="brand-icon" aria-hidden="true"><PawPrint size={25}/></div><div><strong>Shelter</strong></div></div>;
 return <div className={`app-shell ${sidebarCollapsed?'app-shell--nav-collapsed':''}`}>
  <a className="skip-to-content" href="#main-content" onClick={e=>{e.preventDefault();mainRef.current?.focus();}}>跳至主要內容</a>
  <aside className="sidebar"><button type="button" className="sidebar-collapse-toggle" aria-label={sidebarCollapsed?'展開導覽列':'收合導覽列'} title={sidebarCollapsed?'展開導覽列':'收合導覽列'} aria-expanded={!sidebarCollapsed} aria-controls="primary-navigation" onClick={()=>setSidebarCollapsed(v=>!v)}>{sidebarCollapsed?<ChevronRight size={17} aria-hidden="true"/>:<ChevronLeft size={17} aria-hidden="true"/>}</button>{brand}<div className="sidebar-label">工作空間</div><nav id="primary-navigation" aria-label="主要導覽" data-shelter-navigation>{renderLinks()}</nav><div className="sidebar-footer"><button className="secondary" aria-label={logoutLabel} onClick={logout}>登出 · {roleLabel}</button><div><div className="online-dot"/> 健康與收容管理</div></div></aside>
  <div className="main-column"><header className="topbar"><div className="shelter-topbar-leading"><button type="button" className="shelter-mobile-menu" aria-label="開啟選單" aria-haspopup="dialog" aria-expanded={drawerOpen} aria-controls="shelter-mobile-drawer" onClick={e=>openDrawer(e.currentTarget)}><Menu size={22} aria-hidden="true"/></button><span className="shelter-mobile-brand"><PawPrint size={22} aria-hidden="true"/><strong>Shelter</strong></span><span className="current-page" title="動物收容所智慧決策支援系統"><span className="shelter-breadcrumb">工作空間 / </span><strong>{currentPage}</strong></span></div><div className="topbar-actions"><NotificationCenter key={session.user_id} userId={session.user_id} manager={manager}/>{import.meta.env.VITE_SHELTER_DEMO!=='false'&&<span className="top-pill">展示環境</span>}<span className="shelter-avatar" role="img" title={roleLabel} aria-label={roleLabel}><PawPrint size={21} aria-hidden="true"/></span></div></header>
  <main ref={mainRef} id="main-content" tabIndex={-1} className="content">{manager&&initialSchedule==='running'&&<p className="panel shelter-schedule-status" role="status">正在安排未來七天的照護任務…</p>}{manager&&initialSchedule==='failed'&&<p className="panel shelter-schedule-status" role="alert">初始排程未完成，請在資源配置的週間排程重新排程。</p>}<Routes><Route path="/" element={manager?<Dashboard/>:<StaffHome userId={session.user_id}/>}/><Route path="/animals" element={<AnimalList/>}/><Route path="/animals/new" element={manager?<AnimalCreate/>:<Navigate to="/animals" replace/>}/><Route path="/animals/:id" element={<AnimalDetail/>}/><Route path="/health" element={manager?<HealthPage/>:<StaffHome userId={session.user_id}/>}/><Route path="/resources" element={manager?<ResourcePage key="resources" initialScheduleBusy={initialSchedule==='running'}/>:<StaffHome userId={session.user_id}/>}/><Route path="/employees" element={manager?<ResourcePage key="employees" settingsOnly initialScheduleBusy={initialSchedule==='running'}/>:<Navigate to="/" replace/>}/><Route path="/ai-tools" element={manager?<AgentEvaluation/>:<Navigate to="/" replace/>}/><Route path="/adoption" element={manager?<AdoptionPage/>:<Navigate to="/" replace/>}/><Route path="/ai-tools/adoption-questionnaire" element={manager?<AdoptionResearchQuestionnaire/>:<Navigate to="/" replace/>}/><Route path="/evaluation" element={<Navigate to={manager?"/ai-tools":"/"} replace/>}/></Routes></main></div>
  {manager&&<ConsistencySync key={session.token}/>}<ShelterChat key={session.token} manager={manager}/>
  <nav className="shelter-bottom-nav" aria-label="主要導覽" data-shelter-navigation>
   {mobileLinks.map(to=>{const entry=roleLinks.find(item=>item[0]===to)!;const [,label,Icon,compact]=entry;return <NavLink key={to} to={to} end={to!=='/animals'} aria-label={label} className={({isActive})=>isActive?'shelter-bottom-item active':'shelter-bottom-item'}><Icon size={22} strokeWidth={1.8} aria-hidden="true"/><span>{to==='/resources'?'照護':compact}</span></NavLink>})}
   <button type="button" className="shelter-bottom-item" aria-haspopup="dialog" aria-controls="shelter-mobile-drawer" aria-expanded={drawerOpen} onClick={e=>openDrawer(e.currentTarget)}><Menu size={22} aria-hidden="true"/><span>更多</span></button>
  </nav>
  <dialog id="shelter-mobile-drawer" ref={drawerRef} className="shelter-mobile-drawer" aria-labelledby="shelter-drawer-title" onClose={()=>{if(drawerRef.current?.open)return;setDrawerOpen(false);if(drawerRef.current?.returnValue==='navigate'){mainRef.current?.focus({preventScroll:true})}else if(drawerRef.current?.returnValue!=='resize'){drawerTrigger.current?.focus({preventScroll:true})}}} onClick={e=>{if(e.target===e.currentTarget)e.currentTarget.close()}}>
   <div className="shelter-drawer-inner"><div className="shelter-drawer-heading"><h2 id="shelter-drawer-title">工作空間</h2><button type="button" className="secondary" aria-label="關閉選單" onClick={()=>drawerRef.current?.close()} autoFocus><X size={22} aria-hidden="true"/></button></div>{brand}{import.meta.env.VITE_SHELTER_DEMO!=='false'&&<p className="shelter-mobile-demo">展示環境</p>}<nav aria-label="完整導覽" data-shelter-navigation>{renderLinks(true)}</nav><div className="sidebar-footer"><button type="button" className="secondary" aria-label={logoutLabel} onClick={logout}>登出 · {roleLabel}</button></div></div>
  </dialog>
 </div>
}
