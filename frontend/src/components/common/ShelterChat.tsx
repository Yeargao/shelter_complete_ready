import {useEffect, useRef, useState} from 'react';
import {MessageCircle, X} from 'lucide-react';
import {api,type ChatAnswer,type Plan,type SchedulePlanFeedback} from '../../services/api';
import {useQueryClient} from '@tanstack/react-query';
import {Link,useLocation} from 'react-router-dom';
import {useStored,executeCommand,type Command,type Report,type Check} from './smartState';
import {CommandPreview,SmartChart} from './SmartPanels';
import './ShelterChat.css';
import {aiGuidance} from './aiStatus';
import {readChatPageContext,type PageContext} from './chatPageContext';
import {displayTaskLabel,taskChoices} from './taskPresentation';
import {formatTaipeiDateTime} from './scheduleDates';
import {displayText} from '../../services/displayValues';


const managerQuestions = [
 '第一次使用','健康照護流程','疫苗流程','驅蟲流程','絕育流程','待指派照護任務','預覽重新排程 今天 全域','知識庫：疫苗',
 '某動物生病了之後要怎麼做？', '飼料庫存還剩多少？', '員工請假後如何調整排程？', '今天有哪些緊急任務？', '哪些員工還有剩餘工時？', '這週有哪些任務尚未安排？',
 '目前收容所還能容納多少動物？', '統計這週各員工的任務完成率', '查詢今天已完成哪些任務', '開啟健康行政核對',
];
const staffQuestions = [
 '第一次使用','我的照護任務回報選項','健康照護流程','疫苗流程','驅蟲流程','絕育流程','知識庫：傷病治療',
 '某動物生病了之後要怎麼做？', '怎麼回報照護任務？', '如何提出異常回報？', '我今天有哪些任務？', '我的下一項任務是什麼？', '這隻動物最近的健康狀況？',
 '哪些動物需要特別注意？', '這隻動物是否有驅蟲紀錄？', '本週我還有哪些工作未完成？',
];
const origins = {db:'資料庫即時查詢',rules:'規則式回答',gemini:'AI 輔助回答'};

