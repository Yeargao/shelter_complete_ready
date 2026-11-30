import type {ReactNode} from 'react';
import type {AmendmentRequest} from '../../services/api';
import {displayTaskLabel,reportText,taskTypePriority} from './taskPresentation';
import '../../pages/ResourceBoard.css';
export default function AmendmentCard({request:a,children}:{request:AmendmentRequest;children?:ReactNode}){
 const label=a.label??a.task_id;
 const status=({pending:'待審核',awaiting_impact:'待影響確認',amended:'已批准',rejected:'未通過',obsolete:'已失效',withdrawn:'已撤回'} as Record<string,string>)[a.status]??a.status;
 return <article className="weekly-task amendment-task-card" data-priority={taskTypePriority(label)} data-amendment-request={a.request_id}>
  <div className="amendment-task-heading"><strong><span className="weekly-dot" aria-hidden="true"/>{displayTaskLabel(label)} · {a.animal_name??('#'+a.animal_id)}</strong><span className="status">{status}</span></div>
  <dl><div><dt>原回報</dt><dd>{reportText(a.original_result,null,label)} {a.original_note}</dd></div><div><dt>更正內容</dt><dd>{reportText(a.proposed_result,null,label)} {a.proposed_note??a.original_note}</dd></div><div><dt>異常原因</dt><dd>{a.reason}</dd></div>{a.review_reason&&<div><dt>審核說明</dt><dd>{a.review_reason}</dd></div>}</dl>
  {a.proposed_date&&<p>更正日期：{a.proposed_date}</p>}
  {children}
 </article>;
}
