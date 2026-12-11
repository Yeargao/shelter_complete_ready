import {useStored} from '../components/common/smartState';

import { useEffect, useRef, useState } from 'react';
import {useChatPageContext} from '../components/common/chatPageContext';
import { createPortal } from 'react-dom';
import {useLocation} from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api, type WeeklyTask, type PhotoObservation } from '../services/api';
import { ErrorView } from '../components/common/States';
import { addDays, taipeiToday } from '../components/common/scheduleDates';
import ScheduleCalendar from '../components/common/ScheduleCalendar';

import {displayTaskLabel,taskChoices,reportText,careSummaryText} from '../components/common/taskPresentation';
import TaskPhotos from '../components/common/TaskPhotos';
import AmendmentPhotos from '../components/common/AmendmentPhotos';
import AmendmentCard from '../components/common/AmendmentCard';
import CameraCapture,{preparePhoto,photoFile} from '../components/common/CameraCapture';
import {useModalIsolation} from '../components/common/modalIsolation';
import './StaffHome.css';

const directChoices:Record<string,[string,string][]>=Object.fromEntries(Object.entries(taskChoices).filter(([label])=>['確認驅蟲紀錄','基礎驅蟲','確認疫苗紀錄','疫苗施打','評估絕育安排','更新驅蟲狀態','更新驅蟲紀錄','更新絕育狀態','絕育手術'].includes(label)));
const choices=taskChoices;

async function encodePhoto(file:File) { return (await preparePhoto(file)).split(',')[1]; }

function PhotoPreview({file}:{file:File}) {
 const [url,setUrl]=useState('');
 useEffect(()=>{const next=URL.createObjectURL(file);setUrl(next);return()=>URL.revokeObjectURL(next);},[file]);
 return url?<img className="care-image" src={url} alt="待上傳照片"/>:null;
}

