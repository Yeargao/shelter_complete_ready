import {useEffect,useRef,useState} from 'react';
import {useQuery,useMutation,useQueryClient} from '@tanstack/react-query';
import {Bell} from 'lucide-react';
import {Link} from 'react-router-dom';
import {api} from '../../services/api';
import {displayTaskLabel} from './taskPresentation';
import {ErrorView} from './States';
import {formatTaipeiDateTime} from './scheduleDates';

function readDismissed(key:string):Set<string>{
 try{const data:unknown=JSON.parse(sessionStorage.getItem(key)??'[]');return new Set(Array.isArray(data)?data.filter((id):id is string=>typeof id==='string'):[]);}catch{return new Set();}
}

export default function NotificationCenter({userId,manager}:{userId:number;manager:boolean}){
 const qc=useQueryClient();
 const [open,setOpen]=useState(false);
 const storageKey=`shelter-dismissed-notices:v1:${manager?'manager':'staff'}:${userId}`;
 const [dismissed,setDismissed]=useState(()=>readDismissed(storageKey));
 const dismiss=(id:string)=>{
  const next=new Set([...dismissed,id]);
  try{sessionStorage.setItem(storageKey,JSON.stringify([...next]));}catch{/* Storage unavailable: retain in-memory UI state. */}
  setDismissed(next);
  requestAnimationFrame(()=>{const list=document.getElementById('amendment-notice-list');if(list?.isConnected)list.focus({preventScroll:true});});
 };
 const trigger=useRef<HTMLButtonElement>(null);
 const close=()=>{setOpen(false);trigger.current?.focus({preventScroll:true});};
 const queryKey=['amendment-notifications',userId];
 const query=useQuery({queryKey,queryFn:api.amendmentNotifications,refetchInterval:15000});
 const read=useMutation({mutationFn:api.readAmendmentNotice,onSuccess:()=>qc.invalidateQueries({queryKey})});
 const reversalKey=['care-reversal-notices',userId];
 const affected=useQuery({queryKey:reversalKey,queryFn:api.reversalNotifications,enabled:!manager,refetchInterval:15000});
 const readAffected=useMutation({mutationFn:api.readReversalNotice,onSuccess:()=>qc.invalidateQueries({queryKey:reversalKey})});
 useEffect(()=>{const refresh=()=>{void qc.invalidateQueries({queryKey:['amendment-notifications']});void qc.invalidateQueries({queryKey:['report-amendments']});void qc.invalidateQueries({queryKey:['care-reversal-notices']});};window.addEventListener('shelter-data-changed',refresh);return()=>window.removeEventListener('shelter-data-changed',refresh)},[qc]);
 const notices=(query.data??[]).filter(n=>!dismissed.has('amendment:'+n.notice_id)),affectedNotices=manager?[]:(affected.data??[]).filter(n=>!dismissed.has('reversal:'+n.notification_id)),unread=notices.filter(n=>!n.read_at).length+affectedNotices.length;
 return <div className="amendment-notification-center" onKeyDown={e=>{if(e.key==='Escape')close()}}>
  <button ref={trigger} type="button" className="secondary notice-trigger" aria-expanded={open} aria-controls={open?'amendment-notices':undefined} aria-label={'異常回報通知，'+unread+' 則未讀'} onClick={()=>setOpen(v=>!v)}><Bell size={17} aria-hidden="true"/><span>{unread}</span></button>
  {open&&<section className="panel notice-popover" id="amendment-notices" aria-label="異常回報通知">
   <h2>異常回報通知</h2><p className="muted">關閉通知不會刪除任務或審核紀錄。</p>
   <Link to={manager?'/resources':'/'} onClick={()=>setOpen(false)}>前往{manager?'異常回報審核':'個人工作台'}</Link>
   {query.isLoading&&<p role="status">載入中…</p>}{query.error&&<ErrorView error={query.error}/>}{read.error&&<ErrorView error={read.error}/>}
   {!query.isLoading&&!query.error&&!notices.length&&!affectedNotices.length&&<p>目前沒有通知</p>}
   {!manager&&affected.error&&<ErrorView error={affected.error}/>}{readAffected.error&&<ErrorView error={readAffected.error}/>}
   <div id="amendment-notice-list" className="space-y-2 notice-list" role="region" aria-label="通知清單" tabIndex={0}>{notices.map(n=><article key={n.notice_id} className="notice-item">
    <button type="button" className="secondary notice-dismiss" aria-label="關閉此異常回報通知" onClick={()=>dismiss('amendment:'+n.notice_id)}>×</button><strong>{n.urgent?'重要 · ':''}{n.animal_name??'照護任務'} · {displayTaskLabel(n.label??'異常回報')}</strong>
    <p>{n.message}</p><small>{formatTaipeiDateTime(n.created_at)} · {n.read_at?'已讀':'未讀'}</small>
    {!n.read_at&&<button type="button" className="secondary" disabled={read.isPending} onClick={()=>read.mutate(n.notice_id)}>標記已讀</button>}
   </article>)}{affectedNotices.map(n=>{
    let payload:{label?:string;day?:string;quarters?:number}={};try{payload=JSON.parse(n.payload)??{}}catch{}
    return <article key={n.notification_id} className="notice-item"><button type="button" className="secondary notice-dismiss" aria-label="關閉此任務通知" onClick={()=>dismiss('reversal:'+n.notification_id)}>×</button><strong>{displayTaskLabel(payload.label??'照護任務')}</strong>
     <p>{n.kind.startsWith('annual_vaccine_rescheduled:')?'疫苗日期已更正，原指派已釋放':'原指派已取消'}{payload.day?' · '+payload.day:''}{typeof payload.quarters==='number'?' · '+payload.quarters*15+' 分鐘':''}</p>
     <small>任務 #{n.task_id.slice(-6)} · {formatTaipeiDateTime(n.created_at)}</small>
     <button type="button" className="secondary" disabled={readAffected.isPending} onClick={()=>readAffected.mutate(n.notification_id)}>標記已讀</button></article>
   })}</div>
  </section>}
 </div>;
}