type AnimalAction={type:'animal_action';action_id:string;animal_id:number;name:string;kind:'edit'|'undo';changes:{field:string;before:string;after:string}[]};
type StaffReport={type:'staff_report';draft_id?:string;task_id:string;animal_id?:number;name:string;label:string;day:string;result:string;note:string;administered_date?:string|null;next_step?:string};
type Turn={clarification?:{model_error?:string|null;slot?:string};schedule_preview?:{day:string;plan:Plan};links?:{path:string;label:string}[];suggestions?:{label:string;question:string;ordinal?:number}[];id:string;question:string;answer?:ChatAnswer;command?:Command|AnimalAction|StaffReport;report?:Report;check?:Check;applied?:string;error?:string;actionStatus?:string};
const newId=()=>crypto.randomUUID();
const scheduleReasons:Record<string,string>={
 missing_applied_baseline:'此起始日尚無已套用的排程基準。',
 unknown_event_scope:'部分事件無法確認受影響範圍。',
 no_event_or_unassigned_work:'未找到可單獨處理的事件或待指派範圍。',
 all_movable_tasks_affected:'所有可移動任務均受影響。',
 primary_quality_not_certified:'局部方案仍有未指派或逾期的可移動任務，未符合既有局部品質條件。',
 local_infeasible:'局部限制下未取得可行解。'
};
function ScheduleCard({day,plan,feedback,saved,busy,onOpen,onCancel,onInspect}:{day:string;plan:Plan;feedback?:SchedulePlanFeedback;saved:boolean;busy:boolean;onOpen:()=>void;onCancel:()=>void;onInspect:()=>void}){
 const info=plan.rescheduling,quality=info?.quality;
 const retiredLocal=plan.strategy==='local'||info?.scope==='local'||info?.scope==='global_fallback';
 const canApply=!!plan.plan_id&&['OPTIMAL','FEASIBLE'].includes(plan.solver_status);
 const state=saved?'applied':feedback??(canApply?'pending':'unavailable');
 const status=state==='applied'?'已套用':state==='cancelled'?'已取消':state==='stale'?'已失效':state==='unknown'?'操作結果未確認':state==='pending'?'最後已知：等待確認套用':plan.solver_status==='NO_CHANGE'?'無需調整':'無可套用方案';
 const strategy=plan.strategy??(info?.scope==='global_fallback'?'local':info?.scope);
 const actual=info?.scope==='local'&&info.solver_attempts?.length===0?'局部影響檢查（未求解）':info?.scope==='global_fallback'?'回退全域':info?.scope==='global'?'全域':info?.scope==='local'?'局部':'未提供';
 const policy=plan.priority_policy==='urgent_first'?'緊急任務優先':plan.priority_policy==='coverage_first'?'工時優先（coverage_first）':'未提供';
 const solution=plan.solver_status==='FEASIBLE'?'可行解（尚未證明最佳）':plan.solver_status==='OPTIMAL'?(info?.scope==='local'?'局部最佳解（非全域最佳）':info?.scope==='global'||info?.scope==='global_fallback'?'全域最佳解':'最佳解（範圍未提供）'):plan.solver_status||'未提供';
 const changes=plan.changes;
 const count=(n:number|undefined)=>n??'未提供';
 return <section className="chat-schedule-card" aria-label="排程預覽摘要">
  <h3>重新排程計算結果</h3><p className="chat-schedule-state" role="status">{status}</p>
  <p>{plan.days?.[0]??day} 至 {plan.days?.[plan.days.length-1]??'結束日期未提供'}</p>
  <dl className="chat-schedule-metrics">
   <div><dt>待辦數</dt><dd>{count(quality?.pending_count)}</dd></div>
   <div><dt>已指派數</dt><dd>{count(quality?.assigned_count)}</dd></div>
   <div><dt>已指派但逾期</dt><dd>{count(quality?.late_assigned_count)}</dd></div>
   <div><dt>未指派緊急任務</dt><dd>{count(quality?.unassigned_urgent_task_ids?.length)}</dd></div>
  </dl>
  <dl className="chat-schedule-facts">
   <div><dt>要求方式</dt><dd>{strategy==='local'?'局部重新排程':strategy==='global'?'全域重新排程':'未提供'}</dd></div>
   <div><dt>實際求解</dt><dd>{actual}</dd></div><div><dt>優先策略</dt><dd>{policy}</dd></div>
   <div><dt>求解狀態</dt><dd>{solution}（{plan.solver_status||'未提供'}）</dd></div>
  </dl>
  {info?.scope==='global_fallback'&&<p>{scheduleReasons[info.fallback_reason??'']??'局部未取得符合條件的方案。'}已改用全域求解（歷史方案）。</p>}
  {info?.scope==='local'&&plan.solver_status==='UNKNOWN'&&<p>{scheduleReasons[info.fallback_reason??'']??'尚未取得可套用的局部方案。'}請核對衝突，或明確要求全域預覽。</p>}
  {info?.preserved_backlog_task_ids?.length? <p>保留未受影響的舊待指派任務：{info.preserved_backlog_task_ids.length} 項。</p>:null}
  {changes&&<p>{changes.length===0?'本次方案沒有既有任務指派變更。':`本次方案：新增指派 ${changes.filter(c=>c.before[0]===null&&c.after[0]!==null).length}、解除指派 ${changes.filter(c=>c.before[0]!==null&&c.after[0]===null).length}、重新安排 ${changes.filter(c=>c.before[0]!==null&&c.after[0]!==null).length}。`}</p>}
  <p>{state==='applied'?(changes?.length?'新排程已生效，任務指派已更新。':'新排程已生效，本次無指派變更。'):state==='cancelled'?'本次排程預覽已取消；已儲存的員工設定不受影響。':state==='stale'?'設定或任務已變更／預覽已過期，請重新計算。':state==='unknown'?'尚未確認操作結果，請查閱目前排程；不要重試原方案。':state==='pending'?'已產生排程方案；新任務指派尚未套用。已儲存的員工設定不受本次預覽影響。':'目前沒有可供確認的排程方案。'}</p>
  <div className="chat-schedule-actions">
   {state==='pending'&&!busy&&!retiredLocal&&<Link className="chat-schedule-primary" to="/resources" onClick={onOpen}>到資源配置核對此預覽（取代同日預覽）</Link>}
   {state==='pending'&&retiredLocal&&<p>局部排程暫停使用，請重新產生全域預覽。</p>}
   {state==='pending'&&<button type="button" className="secondary" disabled={busy} onClick={onCancel}>取消本次預覽</button>}
   {state!=='pending'&&<Link to="/resources" onClick={onInspect}>查看目前排程</Link>}
  </div>
  <details><summary>技術診斷</summary><p>實際範圍：{info?.scope??'未提供'}；回退代碼：{info?.fallback_reason??'未提供'}</p><p>受影響任務：{count(info?.affected_count)}；可移動任務：{count(info?.movable_count)}；擴張任務：{count(info?.expanded_count)}</p></details>
 </section>;
}
async function agentRequest<T>(path:string,body?:object,signal?:AbortSignal):Promise<T>{
 const res=await fetch((import.meta.env.VITE_API_URL||'').replace(/\/+$/,'')+'/api/agent'+path,{method:body?'POST':'GET',cache:'no-store',signal,headers:{'Content-Type':'application/json',Authorization:'Bearer '+sessionStorage.getItem('shelter_token')},...(body?{body:JSON.stringify(body)}:{})});
 const data=await res.json();if(!res.ok)throw Error(typeof data.detail==='string'?data.detail:JSON.stringify(data.detail??'請求失敗'));return data as T;
}
export default function ShelterChat({manager}:{manager:boolean}) {
 const qc=useQueryClient();
 const {pathname,search}=useLocation();
 const animalId=pathname.match(/^\/animals\/(\d+)$/)?.[1];
 const contextualQuestion=animalId?`查詢動物 #${animalId} 的健康狀況`:pathname==='/resources'?'哪些員工還有剩餘工時？':manager?'今天有哪些緊急任務？':'我的下一項任務是什麼？';
 const confirming=useRef(new Set<string>());
 const [actions,setActions]=useState<Record<string,boolean>>({});
 const [prompts,setPrompts]=useStored('chat-prompts',false);
 const [sourceOpen,setSourceOpen]=useStored<Record<string,boolean>>('chat-sources',{});
 const dialog = useRef<HTMLDialogElement>(null);
 const launcher = useRef<HTMLButtonElement>(null);
 const clearTrigger=useRef<HTMLButtonElement>(null),keepClear=useRef<HTMLButtonElement>(null);
 const restoreClearFocus=useRef(false);
 const scroll = useRef<HTMLDivElement>(null);
 const active = useRef<AbortController>();
 const composer=useRef<HTMLInputElement>(null),pendingQuestion=useRef('');
 const keepAtEnd=useRef(true),clearingLock=useRef(false);
 const [away,setAway]=useState(false),[askClear,setAskClear]=useState(false),[clearing,setClearing]=useState(false);
 const [open,setOpen]=useState(false);
 const [input, setInput] = useStored('chat-input','');
 const [pending, setPending] = useState(false);
 const [error, setError] = useState('');
 const [turns, setTurns] = useStored<Turn[]>('chat-turns',[]);
 const amendmentHints:Record<string,string>={amendment_target:'請選擇要更正的回報',amendment_result:'請輸入或選擇更正後的結果',amendment_reason:'請輸入更正原因，例如：原先誤按',amendment_date:'請輸入更正日期',amendment_evidence:'請輸入佐證紀錄編號'};
 const latestSlot=turns[turns.length-1]?.clarification?.slot;
 const composerHint=(latestSlot&&amendmentHints[latestSlot])||(manager?'例如：待指派照護任務':'例如：備註：已通知主管');
 const [sessionId,setSessionId]=useStored('agent-session',newId());
 const [,setResourceDay]=useStored('resource-day','');
 const [,setResourcePlans]=useStored<Record<string,Plan>>('resource-plans',{});
 const [savedPlans]=useStored<Record<string,boolean>>('resource-saved-plans',{});
 const [scheduleFeedback,setScheduleFeedback]=useStored<Record<string,SchedulePlanFeedback>>('resource-plan-feedback',{});
 const version=useRef<{session:string;value:number}>();
 useEffect(()=>()=>active.current?.abort(), []);
 useEffect(()=>{if(open&&keepAtEnd.current&&scroll.current)scroll.current.scrollTop=scroll.current.scrollHeight}, [turns,pending,error,open]);
 // Keep the non-destructive choice focused when the inline confirmation
 // replaces the trigger; return focus on dismissal, not on successful clear.
 useEffect(()=>{
  if(!open||!dialog.current?.open)return;
  if(askClear&&!clearing)keepClear.current?.focus({preventScroll:true});
  else if(!askClear&&restoreClearFocus.current){
   restoreClearFocus.current=false;
   clearTrigger.current?.focus({preventScroll:true});
  }
 },[askClear,clearing,open]);
 function dismissClear(){restoreClearFocus.current=true;setAskClear(false);}
 function bottom(){keepAtEnd.current=true;setAway(false);if(scroll.current)scroll.current.scrollTop=scroll.current.scrollHeight;}
 function restoreQuestion(question:string){setInput(current=>current.trim()?current:question);}
 const busy=pending||clearing||Object.values(actions).some(Boolean);
 function fillPrompt(question:string){if(busy||askClear)return;setInput(question);composer.current?.focus({preventScroll:true});}

 function stop() {
  active.current?.abort();
  active.current=undefined;
  restoreQuestion(pendingQuestion.current);pendingQuestion.current='';
  setPending(false);
 }

 async function syncStatuses(){
  const r=await agentRequest<{actions:{action_id:string;status:string}[];session_version?:number}>('/actions?session_id='+encodeURIComponent(sessionId));
  if(typeof r.session_version==='number'&&(version.current?.session!==sessionId||r.session_version>=version.current.value))
   version.current={session:sessionId,value:r.session_version};
  const statuses=new Map(r.actions.map(a=>[a.action_id,a.status]));
  setTurns(p=>p.map(t=>{
   if(t.command?.type!=='animal_action'&&t.command?.type!=='staff_report')return t;
   const id=t.command.type==='animal_action'?t.command.action_id:t.command.draft_id;
   const status=id?statuses.get(id):'invalidated';
   return status?{...t,actionStatus:status}:t;
  }));
 }
 useEffect(()=>{void syncStatuses().catch(()=>{});},[sessionId]);
 async function send(value:string) {
  const question=value.trim();
  if(!question||active.current||confirming.current.size||clearingLock.current||askClear)return;
  const controller=new AbortController();active.current=controller;
  pendingQuestion.current=question;bottom();setInput('');setError('');setPending(true);
  try {
   const page:PageContext['page']=animalId?'animal_detail':pathname==='/animals'?'animal_list':pathname==='/resources'&&manager?'resources':pathname==='/health'&&manager?'health':pathname==='/'?(manager?'dashboard':'staff_home'):'other';
   const hints=readChatPageContext(page);
   const filters:Record<string,string>={};
   if(page==='animal_list')for(const key of ['q','species','task','status']){const value=new URLSearchParams(search).get(key);if(value)filters[key]=value.slice(0,100)}
   const page_context:PageContext={page,...hints,...(animalId?{animal_id:Number(animalId)}:{}),...(page==='animal_list'?{filters}:{})};
   const expected_session_version=version.current?.session===sessionId?version.current.value:undefined;
   const response=await agentRequest<{turns:Omit<Turn,'id'>[];session_version?:number}>('/chat',
    {question,session_id:sessionId,page_context,expected_session_version},controller.signal);
   if(active.current!==controller)return;
   if(typeof response.session_version==='number')version.current={session:sessionId,value:response.session_version};
   setTurns(p=>[...p,...response.turns.map(t=>({...t,id:newId()}))]);
   pendingQuestion.current='';
   await syncStatuses().catch(()=>setError('回答已取得，但草案狀態同步失敗，請重新開啟助理確認狀態。'));
  }catch(e){if(!controller.signal.aborted&&active.current===controller){void syncStatuses().catch(()=>{});restoreQuestion(question);setError(e instanceof Error?e.message:'暫時無法查詢')}}
  finally{if(active.current===controller){active.current=undefined;pendingQuestion.current='';setPending(false)}}
 }
 async function confirm(turn:Turn,decision:'confirm'|'cancel'='confirm'){
  if(clearingLock.current||askClear||!turn.command||(!manager&&turn.command.type!=='staff_report')||turn.applied||active.current||confirming.current.size||(turn.actionStatus&&turn.actionStatus!=='pending'))return;
  confirming.current.add(turn.id);setActions(p=>({...p,[turn.id]:true}));
  try{
   let outcome:string;
   if(turn.command.type==='animal_action'){
    const r=await agentRequest<{message:string;status:string}>('/actions/'+turn.command.action_id,{session_id:sessionId,decision});
    outcome=r.message;
   }else if(turn.command.type==='staff_report'){
    if(!turn.command.draft_id)throw Error('舊版草案已失效，請重新描述回報');
    const r=await agentRequest<{message:string;status:string}>('/report-drafts/'+encodeURIComponent(turn.command.draft_id),{session_id:sessionId,decision});
    outcome=r.message;
   }else{
    if(decision==='cancel')outcome='已取消';
    else outcome=await executeCommand(turn.command);
   }
   setTurns(p=>p.map(t=>t.id===turn.id?{...t,applied:outcome,error:undefined}:t));
   await syncStatuses();
   if(decision==='confirm'){
    window.dispatchEvent(new Event('shelter-data-changed'));
    for(const key of ['smart-monitor','schedule-week','tasks','animal','animals','summary','resource-overview','health'])
     await qc.invalidateQueries({queryKey:[key]});
   }
  }catch(e){setTurns(p=>p.map(t=>t.id===turn.id?{...t,error:e instanceof Error?e.message:String(e)}:t));await syncStatuses().catch(()=>{})}
  finally{confirming.current.delete(turn.id);setActions(p=>({...p,[turn.id]:false}))}
 }

 async function cancelSchedule(turn:Turn){
  const id=turn.schedule_preview?.plan.plan_id;
  if(!id||!manager||savedPlans[id]||scheduleFeedback[id]||clearingLock.current||askClear||active.current||confirming.current.size)return;
  confirming.current.add(turn.id);setActions(p=>({...p,[turn.id]:true}));
  try{
   const result=await api.cancelChatPreview(id);
   setScheduleFeedback(p=>({...p,[id]:result.status==='cancelled'?'cancelled':'unknown'}));
   setResourcePlans(p=>Object.fromEntries(Object.entries(p).filter(([,plan])=>plan.plan_id!==id)));
  }catch(e){
   setScheduleFeedback(p=>({...p,[id]:'unknown'}));
   setTurns(p=>p.map(t=>t.id===turn.id?{...t,error:e instanceof Error?e.message:String(e)}:t));
  }finally{confirming.current.delete(turn.id);setActions(p=>({...p,[turn.id]:false}));}
 }

 async function clearConversation(){
  if(clearingLock.current||active.current||confirming.current.size)return;
  clearingLock.current=true;setClearing(true);setError('');
  try{if(!manager)await agentRequest('/report-drafts',{session_id:sessionId,decision:'cancel'});else{await agentRequest('/schedule-previews/cancel',{session_id:sessionId});const ids=new Set(turns.map(t=>t.schedule_preview?.plan.plan_id).filter(Boolean));setResourcePlans(p=>Object.fromEntries(Object.entries(p).filter(([,plan])=>!ids.has(plan.plan_id))));}setTurns([]);setSourceOpen({});setInput('');setSessionId(newId());setAskClear(false);bottom();composer.current?.focus({preventScroll:true});}
  catch(e){setError(e instanceof Error?e.message:String(e));}
  finally{clearingLock.current=false;setClearing(false);}
 }
 return <>
  <button ref={launcher} type="button" className="chat-launcher" aria-haspopup="dialog" aria-expanded={open} aria-controls="shelter-chat-dialog" onClick={()=>{dialog.current?.showModal();setOpen(true);bottom();}}>
   <MessageCircle aria-hidden="true" size={20}/> 收容所助理
  </button>
  <dialog ref={dialog} id="shelter-chat-dialog" aria-labelledby="shelter-chat-title" className="chat-dialog" onClose={()=>{
   // Native dialog.close restores the previously focused element synchronously,
   // but the close event is queued. Do not steal focus from a newer interaction.
   if(dialog.current?.open)return;
   restoreClearFocus.current=false;setOpen(false);setAskClear(false);
   const focused=document.activeElement;
   if(!focused||focused===document.body||focused===document.documentElement||dialog.current?.contains(focused))launcher.current?.focus({preventScroll:true});
  }} onCancel={e=>{if(clearing){e.preventDefault();}else if(askClear){e.preventDefault();dismissClear();}}}>
   <div className="chat-panel">
    <header><div className="chat-heading"><MessageCircle size={21} aria-hidden="true"/><h2 id="shelter-chat-title">收容所助理</h2></div>
     <button type="button" className="secondary" disabled={clearing} onClick={()=>dialog.current?.close()} aria-label="關閉聊天"><X size={20}/></button>
    </header>
    <div className="chat-stream" ref={scroll} tabIndex={0} role="log" aria-label="對話訊息" aria-live="polite" onScroll={e=>{const el=e.currentTarget;const near=el.scrollHeight-el.scrollTop-el.clientHeight<48;keepAtEnd.current=near;setAway(!near);}}>
     <div className="ux-chat-context"><span>{animalId?'目前查看動物 #'+animalId:pathname==='/resources'?'目前頁面：資源配置':pathname==='/health'?'目前頁面：健康行政核對':manager?'管理者工作空間':'照護工作空間'}</span><button type="button" className="secondary" disabled={busy||askClear} onClick={()=>void send(contextualQuestion)}>{contextualQuestion}</button></div>
    {!turns.length&&<div className="chat-empty space-y-2"><p>第一次使用？可以詢問照護流程、動物資料及任務，也能依權限建立操作草案。</p><div className="smart-inline"><button type="button" className="secondary" disabled={busy||askClear} onClick={()=>void send('第一次使用')}>新手入門</button><button type="button" className="secondary" disabled={busy||askClear} onClick={()=>void send(manager?'待指派照護任務':'我的照護任務回報選項')}>{manager?'查看待指派照護任務':'查看我的照護任務'}</button></div></div>}
     {turns.map(t=><div className="chat-turn" key={t.id}>
      <p className="chat-question" aria-label={`你的問題：${t.question}`}>{t.question}</p>
      {t.answer&&<article className="chat-answer">
       {manager&&t.schedule_preview?<><span className="sr-only">助理：</span><ScheduleCard day={t.schedule_preview.day} plan={t.schedule_preview.plan} feedback={scheduleFeedback[t.schedule_preview.plan.plan_id??'']} saved={!!savedPlans[t.schedule_preview.plan.plan_id??'']} busy={busy||askClear} onOpen={()=>{const proposal=t.schedule_preview!;setResourcePlans(p=>({...p,[proposal.day]:proposal.plan}));setResourceDay(proposal.day);dialog.current?.close();}} onCancel={()=>void cancelSchedule(t)} onInspect={()=>{setResourceDay(t.schedule_preview!.day);dialog.current?.close();}}/><details><summary>完整計算說明</summary><p>{displayText(t.answer.answer)}</p></details></>:<p className="chat-answer-text"><span className="sr-only">助理：</span>{displayText(t.answer.answer)}</p>}
       <small className="chat-source-label">{origins[t.answer.source]}</small>
       
       <details open={!!sourceOpen[t.id]} onToggle={e=>{if(e.currentTarget.open!==!!sourceOpen[t.id])setSourceOpen(p=>({...p,[t.id]:e.currentTarget.open}))}}><summary>資料來源</summary>
        <p>查詢時間 {formatTaipeiDateTime(t.answer.queried_at)}</p>
        {t.answer.sources.length>0&&<ul>{t.answer.sources.map(source=><li key={source}>{source}</li>)}</ul>}
       </details>
      </article>}
      {t.command&&<article className="chat-answer space-y-2">{t.command.type==='animal_action'?<><strong>{t.command.name} #{t.command.animal_id} · {t.command.kind==='undo'?'復原草案':'資料修改草案'}</strong><div className="chat-table-scroll" role="region" aria-label="草案修改比較表" tabIndex={0}><table className="data-table"><thead><tr><th>欄位</th><th>修改前</th><th>修改後</th></tr></thead><tbody>{t.command.changes.map((c,i)=><tr key={i}><td>{c.field}</td><td>{c.before}</td><td>{c.after}</td></tr>)}</tbody></table></div></>:t.command.type==='staff_report'?<><strong>{t.command.name} · {displayTaskLabel(t.command.label)} · {t.command.day}</strong><p>回報結果：{taskChoices[t.command.label]?.find(([value])=>value===(t.command as StaffReport).result)?.[1]??t.command.result}</p>{t.command.note&&<p>備註：{t.command.note}</p>}{t.command.administered_date&&<p>實際施打日期：{t.command.administered_date}</p>}{t.command.next_step&&<p>依規則的後續：{t.command.next_step}{t.command.next_step!=='任務結束'?'（已存在的任務不重複建立；由管理者安排）':''}</p>}{t.applied?.startsWith('已回報')&&<button type="button" className="secondary" disabled={busy||askClear} onClick={()=>{const c=t.command as StaffReport;void send('我的照護任務回報選項'+(c.animal_id?' 動物 #'+c.animal_id:''));}}>查看這隻動物目前可回報的任務</button>}</>:<CommandPreview command={t.command} onNavigate={()=>dialog.current?.close()}/>}
       {t.report&&<SmartChart report={t.report}/>}
       {t.check&&!t.check.ok&&<div className="text-red-700">{t.check.issues.map(x=><p key={x}>{x}</p>)}</div>}
       {['task','animal_action','staff_report'].includes(t.command.type)&&<div className="smart-inline"><button type="button" disabled={!!t.applied||busy||askClear||(t.actionStatus!==undefined&&t.actionStatus!=='pending')||(t.command.type==='task'&&!t.check?.ok)} onClick={()=>void confirm(t)}>{t.actionStatus==='undone'?'已復原':t.actionStatus==='cancelled'?'已取消':t.actionStatus==='expired'?'已過期':t.actionStatus==='invalidated'?'已失效':t.applied??(t.actionStatus==='applied'?'已執行':actions[t.id]?'處理中…':'確認執行')}</button>{!t.applied&&(!t.actionStatus||t.actionStatus==='pending')&&<button type="button" className="secondary" disabled={busy||askClear} onClick={()=>void confirm(t,'cancel')}>取消</button>}</div>}
      </article>}
      {t.links?.length?<div className="smart-inline" role="group" aria-label="前往相關介面">{t.links.map(l=><Link className="chat-navigation-link" key={l.path} to={l.path} onClick={()=>dialog.current?.close()}>{l.path.startsWith('/?amendment=1')?'前往異常回報頁面':l.label}</Link>)}</div>:(!t.links?.length&&(/異常回報|原先誤按/.test(t.answer?.answer??'')||/異常回報/.test(t.question)||t.clarification?.slot?.startsWith('amendment_')||(t.command?.type==='clarify'&&/異常回報/.test(t.command.message)))?<div className="smart-inline"><Link className="chat-navigation-link" to={manager?'/resources?amendment=1':'/?amendment=1'} onClick={()=>dialog.current?.close()}>{manager?'前往異常回報審核':'前往異常回報頁面'}</Link></div>:null)}
      {t.clarification?.model_error&&<p role="status" className="muted">{aiGuidance(t.clarification.model_error)}</p>}
      {t.suggestions?.length?<div className="smart-inline" role="group" aria-label="候選指令（選擇後填入輸入框）">{t.suggestions.map(s=><button type="button" className="secondary" key={s.question} disabled={busy||askClear} onClick={()=>fillPrompt(s.question)}>{s.ordinal ? s.ordinal + ". " : ""}{s.label}</button>)}</div>:null}
      {t.error&&<p role="alert" className="text-red-700">{t.error}</p>}
     </div>)}
     {pending&&<p role="status">正在查詢…</p>}
     {error&&<p role="alert" className="text-red-700">{error}</p>}
    </div>
    <details className="chat-prompts" open={prompts} onToggle={e=>{if(e.currentTarget.open!==prompts)setPrompts(e.currentTarget.open)}}><summary>常用問題</summary>
     <div>{(manager?managerQuestions:staffQuestions).map(question=><button type="button" key={question}
      className="secondary" disabled={busy||askClear} onClick={()=>fillPrompt(question)}>{question}</button>)}</div>
    </details>
    <form onSubmit={e=>{e.preventDefault();void send(input);}} aria-busy={busy}>
     <label htmlFor="chat-question" className="sr-only">輸入問題</label>
     <input ref={composer} id="chat-question" aria-describedby="chat-input-hint" placeholder={composerHint} maxLength={500} value={input} onChange={e=>setInput(e.target.value)}/>
     <button disabled={busy||askClear||!input.trim()}>送出</button>
    </form>
    <footer>
     <span id="chat-input-hint" className="chat-input-hint">{input.length}/500</span>
     {away&&<button type="button" className="secondary" onClick={bottom}>返回最新訊息</button>}
     {pending&&<button type="button" className="secondary" onClick={()=>{stop();setError('已停止等待，問題已保留。請先確認草案狀態，再決定是否重新送出。');}}>停止等待</button>}
     {!askClear?<button ref={clearTrigger} type="button" className="secondary" disabled={busy||(!turns.length&&!input.trim())} onClick={()=>setAskClear(true)}>清除對話</button>:<div className="chat-clear-confirm" role="group" aria-label="確認清除對話"><p>清除本次對話及輸入內容。已確認的業務紀錄不會復原。{manager?'未確認的管理者草案不會在此執行；本對話的未套用聊天排程預覽會取消。':'未送出的照護草案將取消。'}</p><button type="button" disabled={busy} onClick={()=>void clearConversation()}>{clearing?'清除中…':'確認清除'}</button><button ref={keepClear} type="button" className="secondary" disabled={clearing} onClick={dismissClear}>保留對話</button></div>}
    </footer>
   </div>
  </dialog>
 </>;
}