function TaskCard({task:t,amendmentRequest,onAmendmentOpened,reportRequest,onReportOpened}:{task:WeeklyTask;amendmentRequest?:string;onAmendmentOpened?:(key:string)=>void;reportRequest?:string;onReportOpened?:(key:string)=>void}) {
 const qc=useQueryClient();
 const [reportOpen,setReportOpen]=useState(false);
 const reportDialog=useRef<HTMLFormElement>(null);
 const reportOverlay=useRef<HTMLDivElement>(null);
 const reportTrigger=useRef<HTMLElement|null>(null);
 const amendmentButton=useRef<HTMLButtonElement>(null);
 const handledAmendmentRequest=useRef<string>();
 const handledReportRequest=useRef<string>();
 const [choice,setChoice]=useState('');
 const [note,setNote]=useState('');
 const [files,setFiles]=useState<File[]>([]);
 const [captured,setCaptured]=useState<string[]>([]);
 const [inlinePhoto,setInlinePhoto]=useState(false);
 const [analysis,setAnalysis]=useState<PhotoObservation>();
 const [analyzing,setAnalyzing]=useState(false);
 const [photoError,setPhotoError]=useState('');
 const photoTask=['健康狀態待確認','優先確認健康狀況','健康問題追蹤','術後健康追蹤'].includes(t.label);
 const resetPhoto=()=>{setCaptured([]);setInlinePhoto(false);setAnalysis(undefined);setPhotoError('');};
 const addPhoto=(photo:string)=>{setCaptured(prev=>prev.length<4?[...prev,photo]:prev);setAnalysis(undefined);setPhotoError('');setInlinePhoto(true);};
 const [upload,setUpload]=useState<number>();
 const [summaryOpen,setSummaryOpen]=useStored('care-open:'+t.task_id,false);
 const [summaryRecord,setCachedSummary]=useStored<{revision:number;summary:Awaited<ReturnType<typeof api.taskSummary>>}|null>('care-result-v2:'+t.task_id,null);
 const cachedSummary=summaryRecord?.revision===(t.care_revision??0)?summaryRecord?.summary:null;
 const summary=useMutation({mutationFn:async()=>({revision:t.care_revision??0,summary:await api.taskSummary(t.task_id)}),onSuccess:setCachedSummary});
 const care=cachedSummary??t.summary;
 const follow=false;
 const [dose,setDose]=useState('');
 const direct=directChoices[t.label];
 const needsNote=(result:string)=>['reported','sick','injured','failed','not_recovered','improving','worsening','abnormal'].includes(result);
 const result=choice;
 const displayPriority=t.display_priority??t.priority;
 const refresh=async()=>{await qc.invalidateQueries({queryKey:['animals']});await qc.invalidateQueries({queryKey:['care-corrections']});await qc.invalidateQueries({queryKey:['schedule-week']});await qc.invalidateQueries({queryKey:['resource-overview']});await qc.invalidateQueries({queryKey:['tasks']});await qc.invalidateQueries({queryKey:['animal-photos',t.animal_id]});};
 const [amending,setAmending]=useState(false);
 const [amendReason,setAmendReason]=useState('');
 const [evidence,setEvidence]=useState('');
 const [amendNotice,setAmendNotice]=useState('');
 const options=useMutation({mutationFn:()=>api.amendmentOptions(t.task_id),onSuccess:data=>{setChoice(data.original_result);setNote(data.original_note);setDose(data.effective_date??'');}});
 const amendment=useMutation({mutationFn:async()=>{
  if(!options.data)throw Error('請先載入目前回報版本');
  return api.submitAmendment(t.task_id,{report_id:options.data.report_id,base_version_id:options.data.base_version_id,proposed_result:choice,proposed_note:note,proposed_date:dose&&dose!==options.data.effective_date?dose:null,reason:amendReason,evidence_reference:evidence,photos:await Promise.all(files.map(encodePhoto))});
 },onSuccess:async()=>{setAmendNotice('異常回報已送出，待管理員審核；原回報仍有效。');cancelReport();await qc.invalidateQueries({queryKey:['report-amendments']});}});
 const openAmendment=(e?:React.MouseEvent<HTMLButtonElement>)=>{if(!reportOpen)reportTrigger.current=e?.currentTarget??amendmentButton.current;setAmending(true);setReportOpen(true);setChoice('');setNote('');setDose('');setAmendReason('');setEvidence('');options.reset();amendment.reset();options.mutate();};
 useEffect(()=>{
  if(!amendmentRequest||!t.report||t.state!=='done'||handledAmendmentRequest.current===amendmentRequest)return;
  handledAmendmentRequest.current=amendmentRequest;onAmendmentOpened?.(amendmentRequest);openAmendment();
 },[amendmentRequest,t.report,t.state]);
 const report=useMutation({
  mutationFn:async(value:string)=>{
   setUpload(undefined);
   const photos=(needsNote(value)||photoTask)?files:[];
   const extra=photoTask?captured:[];
   if(photos.length+extra.length>4)throw Error('最多四張照片');
   const encoded=[...extra.map(p=>p.split(',')[1]),...await Promise.all(photos.map(encodePhoto))];
   return api.reportWeekly(t.task_id,{result:value,note,administered_date:dose||null,
    photos:encoded},encoded.length?setUpload:undefined);
  },
  onSuccess:async()=>{setReportOpen(false);setChoice('');setNote('');setFiles([]);resetPhoto();setDose('');setUpload(undefined);await refresh();}
 });
 const cancelReport=()=>{setReportOpen(false);setChoice('');setNote('');setFiles([]);resetPhoto();setDose('');setUpload(undefined);report.reset();amendment.reset();options.reset();setAmending(false);const trigger=reportTrigger.current;reportTrigger.current=null;requestAnimationFrame(()=>{if(trigger?.isConnected)trigger.focus({preventScroll:true});});};
 const openReport=(e:React.MouseEvent<HTMLButtonElement>)=>{reportTrigger.current=e.currentTarget;resetPhoto();setAmending(false);setChoice(follow?'reported':'');setReportOpen(true);};
 const canReport=Boolean(t.day&&t.day<=taipeiToday()&&t.is_active&&['pending','in_progress'].includes(t.state));
 useEffect(()=>{
  if(!reportRequest||!canReport||t.report||handledReportRequest.current===reportRequest)return;
  handledReportRequest.current=reportRequest;onReportOpened?.(reportRequest);
  resetPhoto();setAmending(false);setChoice('');setNote('');setFiles([]);setDose('');report.reset();setReportOpen(true);
 },[reportRequest,canReport,t.report]);
 const reportVisible=reportOpen&&Boolean(t.report||canReport);
 useModalIsolation(reportVisible,reportOverlay);
 useEffect(()=>{if(reportVisible)reportDialog.current?.focus({preventScroll:true});},[reportVisible,amending]);
 return <><article className="staff-care-card weekly-task" data-priority={displayPriority} data-done={t.state==='done'}>
  <div className="staff-care-copy">
  <div className="staff-care-identity">
   <strong><span className="weekly-dot" aria-hidden="true"/>{t.start_time}–{t.end_time}</strong><div>{t.animal_name} #{t.animal_id}</div>
   <div>{displayTaskLabel(t.label)}</div>
  </div>
  <div className="staff-care-controls staff-care-info">
  {care&&<p>{careSummaryText(care.animal_summary)}</p>}
  <details open={summaryOpen} onToggle={e=>{
   const open=e.currentTarget.open;
   if(open!==summaryOpen){setSummaryOpen(open);if(open&&!cachedSummary&&!summary.isPending)summary.mutate()}
  }}>
   <summary>動物資料及照護重點</summary>
   {t.photo_url?<img className="rounded-lg max-w-xs w-full" src={t.photo_url} alt={t.animal_name}/>:<p className="muted">🐾 尚無動物照片</p>}
   {t.note&&<p>注意事項：{t.note}</p>}
   {care&&<ul>{[...care.known_issues,...care.observations,...care.unconfirmed].filter(x=>x!==t.note&&x!==`本次任務：${t.label}`).map((x,i)=><li key={i}>{x}</li>)}</ul>}
   {summary.isPending&&<p role="status">正在查詢照護摘要…</p>}
   {summary.error&&<ErrorView error={summary.error}/>}
   {summaryOpen&&<button type="button" className="secondary" disabled={summary.isPending}
    onClick={()=>summary.mutate()}>重新查詢摘要</button>}
  </details>
  {amendNotice&&<p role="status">{amendNotice}</p>}
  </div>
  </div>
  <div className="staff-care-controls staff-care-action-column">
  {t.report?<div className="staff-report-actions"><button type="button" className="secondary" onClick={openReport}>查看回報</button><button ref={amendmentButton} type="button" className="secondary" onClick={openAmendment}>異常回報</button></div>:
   canReport?(direct?<div className="staff-report-actions">{direct.map(([value,label])=>
    <button type="button" key={value} className="secondary" disabled={report.isPending} onClick={()=>report.mutate(value)}>{label}</button>)}</div>:
    <div className="staff-report-actions"><button type="button" className="secondary" disabled={inlinePhoto||analyzing||report.isPending} onClick={openReport}>{follow?'填寫追蹤回報':'填寫回報'}</button></div>):null}
  {photoTask&&canReport&&!reportOpen&&!inlinePhoto&&<CameraCapture cameraOnly label="拍照回報" disabled={report.isPending} onPhoto={addPhoto}/>}
  {direct&&report.error&&<ErrorView error={report.error}/>}
  {direct&&report.isPending&&<p role="status">正在儲存回報…</p>}
  </div>
 </article>
 {inlinePhoto&&canReport&&!reportOpen&&<form className="panel space-y-3" onSubmit={e=>{e.preventDefault();if(result&&!report.isPending&&!analyzing)report.mutate(result);}}>
  <h3>拍照回報：{t.animal_name} #{t.animal_id}</h3>
  <div className="flex flex-wrap gap-2">{captured.map((photo,i)=><div key={i}><img className="care-image" src={photo} alt={`回報照片 ${i+1}`}/><button type="button" className="secondary" disabled={analyzing||report.isPending} onClick={()=>{setCaptured(v=>v.filter((_,index)=>index!==i));setAnalysis(undefined);}}>移除</button></div>)}</div>
  <CameraCapture albumLimit={4-captured.length} onPhoto={addPhoto} disabled={captured.length>=4||analyzing||report.isPending}/>
  <button type="button" className="secondary" disabled={!captured.length||analyzing||report.isPending} onClick={async()=>{setAnalyzing(true);setAnalysis(undefined);setPhotoError('');try{setAnalysis(await api.analyzePhoto(captured[captured.length-1].split(',')[1],t.task_id));}catch(e){setPhotoError(e instanceof Error?e.message:String(e));}finally{setAnalyzing(false);}}}>{analyzing?'分析中…':'分析最新照片'}</button>
  {photoError&&<p role="alert">{photoError}</p>}
  {analysis&&<div className="rounded-lg border p-3"><strong>AI 影像觀察（非診斷）</strong><p>{analysis.observation}</p><p>照片品質：{analysis.image_quality}</p><button type="button" className="secondary" disabled={report.isPending||analysis.image_quality==='unusable'} onClick={()=>setNote(v=>{const line='AI 輔助觀察（人工確認）：'+analysis.observation;return v.includes(line)?v:[v,line].filter(Boolean).join('\n').slice(0,4000);})}>採用觀察文字</button></div>}
  <div className="flex flex-wrap gap-2">{(choices[t.label]??[]).map(([value,label])=><button type="button" key={value} disabled={report.isPending} className={choice===value?'':'secondary'} aria-pressed={choice===value} onClick={()=>setChoice(value)}>{label}</button>)}</div>
  <label>情況說明（人工確認）<textarea maxLength={4000} value={note} disabled={report.isPending} onChange={e=>setNote(e.target.value)}/></label>
  <div className="flex gap-2"><button type="submit" disabled={!result||report.isPending||analyzing}>確認並送出回報</button><button type="button" className="secondary" disabled={report.isPending||analyzing} onClick={cancelReport}>取消回報</button></div>
  {report.error&&<ErrorView error={report.error}/>}
  {report.isPending&&<p role="status">{upload===undefined?'正在準備回報…':`照片上傳 ${upload}%`}</p>}
 </form>}
 {reportVisible&&createPortal(
  <div ref={reportOverlay} role="presentation" style={{position:'fixed',inset:0,zIndex:1000,background:'rgba(0,0,0,.48)',display:'flex',alignItems:'center',justifyContent:'center',padding:16}}>
   <form ref={reportDialog} tabIndex={-1} role="dialog" aria-modal="true" aria-label={amending?"異常回報":"任務回報"} className="panel space-y-3 staff-report-dialog" style={{width:'min(100%,480px)',maxHeight:'90dvh',overflowY:'auto'}} onKeyDown={e=>{if(!e.currentTarget.contains(e.target as Node)||document.querySelector('[role="dialog"][aria-label="手機相機"]'))return;if(e.key==='Escape'&&!report.isPending&&!amendment.isPending&&!options.isPending){e.preventDefault();cancelReport();}if(e.key==='Tab'){const controls=Array.from(e.currentTarget.querySelectorAll<HTMLElement>('button:not(:disabled),input:not(:disabled):not([type="hidden"]),textarea:not(:disabled),select:not(:disabled),a[href],summary,[tabindex="0"]')).filter(el=>el.getClientRects().length>0);const first=controls[0],last=controls[controls.length-1];if(first&&last&&((e.shiftKey&&(document.activeElement===first||document.activeElement===e.currentTarget))||(!e.shiftKey&&document.activeElement===last))){e.preventDefault();(e.shiftKey?last:first).focus();}}}} onSubmit={e=>{e.preventDefault();if(amending&&options.data&&result&&amendReason.trim()&&!amendment.isPending)amendment.mutate();else if(!t.report&&result&&!report.isPending)report.mutate(result);}}>
    <h2>{amending?'異常回報':'任務回報'}：{t.animal_name} #{t.animal_id}</h2>
    <p>{displayTaskLabel(t.label)}</p>
    {t.report&&!amending?<>
     <p><strong>已回報</strong> · {reportText(t.report.result,null,t.label)} {t.report.note}</p>
     {t.issue&&<p>{t.issue.resolved_at?'問題已解決':'待管理者處理'}</p>}
     <TaskPhotos task={t}/>
     <div className="flex gap-2">
      <button type="button" className="secondary" onClick={openAmendment}>異常回報</button>
      <button type="button" className="secondary" onClick={cancelReport}>關閉</button>
     </div>
    </>:<>
     {amending&&<><p>申請不會直接修改原回報，須管理員批准。</p>{options.isPending&&<p role="status">載入有效回報中…</p>}{options.error&&<ErrorView error={options.error}/>} {options.error&&<button type="button" className="secondary" onClick={()=>options.mutate()}>重新載入</button>}{options.data&&<><p>原始回報：{reportText(options.data.submission_result,null,t.label)} {options.data.submission_note}</p><p>目前有效回報：{reportText(options.data.original_result,null,t.label)} {options.data.original_note}</p><p>希望更正成：</p></>}</>}
     {!follow&&(!amending||options.data)&&<div className="flex flex-wrap gap-2">{(amending?(options.data?.choices??[]).map(c=>[c.code,c.compatibility_only?reportText(c.code,null,t.label):c.title]):(choices[t.label]??[['done','完成任務']])).map(([value,label])=>
      <button type="button" key={value} disabled={report.isPending||amendment.isPending} className={choice===value?'':'secondary'} aria-pressed={choice===value} onClick={()=>setChoice(value)}>{label}</button>)}
     </div>}
     {(t.label==='更新疫苗紀錄'||(amending&&['確認疫苗紀錄','疫苗施打','基礎驅蟲'].includes(t.label)))&&<label>{amending?'希望更正的日期（選填）':'實際施打日期（已有可信紀錄可留空）'}<input type="date" max={taipeiToday()} value={dose} onChange={e=>setDose(e.target.value)}/></label>}
     {(amending||needsNote(result)||photoTask)&&<label>情況說明（選填）<textarea maxLength={4000} value={note} onChange={e=>setNote(e.target.value)}/></label>}
     {(amending||needsNote(result)||photoTask)&&<>
      <CameraCapture albumLimit={4-files.length} disabled={report.isPending||amendment.isPending||files.length>=4} onPhoto={data=>setFiles(prev=>prev.length<4?[...prev,photoFile(data)]:prev)}/>
      <div className="flex flex-wrap gap-2">{files.map((file,i)=><PhotoPreview key={file.name+i} file={file}/>)}</div>
      {files.length>0&&<button type="button" className="secondary" onClick={()=>setFiles([])}>清除照片</button>}
     </>}
     {amending&&<><label>異常原因<textarea required maxLength={2000} value={amendReason} onChange={e=>setAmendReason(e.target.value)}/></label><label>證據參照（既有照片或紀錄編號，選填）<input maxLength={2000} value={evidence} onChange={e=>setEvidence(e.target.value)}/></label><TaskPhotos task={t}/>{amendment.error&&<ErrorView error={amendment.error}/>}</>}
     <div className="flex gap-2">
      <button type="submit" disabled={!result||report.isPending||amendment.isPending||(amending&&(!options.data||!amendReason.trim()))}>{amending?'送出審核申請':'送出回報'}</button>
      <button type="button" className="secondary" disabled={report.isPending||amendment.isPending} onClick={cancelReport}>{amending?'取消申請':'取消回報'}</button>
     </div>
     {report.error&&<ErrorView error={report.error}/>}
     {report.isPending&&<p role="status">{files.length?upload===undefined?'正在準備照片…':upload<100?`照片上傳 ${upload}%`:'照片已上傳，正在儲存回報…':'正在儲存回報…'}</p>}
    </>}
   </form>
  </div>,document.body)}
 </>;
}

