import {useEffect,useRef,useState,type ReactNode} from 'react';
import type {LeaveDispositionTask,StaffLeave,WeeklyShift} from '../../services/api';
import {timeGrid} from './scheduleDates';

export function EmployeeEditorDialog({title,busy,onCancel,children}:{title:string;busy:boolean;onCancel:()=>void;children:ReactNode}){
 const dialog=useRef<HTMLDialogElement>(null);
 useEffect(()=>{const element=dialog.current;if(!element)return;element.showModal();return()=>{if(element.open)element.close();};},[]);
 return <dialog ref={dialog} className="panel ux-exit-dialog employee-editor-dialog" aria-label={title} onCancel={e=>{e.preventDefault();if(!busy)onCancel();}}>{children}</dialog>;
}

export default function LeaveEditor({shift,busy,onSave,onCancel,error,affected,onDispose}:{shift:WeeklyShift;busy:boolean;onSave:(value:StaffLeave)=>void;onCancel:()=>void;error?:string;affected?:LeaveDispositionTask[];onDispose:(value:'pool'|'auto')=>void}){
 const [full,setFull]=useState(shift.leave?.full_day??false);
 const [intervals,setIntervals]=useState<[string,string][]>(()=>shift.leave?.intervals.map(([a,b])=>[a,b] as [string,string])??[]);
 const change=(i:number,j:0|1,v:string)=>setIntervals(old=>old.map((pair,n)=>n===i?(j===0?[v,pair[1]]:[pair[0],v]):pair));
 const sorted=[...intervals].sort((a,b)=>a[0].localeCompare(b[0]));
 const valid=sorted.every(([a,b],i)=>/^\d\d:(00|15|30|45)$/.test(a)&&/^\d\d:(00|15|30|45)$/.test(b)&&a>=shift.shift_start&&b<=shift.shift_end&&a<b&&(i===0||sorted[i-1][1]<=a));
 const duration=full?timeGrid(shift.shift_end)-timeGrid(shift.shift_start):sorted.reduce((n,[a,b])=>n+Math.max(0,timeGrid(b)-timeGrid(a)),0);
 return <EmployeeEditorDialog title="設定請假" busy={busy||!!affected} onCancel={onCancel}>{affected?<section className="employee-editor space-y-3" aria-busy={busy}>
  <h3>受影響的工作</h3><ul className="list-disc pl-5">{affected.map(task=><li key={task.task_id}>{task.animal_name} · {task.label} · {task.start_time}–{task.end_time}</li>)}</ul>
  <p>希望如何處理這些工作？</p>
  <div className="weekly-toolbar"><button type="button" disabled={busy} onClick={()=>onDispose('pool')}>放回待指派任務池</button><button type="button" disabled={busy} onClick={()=>onDispose('auto')}>依空閒時段自動改派</button></div>
  {error&&<p role="alert">{error}</p>}
 </section>:<form className="employee-editor space-y-3" aria-busy={busy} onSubmit={e=>{e.preventDefault();if(!busy&&(full||valid))onSave({full_day:full,intervals:full?[]:sorted});}}>
  <h3>{shift.name} · {shift.day}</h3><p className="muted">當日班表 {shift.shift_start}–{shift.shift_end}；不會修改預設工作時間。請假以 15 分鐘為單位。</p>
  <label className="weekly-checkbox"><input type="checkbox" checked={full} disabled={busy} onChange={e=>setFull(e.target.checked)}/>全日請假</label>
  {!full&&<div className="space-y-2">{intervals.map(([a,b],i)=><div className="leave-interval" key={i}>
   <label>第 {i+1} 段開始<input aria-label={`第 ${i+1} 段開始`} type="time" step={900} required value={a} disabled={busy} onChange={e=>change(i,0,e.target.value)}/></label>
   <label>結束<input aria-label={`第 ${i+1} 段結束`} type="time" step={900} required value={b} disabled={busy} onChange={e=>change(i,1,e.target.value)}/></label>
   <button type="button" className="secondary" disabled={busy} onClick={()=>setIntervals(old=>old.filter((_,n)=>n!==i))}>移除第 {i+1} 段</button>
  </div>)}
  {!intervals.length&&<p>未設定部分請假；確認儲存後將清除該日請假設定。</p>}
  <button type="button" className="secondary" disabled={busy||intervals.length>=96} onClick={()=>setIntervals(old=>[...old,['','']])}>＋ 新增請假時段</button></div>}
  <p role="status">{!full&&!valid?'請確認時間完整、在班表內、開始早於結束且不重疊。':`請假區間總長 ${(duration/4).toFixed(2)} 小時（含與原休息時間重疊的部分）`}</p>
  <div className="weekly-toolbar"><button disabled={busy||(!full&&!valid)}>{busy?'儲存中…':'儲存請假'}</button><button type="button" className="secondary" disabled={busy} onClick={onCancel}>取消編輯</button></div>
 {error&&<p role="alert">{error}</p>}
 </form>}</EmployeeEditorDialog>
}
