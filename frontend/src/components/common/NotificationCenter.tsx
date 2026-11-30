import {useEffect,useState} from 'react';
import {useQuery,useMutation,useQueryClient} from '@tanstack/react-query';
import {Bell} from 'lucide-react';
import {Link} from 'react-router-dom';
import {api} from '../../services/api';
import {displayTaskLabel} from './taskPresentation';
import {ErrorView} from './States';
export default function NotificationCenter({userId,manager}:{userId:number;manager:boolean}){
 const qc=useQueryClient();
 const [open,setOpen]=useState(false);
 const queryKey=['amendment-notifications',userId];
 const query=useQuery({queryKey,queryFn:api.amendmentNotifications,refetchInterval:15000});
 const read=useMutation({mutationFn:api.readAmendmentNotice,onSuccess:()=>qc.invalidateQueries({queryKey})});
 useEffect(()=>{const refresh=()=>{void qc.invalidateQueries({queryKey:['amendment-notifications']});void qc.invalidateQueries({queryKey:['report-amendments']});};window.addEventListener('shelter-data-changed',refresh);return()=>window.removeEventListener('shelter-data-changed',refresh)},[qc]);
 const notices=query.data??[],unread=notices.filter(n=>!n.read_at).length;
 return <div className="amendment-notification-center" onKeyDown={e=>{if(e.key==='Escape')setOpen(false)}}>
  <button type="button" className="secondary notice-trigger" aria-expanded={open} aria-controls={open?'amendment-notices':undefined} aria-label={'異常回報通知，'+unread+' 則未讀'} onClick={()=>setOpen(v=>!v)}><Bell size={17} aria-hidden="true"/><span>{unread}</span></button>
  {open&&<section className="panel notice-popover" id="amendment-notices" aria-label="異常回報通知">
   <h2>異常回報通知</h2><p className="muted">登入後每 15 秒更新；閱讀不代表已完成審核。</p>
   <Link to={manager?'/resources':'/'} onClick={()=>setOpen(false)}>前往{manager?'異常回報審核':'個人工作台'}</Link>
   {query.isLoading&&<p role="status">載入中…</p>}{query.error&&<ErrorView error={query.error}/>}{read.error&&<ErrorView error={read.error}/>}
   {!query.isLoading&&!query.error&&!notices.length&&<p>目前沒有通知</p>}
   <div className="space-y-2 notice-list" role="region" aria-label="通知清單" tabIndex={0}>{notices.map(n=><article key={n.notice_id} className="notice-item">
    <strong>{n.urgent?'重要 · ':''}{n.animal_name??'照護任務'} · {displayTaskLabel(n.label??'異常回報')}</strong>
    <p>{n.message}</p><small>{new Date(n.created_at).toLocaleString('zh-TW',{timeZone:'Asia/Taipei'})} · {n.read_at?'已讀':'未讀'}</small>
    {!n.read_at&&<button type="button" className="secondary" disabled={read.isPending} onClick={()=>read.mutate(n.notice_id)}>標記已讀</button>}
   </article>)}</div>
  </section>}
 </div>;
}
