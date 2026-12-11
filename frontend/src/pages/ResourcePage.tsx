import {useStored,smartRequest,type Check} from '../components/common/smartState';
import {Users,ClipboardCheck,Clock3,TriangleAlert} from 'lucide-react';

import { useEffect, useMemo, useRef, useState } from 'react';
import {useChatPageContext} from '../components/common/chatPageContext';
import {Link,useLocation,useSearchParams} from 'react-router-dom';
import { useMutation, useQuery, useQueryClient, type UseQueryResult } from '@tanstack/react-query';
import { api, ApiError, type ResourceImpact, type ResourceImpactDay, type ResourceImpactTask, type ResourceImpactPreview, type LeaveDispositionTask, type SchedulePlanFeedback, type AmendmentPreview, type AmendmentRequest, type Placement, type Plan, type SchedulePreviewRequest, type ScheduleStrategy, type SchedulePriorityPolicy, type Staff, type StaffLeave, type WeeklyShift, type WeeklyTask } from '../services/api';
import { ErrorView } from '../components/common/States';
import TouchDragHandle,{type TouchSlot} from '../components/common/TouchDragHandle';
import LeaveEditor,{EmployeeEditorDialog} from '../components/common/LeaveEditor';
import ScheduleCalendar, {priorityName} from '../components/common/ScheduleCalendar';
import { addDays, formatTaipeiDateTime, gridTime, lunchBreak, taipeiToday, timeGrid } from '../components/common/scheduleDates';
import TaskPhotos from '../components/common/TaskPhotos';
import AmendmentPhotos from '../components/common/AmendmentPhotos';
import AmendmentCard from '../components/common/AmendmentCard';
import {displayTaskLabel,healthTaskLabels,reportText} from '../components/common/taskPresentation';

function clinicalDateSummary(record:Record<string,unknown>|null):string {
 if(!record)return '尚無紀錄';
 const parts:string[]=[];
 for(const [key,label] of [['administered_date','施打日期'],['completed_date','驅蟲完成日期'],['next_due_date','下次應施打日期']] as const){if(typeof record[key]==='string')parts.push(label+'：'+record[key]);}
 return parts.join('；')||'日期待核對';
}
function scheduleChangeSummary(item:unknown):string {
 if(!item||typeof item!=='object'||!('before' in item)||!('after' in item))return '排程資料待核對';
 const before=item.before as Record<string,unknown>|null,after=item.after as Record<string,unknown>|null;
 if(!before||!after||typeof before.label!=='string')return '排程資料待核對';
 return `${displayTaskLabel(before.label)}：期限 ${String(before.due??'未設定')} → ${String(after.due??'未設定')}；原指派 ${before.day??'未指派'}，更正後待重新安排`;
}


const skills = [
 ['health:observation','健康觀察'],['health:veterinary','獸醫醫療'],
 ['admin:records','行政紀錄'],['adoption:followup','送養追蹤'],
];

const impactRules:Record<string,string>={'SCHEDULE.MISSING_STAFF':'找不到現行員工','SCHEDULE.SKILL':'技能不符','SCHEDULE.ATTENDANCE':'未出勤','SCHEDULE.SHIFT':'指派時間超出班表或缺少時段','SCHEDULE.BREAK':'與休息時間重疊','SCHEDULE.LEAVE':'與請假時段重疊','SCHEDULE.ELIGIBILITY':'任務資格不符','SCHEDULE.EARLIEST':'早於最早可安排日期','SCHEDULE.OVERLAP':'與既有任務重疊','SCHEDULE.DAILY_CAPACITY':'當日總工時超額（相關工作，非逐項必須移除）'};
const hours=(quarters:number|null|undefined)=>quarters===null||quarters===undefined?'未提供':(quarters/4).toFixed(2)+'h';
type SettingInput={kind:'staff';value:Staff}|{kind:'shift';value:WeeklyShift};
type SettingPreview={input:SettingInput;preview:ResourceImpactPreview};
function canAutoSaveStaff(result:SettingPreview){
 const p=result.preview;
 return result.input.kind==='staff'&&!p.write_blocker&&p.impact.affected_task_count===0&&p.impact.over_capacity_day_count===0&&p.impact.affected_tasks.length===0&&p.impact.daily.length>0&&p.impact.daily.every(d=>typeof d.capacity_quarters==='number'&&Number.isFinite(d.capacity_quarters)&&d.capacity_quarters>=0&&d.over_capacity_quarters===0);
}
type PendingPlacement={id:string;body:Parameters<typeof api.place>[1]};
function projectPlacement(tasks:WeeklyTask[],pending:PendingPlacement|undefined):WeeklyTask[]{
 if(!pending)return tasks;
 const {id,body}=pending;
 return tasks.map(t=>{
  if(t.task_id!==id||t.state!=='pending')return t;
  if(body.staff_id===null)return {...t,staff_id:null,day:null,start_time:null,end_time:null,locked:0,reason:null};
  if(!body.day||!body.start_time)return t;
  return {...t,staff_id:body.staff_id,day:body.day,start_time:body.start_time,end_time:gridTime(timeGrid(body.start_time)+t.hours*4),locked:body.locked?1:0,reason:null};
 });
}

type PlacementCheck=(start:number)=>string;
function makePlacementChecker(task:WeeklyTask,shift:WeeklyShift|undefined,date:string,assignments:WeeklyTask[],today:string):PlacementCheck {
 if(!task.is_active||task.state!=='pending'||(task.day&&task.day<today))return ()=>'僅可移動尚未執行的在所動物任務';
 if(date<today)return ()=>'歷史排程只供查閱';
 if(date<task.earliest)return ()=>'不可早於任務最早可安排日期';
 if(!shift?.attending)return ()=>'員工未出勤';
 if(shift.leave?.full_day)return ()=>'員工全日請假';
 if(!shift.skills.includes(task.skill))return ()=>'技能不符';
 const length=task.hours*4, begin=timeGrid(shift.shift_start), end=timeGrid(shift.shift_end), capacity=shift.daily_capacity_hours;
 if(!Number.isInteger(length)||length<=0||!Number.isInteger(begin)||!Number.isInteger(end)||begin<0||end>96||begin>=end||typeof capacity!=='number'||!Number.isFinite(capacity)||capacity<0||!Array.isArray(shift.break_windows))return ()=>'班表資料尚未確認';
 const breaks=shift.break_windows.map(([lo,hi])=>[timeGrid(lo),timeGrid(hi)]);
 if(breaks.some(([lo,hi])=>!Number.isInteger(lo)||!Number.isInteger(hi)||lo<begin||hi>end||lo>=hi))return ()=>'班表資料尚未確認';
 const assigned=assignments.filter(t=>t.task_id!==task.task_id&&t.state!=='cancelled');
 if(assigned.some(t=>!t.start_time||!t.end_time||!Number.isInteger(t.hours*4)||t.hours<=0||!Number.isInteger(timeGrid(t.start_time))||!Number.isInteger(timeGrid(t.end_time))||timeGrid(t.end_time)<=timeGrid(t.start_time)))return ()=>'既有任務時段尚未確認';
 const used=assigned.reduce((total,t)=>total+t.hours*4,0);
 const occupied=assigned.map(t=>[timeGrid(t.start_time),timeGrid(t.end_time)]);
 return start=>{
  if(!Number.isInteger(start)||start<begin||start+length>end)return '超出上下班時間';
  const finish=start+length;
  if(shift.leave?.intervals.some(([lo,hi])=>start<timeGrid(hi)&&finish>timeGrid(lo)))return '與請假時段重疊';
  if(start<lunchBreak[1]&&finish>lunchBreak[0])return '11:30–13:30 休息時間，暫停派工';
  if(breaks.some(([lo,hi])=>start<hi&&finish>lo))return '與休息時間重疊';
  if(occupied.some(([lo,hi])=>start<hi&&finish>lo))return '與既有任務重疊';
  if(length+used>capacity*4)return '超出每日可用工時';
  return '';
 };
}
function placementSlots(check:PlacementCheck){return Array.from({length:96},(_,i)=>i).filter(i=>!check(i)).map(gridTime);}
class PlacementFailure extends Error {
 constructor(public readonly phase:'preview'|'write',public readonly original:unknown){super(original instanceof Error?original.message:String(original));this.name='PlacementFailure';}
}
async function persistPlacement({id,body}:PendingPlacement){
 let proposed:Awaited<ReturnType<typeof api.previewPlacement>>;
 try{proposed=await api.previewPlacement(id,body);if(!proposed.application_available)throw Error(proposed.blockers.map(b=>b.reason).join('；')||'目前無法指派');}
 catch(error){throw new PlacementFailure('preview',error);}
 try{return await api.place(id,{...body,expected_preview:proposed.preview_version});}
 catch(error){throw new PlacementFailure('write',error);}
}
function placementFailureNotice(error:unknown){
 if(error instanceof PlacementFailure){
  if(error.phase==='preview'||(error.original instanceof ApiError&&[400,401,403,404,409,422].includes(error.original.status)))return '指派未儲存，已恢復原畫面。';
 }
 return '指派結果尚未確認，已取消暫時畫面；請核對目前指派再操作。';
}
function ImpactSummary({impact,before,onTask,onlyConflicts=false}:{impact:ResourceImpact;before?:ResourceImpactDay[];onTask?:(task:ResourceImpactTask)=>void;onlyConflicts?:boolean}){
 const [filter,setFilter]=useState('');
 const rules=(task:ResourceImpactTask)=>task.rule_ids.map(r=>impactRules[r]??r);
 const matches=(value:string)=>value.toLowerCase().includes(filter.trim().toLowerCase());
 const visible=impact.affected_tasks.filter(t=>matches([t.staff_name,t.staff_id,t.day,t.task_id,t.animal_name,t.label,displayTaskLabel(t.label),...rules(t)].join(' ')));
 const affectedKeys=new Set(impact.affected_tasks.map(t=>t.staff_id+':'+t.day));
 const rows=impact.daily.filter(r=>(!onlyConflicts||r.over_capacity_quarters===null||!!r.over_capacity_quarters||affectedKeys.has(r.staff_id+':'+r.day))&&matches([r.staff_name,r.staff_id,r.day,r.over_capacity_quarters?'工時超額':''].join(' ')));
 const beforeMap=new Map(before?.map(r=>[r.staff_id+':'+r.day,r]));
 const candidates=impact.candidates.filter(c=>matches([c.animal_name,c.label,displayTaskLabel(c.label),c.skill,...c.workers.map(w=>w.staff_name)].join(' ')));
 return <div className="space-y-2 resource-impact-summary">
  <p>分析範圍：{impact.analysis_start} 至 {impact.analysis_end}（{impact.analysis_days.length} 個日期；現有任務，歷史指派不包含在內）</p>
  <div className="ux-stats"><span>受影響未完成任務 <b>{impact.affected_task_count}</b></span><span>工時超額員工日 <b>{impact.over_capacity_day_count}</b></span></div>
  <p className="muted">同一工作可能有多個原因；任務數與工時缺口不能相加。已完成工作僅計入占用；不會因分析自動變更指派。</p>
  <label>篩選員工、日期、任務或原因<input aria-label="篩選資源影響" value={filter} onChange={e=>setFilter(e.target.value)}/></label>
  <details open={!onlyConflicts}><summary>每日有效容量及占用（{rows.length} 筆）</summary>
   <ul className="space-y-2">{rows.map(r=>{const prior=beforeMap.get(r.staff_id+':'+r.day);return <li key={r.staff_id+':'+r.day}>
    <strong>{r.staff_name??'員工 #'+r.staff_id} · {r.day}</strong><p>有效容量：{prior?hours(prior.capacity_quarters)+' → ':''}{hours(r.capacity_quarters)}；已占用：{hours(r.occupied_quarters)}；剩餘：{hours(r.remaining_quarters)}；超額：{hours(r.over_capacity_quarters)}</p>
    <small>已完成占用 {hours(r.completed_quarters)} · 進行中占用 {hours(r.in_progress_quarters)}</small>
   </li>})}</ul>
  </details>
  {visible.length>0&&<ul className="space-y-2">{visible.map(t=><li className="weekly-task amendment-task-card" key={t.task_id} data-impact-task-id={t.task_id}><strong>{t.day} · {t.animal_name} #{t.animal_id} · {displayTaskLabel(t.label)}</strong>
   <p>{t.staff_name??'員工 #'+t.staff_id} · {skills.find(([key])=>key===t.skill)?.[1]??t.skill} · {hours(t.quarters)} · {t.start_time??'未提供'}–{t.end_time??'未提供'}</p>
   <p>{t.state==='in_progress'?'進行中':'未開始'}{t.locked?' · 已鎖定':''}{t.fixed?' · 不可自動移動':''}</p><p>{rules(t).join('；')}</p>
   {onTask&&<button type="button" className="secondary" onClick={()=>onTask(t)}>查看此受影響任務</button>}
  </li>)}</ul>}
  {visible.length===0&&<p>{impact.affected_task_count?'目前篩選無相符任務。':'此分析範圍未發現未完成指派限制衝突。'}</p>}
  <details><summary>候選待辦與可用資源（{candidates.length} 項）</summary>
   <p className="muted">只檢查指定候選日期內的個別任務、技能、剩餘容量及不衝突的時段。不是所有任務同時可安排的證明。</p>
   <ul className="space-y-2">{candidates.map(c=><li key={c.task_id}><strong>{c.animal_name} · {displayTaskLabel(c.label)} · {hours(c.quarters)}</strong><p>最早 {c.earliest} · 期限 {c.due??'未指定'}</p>
    {!c.workers.some(w=>w.compatible_days.length>0)&&<p>{c.workers.some(w=>w.unknown_time_days?.length)?'部分既有指派時間不完整，尚無可確認的候選；請先核對。':'候選範圍內未找到符合技能、容量、時段及期限的員工。'}</p>}
    <ul>{c.workers.map(w=><li key={w.staff_id}>{w.staff_name}：{w.skill_qualified?'技能符合':'技能不符'}；符合期限日期中最大剩餘 {hours(w.max_remaining_quarters)}；{w.compatible_days.length?'有個別可用時段：'+w.compatible_days.join('、'):w.unknown_time_days?.length?'合適時段尚未確認':'未找到合適時段'}{w.unknown_time_days?.length?'；既有指派時段未知：'+w.unknown_time_days.join('、'):''}</li>)}</ul>
   </li>)}</ul>
  </details>
  <details><summary>分析診斷</summary><p>檢查既有指派 {impact.checked_assignment_count}；候選檢查 {impact.candidate_checks}；求解器呼叫 {impact.solver_calls}；分析 {impact.elapsed_ms} ms。候選日期：{impact.candidate_days.join('、')||'無'}。</p></details>
 </div>
}