export default function StaffHome({userId}:{userId:number}) {
 const correctionQc=useQueryClient();
 const amendments=useQuery({queryKey:['report-amendments',userId],queryFn:api.amendments,refetchInterval:15000});
 const corrections=useQuery({queryKey:['care-corrections',userId],queryFn:api.corrections,refetchInterval:15000});
 const notices=useQuery({queryKey:['care-reversal-notices',userId],queryFn:api.reversalNotifications,refetchInterval:15000});
 const cancelCorrection=useMutation({mutationFn:(id:string)=>api.decideCorrection(id,'withdrawn'),onSuccess:()=>correctionQc.invalidateQueries({queryKey:['care-corrections']})});
 const readNotice=useMutation({mutationFn:api.readReversalNotice,onSuccess:()=>correctionQc.invalidateQueries({queryKey:['care-reversal-notices']})});
 const [day,setDay]=useState(taipeiToday);
 const [weekly,setWeekly]=useState(false);
 const [mobileCalendarMode,setMobileCalendarMode]=useState<'list'|'timeline'>('list');
 const [taskFilter,setTaskFilter]=useState<'all'|'pending'|'done'>('all');
 const [mobile,setMobile]=useState(()=>window.matchMedia('(max-width: 680px)').matches);
 useEffect(()=>{const media=window.matchMedia('(max-width: 680px)');const update=()=>{setMobile(media.matches);setSelectedId(undefined)};media.addEventListener('change',update);return()=>media.removeEventListener('change',update)},[]);
 const [selectedId,setSelectedId]=useState<string>();
 const detail=useRef<HTMLElement>(null);
 const calendar=useRef<HTMLElement>(null);
 const location=useLocation();
 const openedAmendmentRequest=useRef<string>();
 const openedReportRequest=useRef<string>();
 const amendmentParams=new URLSearchParams(location.search);
 const amendmentTarget=amendmentParams.get('amendment')==='1'?amendmentParams.get('task'):null;
 const reportTarget=amendmentParams.get('report')==='1'?amendmentParams.get('task'):null;
 useEffect(()=>{
  const params=new URLSearchParams(location.search);
  const isAmendment=params.get('amendment')==='1';
  if(!isAmendment&&params.get('report')!=='1')return;
  const targetDay=params.get('day');
  if(targetDay&&/^\d{4}-\d{2}-\d{2}$/.test(targetDay))setDay(targetDay);
  else if(!isAmendment)setDay(taipeiToday());
  setWeekly(false);setTaskFilter(isAmendment?'done':'pending');setMobileCalendarMode('list');
  setSelectedId(params.get('task')||undefined);
  requestAnimationFrame(()=>calendar.current?.scrollIntoView({block:'start'}));
 },[location.key,location.search]);
 const query=useQuery({queryKey:['schedule-week','staff',userId,day],queryFn:()=>api.week(day),refetchInterval:15000});
 const today=taipeiToday();
 const tasks=query.data?.tasks??[];
 const worker=query.data?.workers[0];
 const days=weekly?(query.data?.days??[]):[day];
 const periodTasks=tasks.filter(t=>days.includes(t.day??'')&&t.state!=='cancelled');
 const doneCount=periodTasks.filter(t=>t.state==='done').length;
 const visibleTasks=tasks.filter(t=>taskFilter==='all'||(taskFilter==='done'?t.state==='done':t.state!=='done'&&t.state!=='cancelled'));
 const nextTask=periodTasks.filter(t=>t.state!=='done'&&t.day===today&&t.start_time).sort((a,b)=>(a.start_time??'').localeCompare(b.start_time??''))[0];
 const selected=visibleTasks.find(task=>task.task_id===selectedId&&days.includes(task.day??''));
 useEffect(()=>{if(selected)detail.current?.focus();},[selected?.task_id]);
 useChatPageContext({page:'staff_home',selected_date:selected?.day??day,task_id:selected?.task_id,animal_id:selected?.animal_id,intake_date:selected?.intake_date??undefined,filters:{status:taskFilter}});
 const go=(date:string)=>{setDay(date);setSelectedId(undefined);};
 return <section className="space-y-4">
  <div className="hero shelter-section-hero shelter-staff-hero"><div><span className="eyebrow">CARE TEAM</span><h1>照護人員工作台</h1><p>今天的每一項照護，都是動物更好的生活。</p>{worker&&query.data&&<><p>{worker.name} · {weekly?'本週':day===today?'今日':'當日'}已完成 {doneCount} / {periodTasks.length} 項</p><progress aria-label="工作台任務進度" value={doneCount} max={periodTasks.length||1}/></>}</div></div>
  <details className="panel"><summary>我的異常回報（{amendments.data?.filter(a=>['pending','awaiting_impact'].includes(a.status)).length??0} 筆待處理）</summary>
   {amendments.isLoading&&<p role="status">載入申請中…</p>}{amendments.error&&<ErrorView error={amendments.error}/>}
   {amendments.data?.length===0&&<p className="muted">尚無異常回報</p>}
   <div className="space-y-2">{amendments.data?.map(a=><AmendmentCard key={a.request_id} request={a}><AmendmentPhotos request={a}/></AmendmentCard>)}</div>
  </details>
  {(corrections.data?.length??0)>0&&<details className="panel"><summary>我的更正申請</summary>{corrections.data?.map(c=><div key={c.request_id}><p>{c.label??c.task_id} · {correctionStatus(c.status)} · {c.reason} {c.decision_reason??''}</p>{c.status==='pending'&&<button type="button" className="secondary" disabled={cancelCorrection.isPending} onClick={()=>cancelCorrection.mutate(c.request_id)}>撤回申請</button>}</div>)}{cancelCorrection.error&&<ErrorView error={cancelCorrection.error}/>}</details>}
  {(notices.data?.length??0)>0&&<details className="panel" open><summary>任務更正通知</summary>{notices.data?.map(n=><p key={n.notification_id}>{n.kind.startsWith('annual_vaccine_rescheduled:')?'疫苗日期已更正，原指派已釋放':'指派已取消'}：{n.task_id} <button type="button" className="secondary" disabled={readNotice.isPending} onClick={()=>readNotice.mutate(n.notification_id)}>已讀</button></p>)}{readNotice.error&&<ErrorView error={readNotice.error}/>}</details>}
  {corrections.error&&<ErrorView error={corrections.error}/>}{notices.error&&<ErrorView error={notices.error}/>}
  <section ref={calendar} className="panel weekly-board-panel space-y-3" data-personal-calendar-user={userId}>
   <h2>個人日曆</h2>
   {amendmentParams.get('amendment')==='1'&&!selected&&<p role="status">請選擇已完成的任務，再點選「異常回報」。可切換日期查找原回報。</p>}
   {amendmentParams.get('report')==='1'&&!selected&&!query.isLoading&&<p role="status">請選擇自己的待完成任務並自行填寫回報；若指定任務已完成或重新指派，請核對工作台。</p>}
   {worker&&!query.isLoading&&<div className="ux-progress-panel staff-progress-panel">
    <div className="ux-heading"><strong>{weekly?'本週':day===today?'今日':'當日'}任務進度</strong><span>{doneCount}/{periodTasks.length} 已完成</span></div>
    <progress aria-label="任務完成進度" value={doneCount} max={periodTasks.length||1}/>
    <div className="ux-stats"><span>全部 <b>{periodTasks.length}</b></span><span className="ux-success">已完成 <b>{doneCount}</b></span><span className="ux-warning">待完成 <b>{periodTasks.length-doneCount}</b></span></div>
    {nextTask&&<p><strong>今日最早未完成：</strong>{nextTask.start_time} · {nextTask.animal_name} · {displayTaskLabel(nextTask.label)}</p>}
    <div className="ux-tabs" role="group" aria-label="篩選照護任務">{([['all','全部'],['pending','待完成'],['done','已完成']] as const).map(([value,label])=><button type="button" key={value} aria-pressed={taskFilter===value} className={taskFilter===value?'':'secondary'} onClick={()=>{setTaskFilter(value);setSelectedId(undefined)}}>{label}</button>)}</div>
   </div>}
   <div className="weekly-toolbar shelter-calendar-toolbar">
    <button type="button" className="secondary" onClick={()=>go(addDays(day,weekly?-7:-1))}>{weekly?'上一週':'前一天'}</button>
    <button type="button" className="secondary" onClick={()=>go(today)}>今天</button>
    <button type="button" className="secondary" onClick={()=>go(addDays(day,weekly?7:1))}>{weekly?'下一週':'後一天'}</button>
    <input className="shelter-calendar-date" aria-label="排程日期" type="date" value={day} onChange={e=>{if(e.target.value)go(e.target.value);}}/>
    <select className="shelter-calendar-view" aria-label="日曆檢視" value={weekly?'week':'day'} onChange={e=>{setWeekly(e.target.value==='week');setSelectedId(undefined);}}>
     <option value="day">日檢視</option><option value="week">週檢視</option>
    </select>
   </div>
   {query.error&&<ErrorView error={query.error}/>}
   {query.isLoading&&<p role="status">載入任務中…</p>}
   {selected&&<section ref={detail} tabIndex={-1} aria-label="照護任務詳細資料" className="weekly-task-detail staff-task-detail">
    <div className="weekly-detail-heading"><h3>{selected.state==='done'?'已回報任務':'照護任務'}</h3>
     <button type="button" className="secondary" onClick={()=>setSelectedId(undefined)}>關閉</button></div>
    <TaskCard key={selected.task_id} task={selected} amendmentRequest={amendmentTarget===selected.task_id&&openedAmendmentRequest.current!==location.key?location.key:undefined} onAmendmentOpened={key=>{openedAmendmentRequest.current=key;}} reportRequest={reportTarget===selected.task_id&&openedReportRequest.current!==location.key?location.key:undefined} onReportOpened={key=>{openedReportRequest.current=key;}}/>
   </section>}
   {worker&&mobile&&!weekly&&<div className="ux-tabs staff-calendar-mode" role="group" aria-label="當日顯示方式">{([['list','任務清單'],['timeline','時間軸']] as const).map(([mode,label])=><button type="button" key={mode} aria-pressed={mobileCalendarMode===mode} className={mobileCalendarMode===mode?'':'secondary'} onClick={()=>{setMobileCalendarMode(mode);setSelectedId(undefined)}}>{label}</button>)}</div>}
   {worker&&(!mobile||weekly||mobileCalendarMode==='timeline')&&<ScheduleCalendar columns={days.map(date=>({day:date,sid:worker.id,title:date.slice(5)}))}
    shifts={query.data?.shifts??[]} tasks={visibleTasks} onTask={task=>setSelectedId(task.task_id)} selectedId={selectedId} renderInline={weekly||mobile?undefined:task=><TaskCard task={task}/>}/>}
   {worker&&mobile&&!weekly&&mobileCalendarMode==='list'&&<div className="mobile-task-list" role="region" aria-label="當日快速回報"><h3>當日快速回報</h3>{days.map(d=><section key={d}><h3>{d}</h3>{visibleTasks.filter(t=>t.day===d&&t.state!=='cancelled'&&t.task_id!==selectedId).sort((a,b)=>(a.start_time??'').localeCompare(b.start_time??'')).map(t=><TaskCard key={t.task_id} task={t}/>)}{!visibleTasks.some(t=>t.day===d&&t.state!=='cancelled')&&<p className="muted">本日無任務</p>}</section>)}</div>}
   {worker&&!visibleTasks.some(task=>task.day&&days.includes(task.day)&&task.state!=='cancelled')&&<p className="muted">這段期間沒有符合篩選的任務</p>}
  </section>
 </section>;
}

function correctionStatus(status:string){return ({pending:'待審核',awaiting_impact:'待影響確認',amended:'已批准',approved:'已核准',rejected:'未通過',withdrawn:'已撤回',obsolete:'已失效'} as Record<string,string>)[status]??status;}
