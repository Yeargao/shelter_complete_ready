import {useEffect,useRef} from 'react';
import type { DragEvent, ReactNode } from 'react';
import type {WeeklyShift, WeeklyTask} from '../../services/api';
import {gridTime, lunchBreak, timeGrid} from './scheduleDates';
import {displayTaskLabel} from './taskPresentation';
import TouchDragHandle,{type TouchDrag} from './TouchDragHandle';
import {timelineColumns} from './timelineLayout';
import '../../pages/ResourceBoard.css';

export type ScheduleColumn = {day:string; sid?:number; title:string};
type DragControls = {
 start:(event:DragEvent,task:WeeklyTask)=>void;
 end:()=>void;
 canMove:(task:WeeklyTask)=>boolean;
 reason?:(shift:WeeklyShift|undefined,day:string,start:number)=>string;
 drop:(id:string,column:ScheduleColumn,start:string,reason:string)=>void;
 duration?:number;
 native?:boolean;
 touch?:(task:WeeklyTask)=>TouchDrag;
};

export const priorityName = ['優先處理','待確認','一般處理','一般','例行'];

export default function ScheduleCalendar({columns, shifts, tasks, onTask, drag, selectedId, renderInline}:{
 columns:ScheduleColumn[]; shifts:WeeklyShift[]; tasks:WeeklyTask[];
 onTask:(task:WeeklyTask)=>void; drag?:DragControls; selectedId?:string; renderInline?:(task:WeeklyTask)=>ReactNode;
}) {
 const target=useRef<HTMLDivElement|null>(null);
 const live=useRef<HTMLDivElement|null>(null);
 const clearTarget=()=>{if(target.current){delete target.current.dataset.hover;target.current=null;}if(live.current&&live.current.textContent)live.current.textContent='';};
 useEffect(()=>{if(!drag?.reason)clearTarget();},[Boolean(drag?.reason)]);
 const placed = tasks.filter(t=>t.day&&t.start_time&&t.state!=='cancelled'
  &&columns.some(c=>c.day===t.day&&c.sid===t.staff_id));
 const activeShifts = shifts.filter(s=>columns.some(c=>c.day===s.day&&c.sid===s.id));
 const first=Math.min(36,...activeShifts.map(s=>timeGrid(s.shift_start)),...placed.map(t=>timeGrid(t.start_time)));
 const last=Math.max(68,...activeShifts.map(s=>timeGrid(s.shift_end)),...placed.map(t=>t.end_time?timeGrid(t.end_time):timeGrid(t.start_time)+t.hours*4));
 const ticks=Array.from({length:last-first},(_,i)=>first+i);
 // Personal day cards contain report controls: keep the full 66px quarter-hour scale
 // for every staff account, regardless of task count or duration.
 const rowHeight=drag?88*0.75:renderInline?66:88;
 // Both personal views use the same lunch height and the same coordinate function.
 const lunchHeight=rowHeight;
 const gridTicks=ticks.filter(tick=>tick<=lunchBreak[0]||tick>=lunchBreak[1]);
 const lunchTicks=lunchBreak[1]-lunchBreak[0];
 const gridOffset=(tick:number)=>(tick-first-Math.max(0,Math.min(lunchTicks,tick-lunchBreak[0]))*(1-lunchHeight/(rowHeight*lunchTicks)))*rowHeight;
 const slotHeight=(tick:number)=>gridOffset(tick===lunchBreak[0]?Math.min(last,lunchBreak[1]):tick+1)-gridOffset(tick);
 // Endpoints are authoritative: a 13:30–14:30 task spans all four quarter-hour cells.
 const taskEnd=(task:WeeklyTask)=>task.end_time?timeGrid(task.end_time):timeGrid(task.start_time)+task.hours*4;
 if(!columns.length)return <p className="muted">此處沒有可顯示的員工班表</p>;
 return <div className={`weekly-scroll${columns.length===7?' weekly-scroll--seven':''}${!drag&&!renderInline?' weekly-scroll--personal-week':''}`} role="region" aria-label="排程時間表" tabIndex={0}
  onDragOverCapture={drag?.reason?e=>{const rect=e.currentTarget.getBoundingClientRect();const edge=36;
   const dx=e.clientX<rect.left+edge?-12:e.clientX>rect.right-edge?12:0;
   const dy=e.clientY<rect.top+edge?-12:e.clientY>rect.bottom-edge?12:0;
   if(dx||dy)e.currentTarget.scrollBy(dx,dy);}:undefined}
  onDragEnd={clearTarget}>
  <div className="weekly-calendar" style={{'--slot-height':`${rowHeight}px`,'--lunch-height':`${lunchHeight}px`} as React.CSSProperties}>
   <div className="weekly-times"><header>臺灣時間</header>{gridTicks.map(tick=><div key={tick}
    className={tick%4===0?'hour-line':''} style={{height:slotHeight(tick),boxSizing:'border-box'}} data-lunch={tick===lunchBreak[0]||undefined}>{tick%4===0||tick===lunchBreak[0]||tick===lunchBreak[1]?gridTime(tick):''}</div>)}</div>
   {columns.map(column=>{
    const daily=placed.filter(t=>t.day===column.day&&t.staff_id===column.sid);
    const shift=activeShifts.find(s=>s.id===column.sid&&s.day===column.day);
    const lanes=timelineColumns(daily.map(t=>({task_id:t.task_id,s:timeGrid(t.start_time),e:taskEnd(t)})));
    const laneCount=Math.max(1,...Array.from(lanes.values()).map(l=>l.count));
    const laneWidth=Math.max(260,...daily.map(t=>{
     const duration=taskEnd(t)-timeGrid(t.start_time);
     const font=duration>=4?24:duration>=2?18:12;
     return Math.max(t.animal_name.length,displayTaskLabel(t.label).length)*font+36;
    }));
    const progress=`完成 ${daily.filter(t=>t.state==='done').length}/${daily.length}`;
    const assigned=daily.reduce((total,t)=>total+t.hours,0).toFixed(2);
    return <div className="weekly-column" key={column.day+'-'+column.sid} data-date={column.day} style={!drag&&!renderInline?{minWidth:laneCount*laneWidth}:undefined}>
     <header><strong>{column.title}</strong>
      {drag?<><small>已排 {assigned}h</small><small>可再排 {shift?.assignable_hours?.toFixed(2)??'—'}h</small></>:
       <small title="已排時數／今日可用時數">已排／可用 {assigned}/{shift?.daily_capacity_hours?.toFixed(2)??'—'}h</small>}
      <small>{progress}{shift?.leave?.full_day?' · 全日請假':shift?.leave?.intervals.length?' · 部分請假':''}</small></header>
     <div className="weekly-slots">
      {gridTicks.map(tick=>{
       const reason=drag?.reason?.(shift,column.day,tick);
       const lunch=tick>=lunchBreak[0]&&tick<lunchBreak[1];
       const leave=Boolean(shift&&(shift.leave?.full_day?tick>=timeGrid(shift.shift_start)&&tick<timeGrid(shift.shift_end):shift.leave?.intervals.some(([a,b])=>tick<timeGrid(b)&&(lunch?lunchBreak[1]:tick+1)>timeGrid(a))));
       return <div key={tick} className={tick%4===0?'hour-line':''} style={{height:slotHeight(tick),boxSizing:'border-box','--preview-height':`${Math.max(0,gridOffset(tick+(drag?.duration??0)*4)-gridOffset(tick))}px`} as React.CSSProperties} data-drop={reason===undefined?undefined:reason?'blocked':'allowed'}
        data-schedule-slot={true} data-staff-id={column.sid} data-day={column.day} data-start={gridTime(tick)} data-leave={leave||undefined} data-lunch={lunch||undefined} title={reason||(leave?'請假時段':undefined)||(lunch?'11:30–13:30 休息，暫停派工':undefined)}
        onDragOver={drag&&reason!==undefined?e=>{e.preventDefault();e.dataTransfer.dropEffect=reason?'none':'move';
         if(target.current!==e.currentTarget){if(target.current)delete target.current.dataset.hover;target.current=e.currentTarget;target.current.dataset.hover='true';}
         const description=`${shift?.name??column.title} · ${column.day} · ${gridTime(tick)}–${gridTime(tick+(drag.duration??0)*4)} · ${reason||'可放置'}`;
         if(live.current&&live.current.textContent!==description)live.current.textContent=description;}:undefined}
        onDragLeave={drag&&reason!==undefined?e=>{if(target.current!==e.currentTarget)return;const next=e.relatedTarget;
         if(next instanceof Element&&(e.currentTarget.contains(next)||next.closest('.weekly-slots>div[data-drop]')))return;
         clearTarget();}:undefined}
        onDrop={drag&&reason!==undefined?e=>{e.preventDefault();e.stopPropagation();clearTarget();drag.drop(e.dataTransfer.getData('text/plain'),column,gridTime(tick),reason);}:undefined}>
        {tick===lunchBreak[0]&&<span className="lunch-label">11:30–13:30 休息</span>}{leave&&!lunch&&<span className="leave-slot-label">請假</span>}</div>;
      })}
      {daily.map(task=>{
       const start=timeGrid(task.start_time);
       const priority=task.display_priority??task.priority;
       const label=displayTaskLabel(task.label);
       const minutes=(taskEnd(task)-start)*15;
       const lane=lanes.get(task.task_id)??{index:0,count:1};
       const title=`${task.start_time}–${task.end_time} · ${task.animal_name} · ${label}${task.state==='done'?' · 已完成':''}${task.locked?' · 已鎖定':''}`;
       const movable=Boolean(drag?.canMove(task));
       if(renderInline)return <div key={task.task_id} className="weekly-event weekly-event--staff-inline" data-personal="true" data-personal-minutes={minutes} data-priority={priority} data-done={task.state==='done'}
        style={{top:gridOffset(start)+1,height:Math.max(2,gridOffset(taskEnd(task))-gridOffset(start)-2),
         left:`calc(${lane.index*100/lane.count}% + 2px)`,right:`calc(${(lane.count-lane.index-1)*100/lane.count}% + 2px)`}}>
        {renderInline(task)}
       </div>;
       return <button type="button" key={task.task_id} className="weekly-event weekly-event--three-lines" data-priority={priority}
        data-done={task.state==='done'} data-manager-minutes={drag?minutes:undefined} data-personal-minutes={!drag?minutes:undefined} data-personal={!drag||undefined} draggable={movable&&drag?.native!==false} aria-pressed={selectedId===task.task_id}
        onDragStart={movable&&drag?.native!==false?e=>drag?.start(e,task):undefined} onDragEnd={movable?drag?.end:undefined}
        onClick={()=>onTask(task)} title={title} aria-label={title}
        style={{top:gridOffset(start)+1,height:Math.max(2,gridOffset(taskEnd(task))-gridOffset(start)-2),
         left:`calc(${lane.index*100/lane.count}% + 2px)`,right:`calc(${(lane.count-lane.index-1)*100/lane.count}% + 2px)`}}>
        {movable&&drag?.touch&&<TouchDragHandle drag={drag.touch(task)}/>}
        <span className="weekly-event-time"><span className="weekly-dot" aria-hidden="true"/>{task.start_time}–{task.end_time}</span>
        <span className="weekly-event-animal">{task.animal_name}</span>
        <span className="weekly-event-label">{label}</span>
       </button>;
      })}
     </div>
    </div>;
   })}
  </div>
  {drag?.reason&&<div className="schedule-target-preview" ref={live} role="status" aria-live="polite"/>}
 </div>;
}