const isPendingAmendment=(a:AmendmentRequest)=>['pending','awaiting_impact'].includes(a.status);

export default function ResourcePage({settingsOnly=false}:{settingsOnly?:boolean}) {
 const qc = useQueryClient();
 const requests=useQuery({queryKey:['report-amendments','admin'],queryFn:api.amendments,refetchInterval:15000,enabled:!settingsOnly});
 const [params]=useSearchParams();
 const initialAnimal=params.get('animal')??'';
 const [animalSearch,setAnimalSearch]=useState('');
 const [animalChoice,setAnimalChoice]=useState(initialAnimal);
 const animalOptions=useQuery({queryKey:['animals','resource-picker',animalSearch],queryFn:()=>api.animals(animalSearch,'','',0,100),enabled:animalSearch.trim().length>0});
 const [day,setDay]=useStored('resource-day',taipeiToday());
 const [view,setView]=useState<'day'|'week'>('week');
 const strategy:ScheduleStrategy='global';
 const [settingsTab,setSettingsTab]=useState<'employees'|'leave'>('employees');
 const [staffFilter,setStaffFilter]=useState('');
 const [leaveStaff,setLeaveStaff]=useState<number>();
 const [leaveEditor,setLeaveEditor]=useState<WeeklyShift>();
 const [leaveImpact,setLeaveImpact]=useState<{leave:StaffLeave;affected:LeaveDispositionTask[]}>();
 const [priorityPolicy,setPriorityPolicy]=useStored<SchedulePriorityPolicy>('resource-priority-policy','coverage_first');
 const previewInFlight=useRef(false);
 const pendingPolicy=useRef<SchedulePriorityPolicy>();
 const calendarHeading=useRef<HTMLHeadingElement>(null);
 const {hash}=useLocation();
 useEffect(()=>{
  if(settingsOnly||hash!=='#schedule-calendar')return;
  const frame=requestAnimationFrame(()=>{
   calendarHeading.current?.focus({preventScroll:true});
   calendarHeading.current?.scrollIntoView({block:'start'});
  });
  return ()=>cancelAnimationFrame(frame);
 },[hash,settingsOnly]);
 const cancelledPreview=useRef(false);
 const applyInFlight=useRef(false);
 const [worker,setWorker]=useState<number>();
 const [search,setSearch]=useState('');
 const [poolTab,setPoolTab]=useState<'pending'|'derived'|'done'>('pending');
 const [eligibleOnly,setEligibleOnly]=useState(false);
 const [plans,setPlans]=useStored<Record<string,Plan>>('resource-plans',{});
 const [savedPlans,setSavedPlans]=useStored<Record<string,boolean>>('resource-saved-plans',{});
 const [planFeedback,setPlanFeedback]=useStored<Record<string,SchedulePlanFeedback>>('resource-plan-feedback',{});
 const plan=plans[day];
 const setPlan=(value:Plan|undefined)=>setPlans(p=>{const next={...p};if(value)next[day]=value;else delete next[day];return next});
 const [selected,setSelected]=useState<WeeklyTask>();
 useChatPageContext({page:'resources',selected_date:selected?.day??day,task_id:selected?.task_id,animal_id:selected?.animal_id,intake_date:selected?.intake_date??undefined,filters:{pool:poolTab}});
 const nativeDrag=!window.matchMedia('(pointer:coarse)').matches;
 const [mobile,setMobile]=useState(()=>window.matchMedia('(max-width:680px)').matches);
 useEffect(()=>{const media=window.matchMedia('(max-width:680px)');const changed=()=>setMobile(media.matches);
  media.addEventListener('change',changed);return()=>media.removeEventListener('change',changed);},[]);
 const [destination,setDestination]=useState({staff_id:0,day:'',start_time:'09:00',locked:true});
 const [shift,setShift]=useState<WeeklyShift>();
 const [staffSettings,setStaffSettings]=useState<Staff>();
 const [settingPreview,setSettingPreview]=useState<SettingPreview>();
 useEffect(()=>{
  if(!settingsOnly||!(staffSettings||shift||leaveEditor||settingPreview))return;
  const warn=(e:BeforeUnloadEvent)=>{e.preventDefault();e.returnValue='';};
  const navGuard=(e:MouseEvent)=>{const link=e.target instanceof Element?e.target.closest<HTMLAnchorElement>('[data-shelter-navigation] a'):null;
   if(!link||link.pathname===window.location.pathname)return;
   if(settingsLock.current||!window.confirm('取消未儲存的設定？')){e.preventDefault();e.stopPropagation();}
  };
  window.addEventListener('beforeunload',warn);document.addEventListener('click',navGuard,true);
  return()=>{window.removeEventListener('beforeunload',warn);document.removeEventListener('click',navGuard,true);};
 },[settingsOnly,staffSettings,shift,leaveEditor,settingPreview]);
 const [settingsFeedback,setSettingsFeedback]=useState('');
 const [savedSetting,setSavedSetting]=useState<{staffId:number;day?:string;message:string}>();
 const settingsLock=useRef(false);
 const autoSavingStaff=useRef(false);
 const [dragged,setDragged]=useState<WeeklyTask>();
 const dragTaskId=useRef<string>();
 const moveLock=useRef(false);
 const [pendingPlacement,setPendingPlacement]=useState<PendingPlacement>();
 const endDrag=()=>{dragTaskId.current=undefined;setDragged(undefined);};
 const [notice,setNotice]=useState('');
 const [dropIssue,setDropIssue]=useState('');
 const detailRef=useRef<HTMLElement>(null);
 const selectionTrigger=useRef<HTMLElement|null>(null);
 const closeSelection=()=>{setSelected(undefined);const trigger=selectionTrigger.current;selectionTrigger.current=null;
  requestAnimationFrame(()=>{if(trigger?.isConnected)trigger.focus({preventScroll:true});});};
 useEffect(()=>{if(selected)detailRef.current?.focus({preventScroll:mobile});},[selected?.task_id,mobile]);
 const week=useQuery({queryKey:['schedule-week',day],queryFn:()=>api.week(day),refetchInterval:dragged?false:15000,refetchOnWindowFocus:!dragged});
 const outsideWeek=Boolean(!mobile&&selected&&destination.day>=taipeiToday()&&destination.day>=selected.earliest&&week.data&&!week.data.days.includes(destination.day));
 const destinationWeek=useQuery({queryKey:['schedule-week',destination.day],queryFn:()=>api.week(destination.day),enabled:outsideWeek,refetchOnWindowFocus:false});
 useEffect(()=>{if(!selected||!week.data)return;const latest=week.data.tasks.find(t=>t.task_id===selected.task_id);
  if(latest!==selected)setSelected(latest);},[week.data,selected?.task_id]);
 const currentImpact=useQuery({queryKey:['resource-impact'],queryFn:()=>api.resourceImpact(),enabled:settingsOnly&&settingsTab==='leave'&&!!week.data,refetchInterval:settingsOnly&&settingsTab==='leave'?15000:false,refetchOnWindowFocus:settingsOnly&&settingsTab==='leave'});
 const savedImpact=useQuery({queryKey:['resource-impact',savedSetting?.staffId,savedSetting?.day],queryFn:()=>api.resourceImpact({staffId:savedSetting!.staffId,day:savedSetting!.day}),enabled:!!savedSetting});
 const refresh=async()=>{await qc.invalidateQueries({queryKey:['animals']});await qc.invalidateQueries({queryKey:['care-corrections']});await qc.invalidateQueries({queryKey:['care-facts']});await qc.invalidateQueries({queryKey:['schedule-week']});await qc.invalidateQueries({queryKey:['resource-overview']});await qc.invalidateQueries({queryKey:['tasks']});await qc.invalidateQueries({queryKey:['animal-photos']});await qc.invalidateQueries({queryKey:['resource-impact']});};
 const preview=useMutation({
  mutationFn:({request}:{request:SchedulePreviewRequest;previousId:string|null|undefined;previousOrigin:Plan['origin']})=>api.previewWeek(request.day,request),
  onSuccess:(value,{request,previousId,previousOrigin})=>setPlans(current=>{
   if(cancelledPreview.current)return current;
   const existing=current[request.day];
   // A Chatbot handoff may arrive while the GUI request is in flight.
   if(existing?.plan_id!==previousId||existing?.origin!==previousOrigin)return current;
   return {...current,[request.day]:{...value,gui_request:request}};
  }),
  onSettled:()=>{previewInFlight.current=false;pendingPolicy.current=undefined;}
 });
 const startPreview=(policy:SchedulePriorityPolicy)=>{
  if(applyInFlight.current||apply.isPending||cancelPreview.isPending)return;
  if(previewInFlight.current){
   if(pendingPolicy.current===policy&&!cancelledPreview.current){cancelledPreview.current=true;setNotice('已取消本次重新派工；不會套用計算結果。');}
   return;
  }
  if(plan?.gui_request?.priorityPolicy===policy&&plan.origin!=='chat'&&(!plan.plan_id||!savedPlans[plan.plan_id])&&(!plan.plan_id||!['stale','unknown','cancelled'].includes(planFeedback[plan.plan_id]??''))){
   setPlan(undefined);setNotice('已取消重新派工預覽，原有派工不變。');return;
  }
  setPriorityPolicy(policy);
  cancelledPreview.current=false;pendingPolicy.current=policy;previewInFlight.current=true;
  setNotice('');apply.reset();
  preview.mutate({request:{day,strategy,priorityPolicy:policy},previousId:plan?.plan_id,previousOrigin:plan?.origin});
 };
 const apply=useMutation({mutationFn:api.applyWeek,onSuccess:async(_,id)=>{setSavedPlans(p=>({...p,[id]:true}));await refresh();},onError:(error,id)=>setPlanFeedback(p=>({...p,[id]:error instanceof ApiError&&error.status===409?'stale':'unknown'})),onSettled:()=>{applyInFlight.current=false;}});
 const cancelPreview=useMutation({mutationFn:api.cancelChatPreview,onSuccess:(result,id)=>{setPlanFeedback(p=>({...p,[id]:result.status==='cancelled'?'cancelled':'unknown'}));setPlans(p=>Object.fromEntries(Object.entries(p).filter(([,value])=>value.plan_id!==id)));},onError:(_,id)=>setPlanFeedback(p=>({...p,[id]:'unknown'}))});
 // A visual projection never overwrites the server snapshot; discard it on error.
 const refreshPlacement=async()=>{
  await Promise.all([qc.invalidateQueries({queryKey:['schedule-week']},{throwOnError:true}),qc.invalidateQueries({queryKey:['resource-overview']}),qc.invalidateQueries({queryKey:['resource-impact']}),qc.invalidateQueries({queryKey:['tasks']})]);
 };
 const move=useMutation({mutationFn:persistPlacement,
  onSuccess:async(_,variables)=>{setSelected(undefined);try{await refreshPlacement();setNotice(variables.body.staff_id===null?'已取消指派，工時已釋放':'已儲存指派');}catch{setNotice('指派已儲存，但畫面尚未同步，請重新查詢。');}},
  onError:async(error)=>{setPendingPlacement(undefined);setNotice(placementFailureNotice(error));await refreshPlacement().catch(()=>{});},
  onSettled:()=>{setPendingPlacement(undefined);moveLock.current=false;}});
 const submitMove=(id:string,body:Parameters<typeof api.place>[1])=>{if(moveLock.current||move.isPending)return;moveLock.current=true;setPendingPlacement({id,body});setNotice('正在儲存指派…');move.mutate({id,body});};
 const create=useMutation({mutationFn:async(body:Parameters<typeof api.createWeeklyTask>[0])=>{const check=await smartRequest<Check>('/check',body);if(!check.ok)throw Error(check.issues.join('；'));return api.createWeeklyTask(body)},onSuccess:async()=>{setPoolTab('pending');await refresh();}});
 const resolve=useMutation({mutationFn:api.resolveIssue,onSuccess:async()=>{setSelected(undefined);await refresh();}});
 const careFacts=useQuery({queryKey:['care-facts'],queryFn:api.careFacts,refetchInterval:15000});
 const voidClinical=useMutation({mutationFn:async(id:string)=>{
  const p=await api.clinicalVoidPreview(id);
  if(p.blockers.length)throw Error('尚須核對：'+p.blockers.join('、'));
  const records=p.records.map(r=>JSON.stringify(r.record)).join('\n');
  const tasks=p.cancellations.map(c=>c.task.label+' '+c.task.task_id).join('\n');
  if(!window.confirm('確認實際照護未發生？誤報紀錄將移出有效清單，保留不可修改的原始歷史。原回報仍須另行核准更正。\n'+records+'\n取消專屬待辦：'+tasks+'\n欄位變更：'+JSON.stringify(p.clinical_changes)))return null;
  const reason=window.prompt('填寫作廢原因');if(!reason?.trim())return null;
  const evidence=window.prompt('填寫未實際施作之核對依據');if(!evidence?.trim())return null;
  return api.voidClinicalRecord(id,{reason,evidence_reference:evidence,fingerprint:p.fingerprint,idempotency_key:crypto.randomUUID()});
 },onSuccess:async(data)=>{if(data){setNotice('誤報醫療紀錄已作廢並保存歷史；原回報仍須另行核准更正。');await qc.invalidateQueries({queryKey:['care-facts']});await refresh();}}});
 const amendClinical=useMutation({mutationFn:async(id:string)=>{
  const records=(await api.clinicalRecords(id)).filter(r=>r.matches&&r.verified&&r.record);
  if(!records.length)throw Error('沒有可核對的專屬醫療紀錄');
  const selected=records.length===1?records[0]:(()=>{
   const choice=window.prompt('請選擇紀錄編號：\n'+records.map((r,i)=>`${i+1}. ${r.table==='vaccination_records'?'疫苗':'驅蟲'} ${String(r.record?.administered_date??r.record?.completed_date??'')}`).join('\n'));
   if(choice===null)return undefined;
   if(!/^\d+$/.test(choice)||!records[Number(choice)-1])throw Error('請選擇有效紀錄編號');
   return records[Number(choice)-1];
  })();
  if(!selected)return null;
  const day=window.prompt('請填寫正確照護日期（YYYY-MM-DD）',String(selected.record?.administered_date??selected.record?.completed_date??''));
  if(!day)return null;
  const input={table:selected.table,key:selected.key,new_date:day.trim()};
  const preview=await api.clinicalDatePreview(id,input);
  if(preview.blockers.length)throw Error('尚有相關派工或回報須先核對：'+preview.blockers.join('、'));
  if(!window.confirm('更正照護日期，不代表重新施作。\n原紀錄：'+JSON.stringify(preview.before)+'\n新紀錄：'+JSON.stringify(preview.after)+'\n年度派工變更（原指派將釋放）：'+JSON.stringify(preview.schedule_changes)))return null;
  const reason=window.prompt('填寫更正原因');if(!reason?.trim())return null;
  const evidence=window.prompt('填寫核對依據或紀錄編號');if(!evidence?.trim())return null;
  return api.amendClinicalDate(id,{...input,reason,evidence_reference:evidence,fingerprint:preview.fingerprint,idempotency_key:crypto.randomUUID()});
 },onSuccess:async(data)=>{if(data){await qc.invalidateQueries({queryKey:['care-facts']});await refresh();}}});
 const reviewFact=useMutation({mutationFn:async({id,decision}:{id:string;decision:string})=>{
  const p=await api.careFactPreview(id);
  if(!p.allowed.includes(decision))throw Error(p.blocked_reason??'此事實目前不能採用指定處理方式');
  const detail=p.impact.tasks.map(t=>t.label+' '+t.state).join('\n');
  if(!window.confirm('核對照護事實，不會刪除醫療紀錄或直接重開任務。\n'+detail))return null;
  const reason=window.prompt('填寫核對原因');if(!reason?.trim())return null;
  const evidence=window.prompt('填寫核對依據或紀錄編號');if(!evidence?.trim())return null;
  return api.reviewCareFact(id,{decision,reason,evidence_reference:evidence,fingerprint:p.fingerprint,idempotency_key:crypto.randomUUID()});
 },onSuccess:async(data)=>{if(data){await qc.invalidateQueries({queryKey:['care-facts']});await refresh();}}});
 const reverse=useMutation({mutationFn:({id,action}:{id:string;action:'reset_start'|'reopen_issue'})=>action==='reopen_issue'?api.reopenIssue(id):api.taskEvent(id,{event:'reset_start'}),onSuccess:async()=>{setSelected(undefined);await refresh();}});
 const event=useMutation({mutationFn:({id,date}:{id:string;date?:string})=>api.taskEvent(id,date?{event:'delay',earliest:date}:{event:'start'}),onSuccess:async()=>{setSelected(undefined);await refresh();}});
 const previewSetting=useMutation({mutationFn:async(input:SettingInput)=>({input,preview:await (input.kind==='staff'?api.previewStaffImpact(input.value):api.previewShiftImpact(input.value))}),
  onSuccess:result=>{if(canAutoSaveStaff(result)){autoSavingStaff.current=true;saveSetting.mutate(result);}else setSettingPreview(result);},onError:()=>setSettingsFeedback('影響分析未成功；設定尚未儲存。'),onSettled:()=>{if(!autoSavingStaff.current)settingsLock.current=false;}});
 const saveSetting=useMutation({mutationFn:async(request:SettingPreview)=>{
  const {input}=request;
  const {preview}=request;
  if(input.kind==='shift'){await api.saveShift(input.value,preview.preview_version);return {staffId:input.value.id,day:input.value.day,message:'員工班表設定已儲存。'};}
  const staff=input.value.id?await api.updateStaff(input.value.id,input.value,preview.preview_version):await api.addStaff(input.value,preview.preview_version);
  return {staffId:staff.id,message:input.value.id?'員工設定已儲存。':'員工已新增。'};
 },onSuccess:async result=>{if(autoSavingStaff.current){setSavedSetting(undefined);setSettingsFeedback(result.message);}else{setSavedSetting(result);setSettingsFeedback(result.message+' 任務尚未自動重排。');}setSettingPreview(undefined);setStaffSettings(undefined);setShift(undefined);setLeaveEditor(undefined);await refresh().catch(()=>{});},
 onError:error=>{setSettingPreview(undefined);setSettingsFeedback(error instanceof ApiError&&error.status>=400&&error.status<500?'設定尚未儲存，請核對原因並重新預覽。':'設定儲存結果尚未確認，請重新查詢目前設定；不要直接重試。');},
 onSettled:()=>{autoSavingStaff.current=false;settingsLock.current=false;}});
 const settingsBusy=previewSetting.isPending||saveSetting.isPending;
 const leaveChange=useMutation({
  mutationFn:async({leave,disposition}:{leave:StaffLeave;disposition?:'pool'|'auto'})=>{
   if(!leaveEditor)throw Error('請重新開啟請假設定');
   const {id,day}=leaveEditor;
   const preview=await api.previewLeaveImpact(id,day,leave);
   const affected=preview.disposition_tasks??preview.impact.affected_tasks.filter(task=>task.rule_ids.includes('SCHEDULE.LEAVE'));
   if(!disposition&&affected.length)return {leave,affected};
   if(disposition&&leaveImpact&&JSON.stringify(affected)!==JSON.stringify(leaveImpact.affected)){
    return {leave,affected};
   }
   await api.saveLeave(id,day,leave,preview.preview_version,disposition);
  },
  onSuccess:async result=>{
   if(result){setLeaveImpact(result);return;}
   setLeaveImpact(undefined);setLeaveEditor(undefined);setSettingsFeedback('請假設定已儲存。');
   await refresh();
  },
 });
 const saveLeaveDirect=(leave:StaffLeave)=>{if(!leaveChange.isPending)leaveChange.mutate({leave});};
 const requestSetting=(input:SettingInput)=>{if(settingsLock.current||settingsBusy)return;settingsLock.current=true;setSettingPreview(undefined);setSettingsFeedback('');saveSetting.reset();previewSetting.mutate(input);};
 const confirmSetting=()=>{if(!settingPreview||settingPreview.preview.write_blocker||settingsLock.current||settingsBusy)return;settingsLock.current=true;saveSetting.mutate(settingPreview);};
 const editStaffSettings=(value:Staff)=>{setLeaveEditor(undefined);setStaffSettings(value);setShift(undefined);setSettingPreview(undefined);setSettingsFeedback('');};
 const editShiftSettings=(value:WeeklyShift)=>{setLeaveEditor(undefined);setShift(value);setStaffSettings(undefined);setSettingPreview(undefined);setSettingsFeedback('');};
 const cancelSettings=()=>{setStaffSettings(undefined);setShift(undefined);setLeaveEditor(undefined);setLeaveImpact(undefined);setSettingPreview(undefined);setSettingsFeedback('本次設定預覽已取消；未變更正式設定。');};
 const tasks=useMemo(()=>projectPlacement(week.data?.tasks??[],pendingPlacement),[week.data?.tasks,pendingPlacement]);
 const workers=week.data?.workers??[], days=week.data?.days??[];
 const sid=worker??workers[0]?.id;
 const columns=view==='week'?days.map(date=>({day:date,sid,title:date.slice(5)})):workers.map(w=>({day,sid:w.id,title:w.name}));
 const ranges=week.data?.shifts??[];
 const historical=days.length>0&&days[days.length-1]<taipeiToday();
 const matchesSearch=(t:WeeklyTask)=>[t.label,displayTaskLabel(t.label),t.animal_name,t.animal_id].join(' ').toLowerCase().includes(search.trim().toLowerCase());
 const pool=tasks.filter(t=>!t.staff_id&&t.state==='pending'&&t.is_active&&matchesSearch(t));
 const go=(date:string)=>{setDay(date);setShift(undefined);setSettingPreview(undefined);setSelected(undefined);setNotice('');setDropIssue('');};
 const focusedWorker=view==='week'?workers.find(w=>w.id===sid):undefined;
 const eligible=(t:WeeklyTask)=>!eligibleOnly||!focusedWorker||focusedWorker.skills.includes(t.skill);
 const pendingPool=pool.filter(t=>!t.is_derived&&eligible(t));
 const derivedPool=pool.filter(t=>t.is_derived&&eligible(t));
 const completedPool=tasks.filter(t=>t.state==='done'&&matchesSearch(t)&&eligible(t));
 const visiblePool=poolTab==='done'?completedPool:poolTab==='derived'?derivedPool:pendingPool;
 const choose=(t:WeeklyTask,trigger?:HTMLElement)=>{
  if(move.isPending)return;
  selectionTrigger.current=trigger??(document.activeElement instanceof HTMLElement?document.activeElement:null);
  move.reset();setDropIssue('');setNotice('');
  const preferred=t.day??[day,taipeiToday(),t.earliest].sort()[2];
  const eligibleDates=days.filter(d=>d>=taipeiToday()&&d>=t.earliest);
  const destinationDay=mobile?(eligibleDates.includes(preferred)?preferred:eligibleDates[0]??''):preferred;
  setSelected(t);setDestination({staff_id:t.staff_id??sid??0,day:destinationDay,start_time:t.start_time??(mobile?'':'09:00'),locked:t.staff_id===null||Boolean(t.locked)});
 };
 const drop=(id:string,staff_id:number,date?:string,start_time?:string)=>{
  if(id)submitMove(id,{staff_id,day:date,start_time,locked:true});
 };
 const beginDrag=(event:React.DragEvent,task:WeeklyTask)=>{
  if(moveLock.current||move.isPending||dragTaskId.current){event.preventDefault();return;}
  dragTaskId.current=task.task_id;
  event.dataTransfer.setData('text/plain',task.task_id);
  event.dataTransfer.effectAllowed='move';
  setDragged(task);
  setNotice('');
  setDropIssue('');
 };
 // Index once per server task snapshot, not once per grid cell.
 const tasksByShift=useMemo(()=>{
  const index=new Map<string,WeeklyTask[]>();
  for(const t of tasks){if(t.staff_id===null||!t.day||t.state==='cancelled')continue;
   const key=t.staff_id+':'+t.day;const list=index.get(key)??[];list.push(t);index.set(key,list);}
  return index;
 },[tasks]);
 const currentDay=taipeiToday();
 const dragChecks=useMemo(()=>{
  const checks=new Map<string,PlacementCheck>();
  if(dragged)for(const s of ranges)checks.set(s.id+':'+s.day,makePlacementChecker(dragged,s,s.day,tasksByShift.get(s.id+':'+s.day)??[],currentDay));
  return checks;
 },[dragged,ranges,tasksByShift,currentDay]);
 const dropReason=(task:WeeklyTask,shift:WeeklyShift|undefined,date:string,start:number)=>{
  const key=shift?.id+':'+date;
  const check=dragged?.task_id===task.task_id?dragChecks.get(key):undefined;
  return (check??makePlacementChecker(task,shift,date,tasksByShift.get(key)??[],currentDay))(start);
 };
 const touchDrag=(task:WeeklyTask)=>({start:()=>{if(moveLock.current||move.isPending||dragTaskId.current)return false;setSelected(undefined);dragTaskId.current=task.task_id;setDragged(task);setNotice('');setDropIssue('');return true;},finish:(target:TouchSlot|null)=>{if(dragTaskId.current!==task.task_id)return;if(target){const reason=dropReason(task,ranges.find(s=>s.id===target.staffId&&s.day===target.day),target.day,timeGrid(target.start));setDropIssue(reason);if(!reason)drop(task.task_id,target.staffId,target.day,target.start);}endDrag();}});
 const destinationData=outsideWeek?destinationWeek.data:week.data;
 const destinationSlots=useMemo(()=>{
  const result=new Map<number,string[]>();
  if(!selected||!destinationData||!destinationData.days.includes(destination.day))return result;
  const assignedByStaff=new Map<number,WeeklyTask[]>();
  for(const t of destinationData.tasks){if(t.staff_id===null||t.day!==destination.day||t.state==='cancelled')continue;const list=assignedByStaff.get(t.staff_id)??[];list.push(t);assignedByStaff.set(t.staff_id,list);}
  for(const s of destinationData.shifts){if(s.day!==destination.day)continue;const slots=placementSlots(makePlacementChecker(selected,s,destination.day,assignedByStaff.get(s.id)??[],currentDay));if(slots.length)result.set(s.id,slots);}
  return result;
 },[selected,destinationData,destination.day,currentDay]);
 const eligibleWorkers=(destinationData?.workers??[]).filter(w=>destinationSlots.has(w.id));
 const mobileSlots=destinationSlots.get(destination.staff_id)??[];
 const mobileDates=days.filter(d=>d>=currentDay&&(!selected||d>=selected.earliest));
 const mobilePlacementValid=eligibleWorkers.some(w=>w.id===destination.staff_id)&&(!mobile||mobileDates.includes(destination.day))&&mobileSlots.includes(destination.start_time)&&(!outsideWeek||!destinationWeek.isFetching&&!destinationWeek.isError);
 const placement=(p:Placement)=>{
  if(p[0]===null)return '任務池';
  return [workers.find(w=>w.id===p[0])?.name??p[0],p[1],p[2]===null?'':gridTime(p[2])].join(' ');
 };
 const navigating=preview.isPending||apply.isPending||cancelPreview.isPending||move.isPending||reverse.isPending||settingsBusy;
 const requestMismatch=!!plan&&plan.origin!=='chat'&&(!plan.gui_request||plan.gui_request.day!==day||plan.gui_request.strategy!==strategy||plan.gui_request.priorityPolicy!==priorityPolicy);
 const currentFeedback=plan?.plan_id?planFeedback[plan.plan_id]:undefined;
 const failedGuiApply=!!plan&&((apply.isError&&apply.variables===plan.plan_id)||currentFeedback==='stale'||currentFeedback==='unknown'||currentFeedback==='cancelled');
 const diagnostic=plan?.rescheduling;
 const retiredLocalPlan=plan?.gui_request?.strategy==='local'||plan?.strategy==='local'||diagnostic?.scope==='local'||diagnostic?.scope==='global_fallback';
 const planRows=plan?.changes??[];
 const activeUnassigned=tasks.filter(t=>!t.staff_id&&t.state==='pending'&&t.is_active);
 const dayShifts=workers.map(w=>ranges.find(s=>s.id===w.id&&s.day===day));
 const remainingHours=(shift:WeeklyShift|undefined,assigned:number)=>shift?.daily_capacity_hours===undefined?undefined:Math.max(0,shift.daily_capacity_hours-assigned);
 const sumShift=(field:'daily_capacity_hours'|'assignable_hours')=>{
  const values=dayShifts.map(s=>field==='daily_capacity_hours'?s?.daily_capacity_hours:remainingHours(s,(tasksByShift.get(s?.id+':'+day)??[]).reduce((total,t)=>total+t.hours,0)));
  return values.every(v=>typeof v==='number'&&Number.isFinite(v))?values.reduce<number>((sum,v)=>sum+(v??0),0):undefined;
 };
 const assignedHours=workers.reduce((sum,w)=>sum+(tasksByShift.get(w.id+':'+day)??[]).reduce((total,t)=>total+t.hours,0),0);
 const scheduleControls=<div className="shelter-policy"><strong>最佳化政策</strong><div className="shelter-policy-buttons" role="group" aria-label="最佳化政策">
   {([{value:'coverage_first',label:'任務覆蓋率優先'},{value:'urgent_first',label:'緊急任務優先'}] as const).map(({value,label})=><button key={value} type="button" className={priorityPolicy===value?'':'secondary'} aria-pressed={preview.isPending?pendingPolicy.current===value&&!cancelledPreview.current:plan?.origin!=='chat'&&plan?.gui_request?.priorityPolicy===value&&(!plan.plan_id||!savedPlans[plan.plan_id])} disabled={historical||week.isPending||apply.isPending||cancelPreview.isPending||move.isPending||reverse.isPending||settingsBusy||(preview.isPending&&pendingPolicy.current!==value)} onClick={()=>startPreview(value)}>{label}</button>)}
   
  </div></div>;
 const planPanel=<>{plan&&!retiredLocalPlan&&<section className="weekly-plan space-y-2"><h3>任務變動</h3>
     {diagnostic&&<div className="ux-stats"><span>受影響任務 <b>{diagnostic.affected_count??'未提供'}</b></span><span>可移動任務 <b>{diagnostic.movable_count??'未提供'}</b></span><span>擴張任務 <b>{diagnostic.expanded_count??'未提供'}</b></span></div>}
     <div className="ux-stats ux-progress-panel"><span>新指派 <b>{planRows.filter(c=>c.before[0]===null&&c.after[0]!==null).length}</b></span><span>移回任務池 <b>{planRows.filter(c=>c.before[0]!==null&&c.after[0]===null).length}</b></span><span>重新安排 <b>{planRows.filter(c=>c.before[0]!==null&&c.after[0]!==null).length}</b></span></div>
     <div className="ux-comparison"><span>變更任務中未指派數</span><strong>{planRows.filter(c=>c.before[0]===null).length} → {planRows.filter(c=>c.after[0]===null).length}</strong></div>
     <ul>{plan.changes.map(c=><li key={c.task_id}>{c.animal_name} · {displayTaskLabel(c.label)}　{placement(c.before)} → {placement(c.after)} {c.adjustment_reason}</li>)}</ul>
     {!plan.changes.length&&<p>{['OPTIMAL','FEASIBLE','NO_CHANGE'].includes(plan.solver_status)?'沒有排程變動':'尚未取得可儲存方案'}</p>}
     <button title={requestMismatch||failedGuiApply?'請重新預覽後再確認儲存':undefined} disabled={preview.isPending||apply.isPending||cancelPreview.isPending||historical||retiredLocalPlan||requestMismatch||failedGuiApply||!['OPTIMAL','FEASIBLE'].includes(plan.solver_status)||!plan.plan_id||!!savedPlans[plan.plan_id]} onClick={()=>{if(!previewInFlight.current&&!applyInFlight.current&&plan.plan_id&&!retiredLocalPlan&&!requestMismatch&&!failedGuiApply){applyInFlight.current=true;apply.mutate(plan.plan_id);}}}>{plan.plan_id&&savedPlans[plan.plan_id]?'已儲存':'確認儲存'}</button>{' '}
     <button className="secondary" disabled={preview.isPending||apply.isPending||cancelPreview.isPending} onClick={()=>{if(plan.origin==='chat'&&plan.plan_id&&!savedPlans[plan.plan_id])cancelPreview.mutate(plan.plan_id);else setPlan(undefined);}}>取消</button>
    </section>}
</>;
 const changeTab=(tab:typeof settingsTab)=>{if(settingsBusy)return;if((staffSettings||shift||leaveEditor||settingPreview)&&!window.confirm('尚未儲存的設定將取消，確定切換？'))return;if(staffSettings||shift||leaveEditor||settingPreview)cancelSettings();setSettingsTab(tab);};
 if(settingsOnly)return <section className="employee-settings space-y-4">
  <div className="employee-heading"><div><span className="shelter-kicker">TEAM MANAGEMENT</span><h1>員工設定</h1><p className="muted">員工資料及請假集中管理。</p></div></div>
  <div className="shelter-employee-navigation"><div className="employee-tabs" role="group" aria-label="員工設定分頁">{([['employees','員工資料'],['leave','請假管理']] as const).map(([tab,label])=><button type="button" key={tab} aria-pressed={settingsTab===tab} disabled={settingsBusy||preview.isPending||apply.isPending} onClick={()=>changeTab(tab)}>{label}</button>)}</div>
  </div>
  <div className="panel employee-date"><label>檢視日期<input type="date" value={day} disabled={navigating} onChange={e=>{if(!e.target.value)return;if((staffSettings||shift||leaveEditor||settingPreview)&&!window.confirm('取消未儲存的設定？'))return;cancelSettings();go(e.target.value);}}/></label><button type="button" className="secondary" disabled={navigating} onClick={()=>{if((staffSettings||shift||leaveEditor||settingPreview)&&!window.confirm('取消未儲存的設定？'))return;cancelSettings();go(taipeiToday());}}>今天</button></div>
  {week.isLoading&&<p role="status">載入員工資料中…</p>}{week.error&&<ErrorView error={week.error}/>}
  {settingsTab==='employees'&&<section className="panel space-y-3">   <div className="employee-heading"><div><h2>員工資料</h2><p className="muted">管理技能、預設工作時間與指定日期班表。</p></div></div><label>搜尋員工<input value={staffFilter} onChange={e=>setStaffFilter(e.target.value)} placeholder="姓名或技能"/></label><div className="employee-list">{workers.filter(w=>[w.name,...w.skills,...w.skills.map(k=>skills.find(([key])=>key===k)?.[1])].join(' ').toLowerCase().includes(staffFilter.toLowerCase())).map(w=><article className="employee-item" key={w.id}><div><strong>{w.name}</strong><p>{w.shift_start}–{w.shift_end} · {w.weekly_hours}h / 週</p><p className="muted">{w.skills.map(k=>skills.find(([key])=>key===k)?.[1]??k).join('、')||'未設定技能'}</p></div><button type="button" className="secondary" disabled={settingsBusy} onClick={()=>editStaffSettings(w)}>編輯 {w.name}</button></article>)}</div><div className="weekly-toolbar">
    <button type="button" className="secondary" disabled={settingsBusy} onClick={()=>editStaffSettings({id:0,profile_id:1,name:'',skills:[],available_hours:8,scheduled_hours:0,attending:true,weekly_hours:40,shift_start:'09:00',shift_end:'17:00',break_start:null,break_end:null})}>新增員工</button></div>
   {staffSettings&&!settingPreview&&<EmployeeEditorDialog title={staffSettings.id?"編輯員工資料":"新增員工"} busy={settingsBusy} onCancel={cancelSettings}><form className="weekly-toolbar employee-editor employee-editor--staff" onSubmit={e=>{e.preventDefault();requestSetting({kind:'staff',value:staffSettings});}}>
    <strong>{staffSettings.id?staffSettings.name:'新增員工'}</strong>
    <label className="employee-name-field">員工姓名<input required value={staffSettings.name} disabled={settingsBusy} onChange={e=>editStaffSettings({...staffSettings,name:e.target.value})}/></label>
    <fieldset className="employee-skill-grid"><legend>技能設定</legend>{skills.map(([key,label])=><label key={key} className="weekly-checkbox"><input type="checkbox" disabled={settingsBusy}
     checked={staffSettings.skills.includes(key)} onChange={e=>editStaffSettings({...staffSettings,skills:e.target.checked?[...staffSettings.skills,key]:staffSettings.skills.filter(skill=>skill!==key)})}/>{label}</label>)}</fieldset>
    <label className="weekly-checkbox employee-attendance"><input type="checkbox" disabled={settingsBusy} checked={staffSettings.attending} onChange={e=>editStaffSettings({...staffSettings,attending:e.target.checked})}/>預設出勤</label>
    {([['shift_start','預設上班'],['shift_end','預設下班'],['break_start','預設額外休息開始'],['break_end','預設額外休息結束']] as const).map(([key,label])=><label key={key}>{label}<input type="time" step={900} disabled={settingsBusy} value={staffSettings[key]??''} onChange={e=>editStaffSettings({...staffSettings,[key]:e.target.value||null})}/></label>)}
    {([['available_hours','預設每日可用工時'],['scheduled_hours','預設已占用工時'],['weekly_hours','每週工時']] as const).map(([key,label])=><label key={key}>{label}<input type="number" min={0} step={.25} disabled={settingsBusy} value={staffSettings[key]} onChange={e=>editStaffSettings({...staffSettings,[key]:Number(e.target.value)})}/></label>)}
    <div className="employee-editor-actions"><button disabled={settingsBusy}>儲存設定</button><button type="button" className="secondary" disabled={settingsBusy} onClick={cancelSettings}>取消修改</button></div>
    {(previewSetting.error||saveSetting.error)&&<div className="employee-editor-errors">{previewSetting.error&&<ErrorView error={previewSetting.error}/>}{saveSetting.error&&<ErrorView error={saveSetting.error}/>}</div>}
   </form></EmployeeEditorDialog>}
   <h3>每日班表 · {day}</h3><div className="weekly-toolbar">{ranges.filter(s=>s.day===day).map(s=><button key={s.id} type="button" className="secondary" disabled={settingsBusy} onClick={()=>editShiftSettings(s)}>{s.name} · {s.attending?'出勤':'未出勤'} · 可再排 {s.assignable_hours??'—'}h</button>)}</div>
   {shift&&!settingPreview&&<EmployeeEditorDialog title="編輯員工班表" busy={settingsBusy} onCancel={cancelSettings}><form className="weekly-toolbar employee-editor" onSubmit={e=>{e.preventDefault();requestSetting({kind:'shift',value:shift});}}>
    <strong>{shift.name} {shift.day}</strong>
    <label className="weekly-checkbox"><input type="checkbox" disabled={settingsBusy} checked={Boolean(shift.attending)} onChange={e=>editShiftSettings({...shift,attending:e.target.checked})}/>出勤</label>
    {([['shift_start','上班'],['shift_end','下班'],['break_start','額外休息開始'],['break_end','額外休息結束']] as const).map(([key,label])=><label key={key}>{label}<input type="time" step={900} disabled={settingsBusy} value={shift[key]??''} onChange={e=>editShiftSettings({...shift,[key]:e.target.value||null})}/></label>)}
    <small>固定休息 11:30–13:30</small>
    {([['available_hours','每日可用工時'],['scheduled_hours','已占用工時']] as const).map(([key,label])=><label key={key}>{label}<input type="number" min={0} max={24} step={.25} disabled={settingsBusy} value={shift[key]} onChange={e=>editShiftSettings({...shift,[key]:Number(e.target.value)})}/></label>)}
    <button disabled={settingsBusy||day<taipeiToday()}>預覽班表影響</button><button type="button" className="secondary" disabled={settingsBusy} onClick={cancelSettings}>取消修改</button>
    {previewSetting.error&&<ErrorView error={previewSetting.error}/>}{saveSetting.error&&<ErrorView error={saveSetting.error}/>}
   </form></EmployeeEditorDialog>}
</section>}
  {settingsTab==='leave'&&<section className="panel space-y-3"><h2>請假管理</h2><p className="muted">依員工及日期設定全日或多個部分時段。</p>
   <label>篩選員工<select value={leaveStaff??''} disabled={settingsBusy} onChange={e=>setLeaveStaff(e.target.value?Number(e.target.value):undefined)}><option value="">全體員工</option>{workers.map(w=><option key={w.id} value={w.id}>{w.name}</option>)}</select></label>
   {!week.isFetching&&!ranges.some(s=>s.day===day&&(!leaveStaff||s.id===leaveStaff))&&<p className="muted">沒有符合日期及篩選條件的員工。</p>}<div className="employee-list">{ranges.filter(s=>s.day===day&&(!leaveStaff||s.id===leaveStaff)).map(s=><article className="employee-item" key={s.id}><div><strong>{s.name}</strong><p>{s.leave?.full_day?'全日請假':s.leave?.intervals.length?s.leave.intervals.map(([a,b])=>a+'–'+b).join('、'):s.attending?'尚無請假':'未出勤（原班表設定）'}</p><p className="muted">有效容量 {s.daily_capacity_hours??'—'}h · 受影響任務 {currentImpact.data?.affected_tasks.filter(t=>t.staff_id===s.id&&t.day===day&&t.rule_ids.includes('SCHEDULE.LEAVE')).length??'—'} 件</p></div><button type="button" className="secondary" disabled={settingsBusy||day<taipeiToday()||!week.data?.leave_revision} onClick={()=>{if(leaveEditor&&!window.confirm('取消未儲存的請假設定？'))return;cancelSettings();setLeaveEditor(s);}}>設定請假</button></article>)}</div>
   {leaveEditor&&<LeaveEditor key={leaveEditor.id+':'+leaveEditor.day} shift={leaveEditor} busy={settingsBusy||leaveChange.isPending} onSave={saveLeaveDirect} error={leaveChange.error?.message} affected={leaveImpact?.affected} onDispose={disposition=>{if(leaveImpact&&!leaveChange.isPending)leaveChange.mutate({leave:leaveImpact.leave,disposition});}} onCancel={()=>{leaveChange.reset();cancelSettings();}}/>}
  </section>}
  {Boolean(settingsFeedback||previewSetting.isPending||previewSetting.error||saveSetting.isPending||saveSetting.error||settingPreview||savedSetting)&&<section className="employee-feedback space-y-3">   {settingsFeedback&&<p role="status">{settingsFeedback}</p>}
   {previewSetting.isPending&&<p role="status">正在分析資源變更…</p>}{previewSetting.error&&<ErrorView error={previewSetting.error}/>}
   {saveSetting.isPending&&<p role="status">正在儲存設定…</p>}{saveSetting.error&&<ErrorView error={saveSetting.error}/>}
   {settingPreview&&<section className="weekly-plan space-y-2" aria-label="設定變更影響預覽">
    <h3>設定變更影響預覽 · 尚未儲存</h3>
    {settingPreview.input.kind==='staff'&&<p>新增技能：{settingPreview.preview.skills_added.map(key=>skills.find(([k])=>k===key)?.[1]??key).join('、')||'無'}；移除技能：{settingPreview.preview.skills_removed.map(key=>skills.find(([k])=>k===key)?.[1]??key).join('、')||'無'}</p>}
    {settingPreview.preview.write_blocker&&<p role="alert">設定尚未儲存：{settingPreview.preview.write_blocker}</p>}
    <ImpactSummary impact={settingPreview.preview.impact} before={settingPreview.preview.before_daily} />
    <button type="button" disabled={settingsBusy||!!settingPreview.preview.write_blocker} onClick={confirmSetting}>{settingPreview.input.kind==='shift'?'儲存班表':'儲存員工設定'}</button>{' '}
    <button type="button" className="secondary" disabled={settingsBusy} onClick={cancelSettings}>取消本次設定預覽</button>
   </section>}
   {savedSetting&&<section className="weekly-plan space-y-2" aria-label="已儲存設定影響">
    <h3>{savedSetting.message}</h3><p>設定已生效；沒有自動重新派工。以下為最新資料分析。</p>
    {savedImpact.isError?<><p role="status">影響狀態未知，請重新檢查。</p><ErrorView error={savedImpact.error}/></>:savedImpact.isFetching?<p role="status">重新確認影響中…</p>:savedImpact.data?<ImpactSummary impact={savedImpact.data} />:<p>尚未取得最新分析。</p>}
    <div className="weekly-toolbar"><button type="button" className="secondary" disabled={savedImpact.isFetching} onClick={()=>void savedImpact.refetch()}>重新檢查</button>
    <Link className="action-link" to="/resources#schedule-calendar">前往週間排程</Link>
    <button type="button" className="secondary" onClick={()=>setSavedSetting(undefined)}>稍後處理</button></div>
   </section>}
</section>}
 </section>;
 return <section className="space-y-4 shelter-resource-page">
  <div className="employee-heading"><div><span className="shelter-kicker">RESOURCE PLANNING</span><h1>資源配置</h1><p className="muted">週派工、任務池、員工日曆及排程影響集中管理。</p></div></div>
  {week.data&&<div className="shelter-stat-grid shelter-resource-metrics" aria-label="資源配置概況">
   <div className="panel shelter-resource-metric"><div className="shelter-stat-top"><span>出勤員工</span><span className="shelter-stat-icon"><Users size={22} aria-hidden="true"/></span></div><strong>{dayShifts.filter(s=>s?.attending&&!s.leave?.full_day).length} / {workers.length}</strong><small>檢視日期 {day}</small></div>
   <div className="panel shelter-resource-metric"><div className="shelter-stat-top"><span>未指派</span><span className="shelter-stat-icon amber"><ClipboardCheck size={22} aria-hidden="true"/></span></div><strong>{activeUnassigned.length}</strong><small>優先處理 {activeUnassigned.filter(t=>(t.display_priority??t.priority)===0).length} 件</small></div>
   <div className="panel shelter-resource-metric"><div className="shelter-stat-top"><span>已排工時</span><span className="shelter-stat-icon"><Clock3 size={22} aria-hidden="true"/></span></div><strong>{assignedHours.toFixed(2)} h</strong><small>所選日期全員合計</small></div>
   <div className="panel shelter-resource-metric"><div className="shelter-stat-top"><span>待審核</span><span className="shelter-stat-icon rose"><TriangleAlert size={22} aria-hidden="true"/></span></div><strong>{requests.data?requests.data.filter(isPendingAmendment).length:requests.error?'查詢失敗':'載入中'}</strong><small>異常回報</small></div>
  </div>}
  {(careFacts.data?.length??0)>0&&<details className="panel"><summary>照護事實核對</summary>{careFacts.data?.map(f=><div key={f.fact_id}><p>{f.kind} · 動物 #{f.animal_id} · {f.status}</p><div className="weekly-toolbar">{([['verified_performed','確認已發生'],['verified_not_performed','確認未發生'],['disputed','標記爭議']] as const).filter(([value])=>value!==f.status).map(([value,label])=><button key={value} type="button" className="secondary" disabled={reviewFact.isPending} onClick={()=>reviewFact.mutate({id:f.fact_id,decision:value})}>{label}</button>)}{f.status==='verified_performed'&&<button type="button" className="secondary" disabled={amendClinical.isPending||reviewFact.isPending} onClick={()=>amendClinical.mutate(f.fact_id)}>更正照護日期</button>}{f.status==='disputed'&&<button type="button" className="secondary" disabled={voidClinical.isPending||reviewFact.isPending||amendClinical.isPending} onClick={()=>voidClinical.mutate(f.fact_id)}>作廢誤報醫療紀錄</button>}</div></div>)}{voidClinical.error&&<ErrorView error={voidClinical.error}/>} {amendClinical.error&&<ErrorView error={amendClinical.error}/>} {reviewFact.error&&<ErrorView error={reviewFact.error}/>}</details>}
  {careFacts.error&&<ErrorView error={careFacts.error}/>}
  <AmendmentReviews refresh={refresh} requests={requests}/>
  {[week.error,create.error,resolve.error].filter(Boolean).map((error,i)=><ErrorView key={i} error={error}/>)} 
  <div className="weekly-board">
   <aside className="panel weekly-board-panel weekly-pool-panel" onDragOver={e=>{if(dragged?.staff_id){e.preventDefault();e.dataTransfer.dropEffect='none';}}} onDrop={e=>{e.preventDefault();e.stopPropagation();if(dragged?.staff_id)setDropIssue('已指派任務只能透過七天最佳化派工重新移回任務池');endDrag();}}>
    <h2>待派工任務</h2><p className="muted">篩選任務、選取員工並指派至日曆。</p>
    <details open={initialAnimal?true:undefined}><summary>建立任務</summary><form className="space-y-2" onSubmit={e=>{
     e.preventDefault();const f=new FormData(e.currentTarget);
     create.mutate({...Object.fromEntries(f),animal_id:Number(f.get('animal_id')),priority:Number(f.get('priority'))});
    }}>
     <label>搜尋動物名稱或編號<input value={animalSearch} onChange={e=>setAnimalSearch(e.target.value)} placeholder="輸入名稱或編號"/></label>
     {animalOptions.isFetching&&<p role="status">搜尋動物中…</p>}{animalOptions.error&&<ErrorView error={animalOptions.error}/>}
     {!!animalOptions.data?.length&&<label>搜尋結果<select value="" onChange={e=>setAnimalChoice(e.target.value)}><option value="">選擇動物</option>{animalOptions.data.map(a=><option value={a.id} key={a.id}>{a.name} #{a.id}</option>)}</select></label>}
     <label>動物編號<input name="animal_id" type="number" min="1" required value={animalChoice} onChange={e=>setAnimalChoice(e.target.value)}/></label>
     <label>任務<select name="label">{healthTaskLabels.filter(l=>!['疫苗紀錄待確認','補做驅蟲'].includes(l)).map(l=><option key={l} value={l}>{displayTaskLabel(l)}</option>)}</select></label>
     <label>最早日期<input name="earliest" type="date" min={taipeiToday()} defaultValue={taipeiToday()} required/></label>
     <label>期限<input name="due" type="date" min={taipeiToday()} defaultValue={taipeiToday()} required/></label>
     <label>優先級<select name="priority" defaultValue="3">{priorityName.map((label,i)=><option key={label} value={i}>{label}</option>)}</select></label>
     <label>注意事項<textarea name="note"/></label>
     <button disabled={create.isPending}>新增</button>
    </form></details>
    <input aria-label="搜尋任務" placeholder="搜尋動物或任務" value={search} onChange={e=>setSearch(e.target.value)}/>
    <div className="weekly-pool-tabs" role="group" aria-label="任務類別">
     <button type="button" aria-pressed={poolTab==='pending'} className={poolTab==='pending'?'':'secondary'} onClick={()=>setPoolTab('pending')}><span>未指派</span><span className="weekly-pool-count">（{pendingPool.length} 件）</span></button>
     <button type="button" aria-pressed={poolTab==='derived'} className={poolTab==='derived'?'':'secondary'} onClick={()=>setPoolTab('derived')}><span>衍生任務</span><span className="weekly-pool-count">（{derivedPool.length} 件）</span></button>
     <button type="button" aria-pressed={poolTab==='done'} className={poolTab==='done'?'':'secondary'} onClick={()=>setPoolTab('done')}><span>已完成</span><span className="weekly-pool-count">（{completedPool.length} 件）</span></button>
    </div>
    <label className="weekly-checkbox"><input type="checkbox" checked={eligibleOnly} disabled={!focusedWorker} onChange={e=>setEligibleOnly(e.target.checked)}/>只顯示{focusedWorker? ` ${focusedWorker.name} `:'所選員工'}技能符合的任務</label>
    {visiblePool.length>0&&<div className="weekly-pool" role="region" aria-label="待派工任務列表" tabIndex={0}>{Array.from({length:Math.ceil(visiblePool.length/4)},(_,i)=><div className="weekly-pool-group" key={i}>{visiblePool.slice(i*4,i*4+4).map(t=><button key={t.task_id} className="weekly-task" data-priority={t.display_priority??t.priority} aria-pressed={selected?.task_id===t.task_id} draggable={nativeDrag&&t.state==='pending'}
     onDragStart={nativeDrag&&t.state==='pending'?e=>beginDrag(e,t):undefined} onDragEnd={endDrag} onClick={e=>choose(t,e.currentTarget)}>
     {t.state==='pending'&&<TouchDragHandle drag={touchDrag(t)}/>}<strong><span className="weekly-dot" aria-hidden="true"/>{displayTaskLabel(t.label)}</strong><span className="weekly-animal">
      {t.photo_url?<img src={t.photo_url} alt=""/>:<span aria-label="尚無照片">🐾</span>}{t.animal_name} #{t.animal_id}</span>
     <small>{t.hours*60} 分鐘 · 期限 {t.due??'未設定'}</small>{t.reason&&<small>{t.reason}</small>}
    </button>)}</div>)}</div>}
    {!visiblePool.length&&<p className="muted">沒有相符的{poolTab==='done'?'已完成任務':poolTab==='derived'?'衍生任務':'待指派任務'}</p>}
   </aside>
   <div className="panel weekly-board-panel space-y-3 min-w-0">
    <h2 id="schedule-calendar" ref={calendarHeading} tabIndex={-1}>週間排程</h2>{scheduleControls}<p className="muted">查看任務安排與工作負載。</p>{mobile&&<p className="muted">按住任務右上角的拖曳手柄移動；也可點選任務，用表單指派。</p>}
    <div className="weekly-toolbar shelter-calendar-toolbar">
     <button className="secondary" disabled={navigating} onClick={()=>go(addDays(day,view==='day'?-1:-7))}>{view==='day'?'前一天':'上一週'}</button>
     <button className="secondary" disabled={navigating} onClick={()=>go(taipeiToday())}>今天</button>
     <button className="secondary" disabled={navigating} onClick={()=>go(addDays(day,view==='day'?1:7))}>{view==='day'?'後一天':'下一週'}</button>
     <input className="shelter-calendar-date" aria-label="排程日期" type="date" disabled={navigating} value={day} onChange={e=>{if(e.target.value)go(e.target.value);}}/>
     <select className="shelter-calendar-view" aria-label="日曆檢視" value={view} onChange={e=>{const next=e.target.value==='day'?'day':'week';setView(next);if(next==='day')setEligibleOnly(false);}}><option value="day">日檢視</option><option value="week">週檢視</option></select>
     <select className="shelter-calendar-worker" aria-label="員工" value={view==='day'?'all':sid??''} disabled={view==='day'} onChange={e=>setWorker(Number(e.target.value))}>{view==='day'?<option value="all">全部</option>:workers.map(w=><option key={w.id} value={w.id}>{w.name}</option>)}</select>
     </div>
    {week.isLoading&&<p role="status">正在載入排程…</p>}
    {preview.isPending&&<p role="status">正在計算七天排程…</p>}
    {historical&&<p>歷史週只供查閱</p>}
    {notice&&<p role="status">{notice}</p>}
    {[preview.error,apply.error,cancelPreview.error,move.error,event.error,resolve.error,reverse.error].filter(Boolean).map((error,i)=><ErrorView key={i} error={error}/>)}
    {workers.length>0&&<details open><summary>全員每日工時 · {day}</summary><div className="ux-stats" role="group" aria-label="全員資源概況"><span>出勤 <b>{dayShifts.filter(s=>s?.attending&&!s.leave?.full_day).length}/{workers.length}</b></span><span>可用工時 <b>{sumShift('daily_capacity_hours')?.toFixed(2)??'—'}h</b></span><span>已排工時 <b>{assignedHours.toFixed(2)}h</b></span><span>可再排工時 <b>{sumShift('assignable_hours')?.toFixed(2)??'—'}h</b></span></div><ul className="ux-workload">
     {workers.map(w=>{
      const daily=tasksByShift.get(w.id+':'+day)??[];
      const assigned=daily.reduce((total,t)=>total+t.hours,0);
      const shift=ranges.find(s=>s.id===w.id&&s.day===day);
      const remaining=remainingHours(shift,assigned);
      const total=shift?.daily_capacity_hours??(remaining===undefined?undefined:assigned+remaining);
      return <li key={w.id}><div className="ux-heading"><strong>{w.name}</strong><span>{shift?.leave?.full_day?'全日請假':shift?.attending?`${shift.shift_start}–${shift.shift_end}`:'未出勤'} · {daily.length} 件 · 已排 {assigned.toFixed(2)}h · 可再排 {remaining?.toFixed(2)??'—'}h</span></div>{total!==undefined&&total>0&&<progress aria-label={w.name+'工時使用比例'} value={Math.min(assigned,total)} max={total}/>}</li>;
     })}
    </ul></details>}
    {planPanel}
    {selected&&<section ref={detailRef} tabIndex={-1} aria-label="任務詳細資料" className="weekly-task-detail" onKeyDown={e=>{if(e.key==='Escape'&&!move.isPending&&!event.isPending&&!reverse.isPending&&!resolve.isPending){e.preventDefault();closeSelection();}}}>
     <div className="weekly-detail-heading"><h3>{selected.animal_name} · {displayTaskLabel(selected.label)}</h3>
      <button type="button" className="secondary" disabled={move.isPending||event.isPending||reverse.isPending||resolve.isPending} onClick={closeSelection}>{mobile?'取消選取':'關閉'}</button></div>
     <p className="muted">{selected.day??'待指派'}　{selected.start_time??''} {selected.end_time?`– ${selected.end_time}`:''}
      {selected.state==='done'?' · 已完成':selected.state==='in_progress'?' · 執行中':''}</p>
     {selected.note&&<p>{selected.note}</p>}
     {selected.report&&<><p>回報：{selected.report.result} {selected.report.note}</p>
       <p className="muted">更正已完成回報請使用異常回報審核。</p></>}
     {selected.issue&&<p>{selected.issue.resolved_at?'問題已解決':'問題待處理'} {!selected.issue.resolved_at&&
      <button type="button" className="secondary" disabled={resolve.isPending} onClick={()=>resolve.mutate(selected.task_id)}>標記已解決</button>}{selected.issue.resolved_at&&<button type="button" className="secondary" disabled={reverse.isPending} onClick={()=>{if(window.confirm('確認此問題仍需處理？'))reverse.mutate({id:selected.task_id,action:'reopen_issue'});}}>取消已解決標記</button>}</p>}
      {selected.state==='in_progress'&&<button type="button" className="secondary" disabled={reverse.isPending} onClick={()=>{if(window.confirm('確認任務尚未實際開始，恢復待辦？'))reverse.mutate({id:selected.task_id,action:'reset_start'});}}>恢復待辦</button>}
     {selected.state==='done'&&<TaskPhotos task={selected}/>}
     {selected.state==='pending'&&(!selected.day||selected.day>=taipeiToday())&&<form className={`weekly-toolbar${mobile?' weekly-assignment-mobile':''}`} onSubmit={e=>{e.preventDefault();if(move.isPending||!mobilePlacementValid)return;submitMove(selected.task_id,destination);}}>
     {mobile&&<p className="weekly-assignment-guide">選擇員工、日期及可用時段，再儲存指派。<br/>任務需 {selected.hours*60} 分鐘。</p>}
     <select aria-label="指派員工" title="指派員工" required disabled={move.isPending||!eligibleWorkers.length} value={eligibleWorkers.some(w=>w.id===destination.staff_id)?destination.staff_id:''} onChange={e=>setDestination({...destination,staff_id:Number(e.target.value),start_time:mobile?'':destination.start_time})}><option value="">{eligibleWorkers.length?'選擇員工':'沒有符合條件的員工'}</option>{eligibleWorkers.map(w=><option key={w.id} value={w.id}>{w.name}</option>)}</select>
     {mobile?<><label>指派日期<select aria-label="指派日期" value={mobileDates.includes(destination.day)?destination.day:''} required disabled={!mobileDates.length||move.isPending} onChange={e=>setDestination({...destination,day:e.target.value,start_time:''})}><option value="">選擇日期</option>{mobileDates.map(d=><option key={d} value={d}>{d}</option>)}</select></label>
      <label>可用時段<select aria-label="可用時段" value={mobileSlots.includes(destination.start_time)?destination.start_time:''} required disabled={!mobileSlots.length||move.isPending} onChange={e=>setDestination({...destination,start_time:e.target.value})}>
       <option value="">{mobileSlots.length?'選擇可用時段':'沒有符合條件的時段'}</option>{mobileSlots.map(s=><option key={s} value={s}>{s}–{gridTime(timeGrid(s)+selected.hours*4)}</option>)}</select></label>
      <small role="status">{!mobileDates.length?'本週沒有符合最早日期的日期，請取消選取後切換排程週。':mobileSlots.length?`共有 ${mobileSlots.length} 個可用時段，儲存前仍會由伺服器驗證。`:'沒有符合條件的時段，請選擇其他日期或具備技能且出勤的員工。'}</small></>:<>
     <input aria-label="指派日期" type="date" min={[currentDay,selected.earliest].sort()[1]} value={destination.day} required disabled={move.isPending} onChange={e=>setDestination({...destination,day:e.target.value})}/>
     {outsideWeek&&destinationWeek.isFetching&&<p role="status">正在確認指定日期的員工班表…</p>}{outsideWeek&&destinationWeek.isError&&<ErrorView error={destinationWeek.error}/>}
     <input aria-label="開始時間" type="time" step={900} value={destination.start_time} required disabled={move.isPending} onChange={e=>setDestination({...destination,start_time:e.target.value})}/>
     <small role="status">{mobileSlots.length?mobileSlots.includes(destination.start_time)?'可用時段，儲存前仍會由伺服器驗證。':'請選擇可用的開始時間：'+mobileSlots.join('、'):'請選擇有可用時段的員工及日期。'}</small></>}
     <label className="weekly-checkbox"><input type="checkbox" checked={destination.locked} onChange={e=>setDestination({...destination,locked:e.target.checked})}/>鎖定</label>
     <button disabled={move.isPending||!mobilePlacementValid}>{move.isPending?'儲存中…':'儲存指派'}</button>
     {selected.staff_id&&<button type="button" className="secondary" disabled={move.isPending} onClick={()=>{if(window.confirm('取消此任務指派並釋放工時？'))submitMove(selected.task_id,{staff_id:null});}}>取消指派</button>}
     {!selected.locked&&<button type="button" className="secondary" disabled={event.isPending} onClick={()=>event.mutate({id:selected.task_id,date:destination.day})}>延遲至所選日期</button>}
     {selected.staff_id&&selected.day===taipeiToday()&&<button type="button" className="secondary"
      onClick={()=>event.mutate({id:selected.task_id})}>標記執行中</button>}
     </form>}
     {mobile&&[move.error,event.error,resolve.error,reverse.error].filter(Boolean).map((error,i)=><ErrorView key={i} error={error}/>)}
    </section>}
    {week.data&&<div className="pet-half-calendar" data-calendar-view={view}><ScheduleCalendar columns={columns} shifts={ranges} tasks={tasks} onTask={choose} selectedId={selected?.task_id}
     drag={{start:beginDrag,end:endDrag,
      native:nativeDrag,touch:touchDrag,canMove:t=>t.state==='pending'&&Boolean(t.day&&t.day>=taipeiToday()),
      reason:dragged?(s,d,tick)=>dropReason(dragged,s,d,tick):undefined,
      duration:dragged?.hours,
      drop:(id,column,start,reason)=>{setDropIssue(reason);if(id&&id===dragTaskId.current&&!reason&&column.sid)drop(id,column.sid,column.day,start);endDrag();}}}/></div>}
   </div>
  </div>
  {dropIssue&&<div className="schedule-drop-message" role="status">{dropIssue}
   {!dragged&&<button type="button" className="secondary" onClick={()=>setDropIssue('')}>關閉</button>}
  </div>}
  {tasks.some(t=>t.state==='cancelled')&&<details className="panel"><summary>本週已取消任務</summary>
   <div className="space-y-2">{tasks.filter(t=>t.state==='cancelled').map(t=><article key={t.task_id} className="weekly-task amendment-task-card" data-priority={t.display_priority??t.priority}><div className="amendment-task-heading"><strong><span className="weekly-dot" aria-hidden="true"/>{displayTaskLabel(t.label)} · {t.animal_name} #{t.animal_id}</strong><span className="status">已取消</span></div><p>{t.day??t.earliest} · {t.hours*60} 分鐘</p>{t.reason&&<p>{t.reason}</p>}</article>)}</div>
  </details>}

 </section>;
}

function AmendmentReviews({refresh,requests}:{refresh:()=>Promise<void>;requests:UseQueryResult<AmendmentRequest[],Error>}) {
 const qc=useQueryClient();
 const [active,setActive]=useState<AmendmentRequest>();
 const [plan,setPlan]=useState<AmendmentPreview>();
 const [reason,setReason]=useState('');
 const [decisions,setDecisions]=useState<Record<string,string>>({});
 const [operation,setOperation]=useState('');
 const opening=useRef(false);
 const update=async()=>{await qc.invalidateQueries({queryKey:['report-amendments']});await refresh();};
 const preview=useMutation({mutationFn:api.previewAmendment,onSuccess:p=>{setPlan(p);setDecisions({});setOperation(crypto.randomUUID());}});
 const reject=useMutation({mutationFn:()=>api.rejectAmendment(active!.request_id,reason),onSuccess:async()=>{setActive(undefined);setPlan(undefined);await update();}});
 const apply=useMutation({mutationFn:()=>api.applyAmendment(active!.request_id,{impact_version:plan!.impact_version,decisions,reason,idempotency_key:operation,confirm:true}),onSuccess:async()=>{setActive(undefined);setPlan(undefined);await update();}});
 const busy=preview.isPending||reject.isPending||apply.isPending;
 const open=(a:AmendmentRequest)=>{if(busy||opening.current)return;opening.current=true;setActive(a);setPlan(undefined);setReason('');setDecisions({});preview.reset();reject.reset();apply.reset();preview.mutate(a.request_id,{onSettled:()=>{opening.current=false;}});};
 const closeReview=()=>{if(busy||opening.current)return;setActive(undefined);setPlan(undefined);};
 const location=useLocation();
 const reviewPanel=useRef<HTMLDetailsElement>(null);
 useEffect(()=>{
  if(new URLSearchParams(location.search).get('amendment')!=='1'||!reviewPanel.current)return;
  reviewPanel.current.open=true;
  requestAnimationFrame(()=>reviewPanel.current?.scrollIntoView({block:'start'}));
 },[location.key,location.search]);
 return <details ref={reviewPanel} className="panel"><summary>異常回報審核（{requests.data?.filter(isPendingAmendment).length??0} 筆待處理）</summary>
  {requests.isLoading&&<p role="status">載入異常回報中…</p>}{requests.error&&<ErrorView error={requests.error}/>}
  {requests.data?.length===0&&<p className="muted">尚無異常回報</p>}
  <div className="space-y-2">{requests.data?.map(a=><AmendmentCard key={a.request_id} request={a}>{isPendingAmendment(a)&&<button type="button" className="secondary" disabled={busy} onClick={()=>open(a)}>審核異常回報</button>}</AmendmentCard>)}</div>
  {active&&<EmployeeEditorDialog title="異常回報審核詳細資料" busy={busy} onCancel={closeReview}><section className="space-y-3">
   <h3>{active.animal_name??active.animal_id} · {displayTaskLabel(active.label??active.task_id)}</h3>
   <p>原回報員工：{active.staff_name??'未知'}；申請人 #{active.applicant_id}；回報時間：{formatTaipeiDateTime(active.reported_at)}</p>
   <p>更正前：{reportText(active.original_result,null,active.label)} {active.original_note}</p>
   <p>希望更正成：{reportText(active.proposed_result,null,active.label)} {active.proposed_note??active.original_note}</p>
   {active.proposed_date&&<p>希望更正日期：{active.proposed_date}</p>}<p>異常原因：{active.reason}</p><p>證據參照：{active.evidence_reference||'無'}</p><AmendmentPhotos request={active}/>
   <h3>衍生任務</h3>{preview.error&&<button type="button" className="secondary" disabled={busy} onClick={()=>preview.mutate(active.request_id)}>重新分析</button>}
   {preview.isPending&&<p role="status">分析中…</p>}
   {plan&&<><p>規則變更：{plan.impact.old_rule_target?displayTaskLabel(plan.impact.old_rule_target):'無'} → {plan.impact.new_rule_target?displayTaskLabel(plan.impact.new_rule_target):'無'}</p>
    {plan.impact.tasks.map(t=><div className="weekly-task amendment-task-card" key={t.task_id}><p>{displayTaskLabel(t.label)} · {({pending:"待辦",in_progress:"進行中",done:"已完成",cancelled:"已取消"} as Record<string,string>)[t.state]??"需核對"}</p>{plan.impact.application_available&&(t.allowed_decisions.length===1?<label><input type="checkbox" checked={decisions[t.task_id]==='retain'} disabled={busy} onChange={e=>setDecisions(old=>{const next={...old};if(e.target.checked)next[t.task_id]='retain';else delete next[t.task_id];return next;})}/>確認保留 {displayTaskLabel(t.label)}</label>:<label>處理 {displayTaskLabel(t.label)}<select value={decisions[t.task_id]??''} disabled={busy} onChange={e=>setDecisions(old=>({...old,[t.task_id]:e.target.value}))}><option value="">請選擇</option><option value="retain">保留</option><option value="cancel">取消（保留歷史）</option></select></label>)}</div>)}
    {plan.impact.existing_target_candidates.map(t=><p key={t.task_id}>候選既有任務：{displayTaskLabel(t.label)} · {({pending:"待辦",in_progress:"進行中",done:"已完成",cancelled:"已取消"} as Record<string,string>)[t.state]??"需核對"}</p>)}
    {plan.impact.target_plan&&<label>新衍生任務：{displayTaskLabel(plan.impact.target_plan.label)}（{plan.impact.target_plan.earliest}）<select value={decisions.new_target??''} onChange={e=>setDecisions(old=>({...old,new_target:e.target.value}))} disabled={busy}><option value="">請選擇</option>{plan.impact.target_plan.allowed_decisions.map(d=><option key={d} value={d}>{d==='add'?'新增必要任務':d==='no_add'?'不新增（已有可信完成紀錄）':'沿用既有任務 '+d.slice(6)}</option>)}</select></label>}
    {plan.impact.target_plan?.satisfied_by&&<p>已完成的獨立照護：{plan.impact.target_plan.satisfied_by.task_id} · {formatTaipeiDateTime(plan.impact.target_plan.satisfied_by.reported_at)}</p>}
    {plan.impact.field_plan&&<p>照護狀態：{reportText(plan.impact.field_plan.old_projection)} → {reportText(plan.impact.field_plan.projected)}</p>}
    {plan.impact.clinical_plan&&<><p>{plan.impact.clinical_plan.kind==='verified_insert'?'已核實醫療紀錄補登':'醫療日期變更'}：{clinicalDateSummary(plan.impact.clinical_plan.before)} → {clinicalDateSummary(plan.impact.clinical_plan.after)}</p><p>排程變更：{plan.impact.clinical_plan.schedule_changes.length?`${plan.impact.clinical_plan.schedule_changes.length} 項，原指派將釋放並待重新安排`:'無'}</p>{plan.impact.clinical_plan.schedule_changes.map((item,i)=><p key={i}>{scheduleChangeSummary(item)}</p>)}</>}
    {plan.impact.clinical_void_plan&&<section aria-label="誤報醫療紀錄作廢"><h4>已核對爭議醫療紀錄（批准時作廢並保存歷史）</h4>{plan.impact.clinical_void_plan.records.map((r,i)=><p key={i}>{r.table==='vaccination_records'?'疫苗施打日期':'驅蟲完成日期'}：{String(r.record.administered_date??r.record.completed_date)}；未施作佐證：{active.evidence_reference||'申請照片'}</p>)}</section>}
    {plan.impact.tasks.length===0&&<p>無已知受影響衍生任務</p>}
    {!plan.impact.application_available&&<p role="alert">{plan.impact.application_blocker}；{plan.impact.blockers.join('、')}</p>}
   </>}
   <label>審核備註（選填）<textarea maxLength={2000} value={reason} onChange={e=>setReason(e.target.value)}/></label>
   <div className="weekly-toolbar"><button type="button" disabled={busy||!plan?.impact.application_available||!plan.impact.tasks.every(t=>t.allowed_decisions.includes(decisions[t.task_id]))||(Boolean(plan.impact.target_plan)&&!plan.impact.target_plan?.allowed_decisions.includes(decisions.new_target))} onClick={()=>apply.mutate()}>批准並套用</button><button type="button" className="secondary" disabled={busy} onClick={()=>reject.mutate()}>拒絕申請</button><button type="button" className="secondary" disabled={busy} onClick={closeReview}>關閉審核</button></div>
   {[preview.error,reject.error,apply.error].filter(Boolean).map((error,i)=><ErrorView key={i} error={error}/>)}
  </section></EmployeeEditorDialog>}
 </details>;
}
