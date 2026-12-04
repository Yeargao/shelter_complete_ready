import {useEffect,useRef,type PointerEvent} from 'react';

export type TouchSlot={staffId:number;day:string;start:string};
export type TouchDrag={start:()=>boolean;finish:(slot:TouchSlot|null)=>void};

// Only this dedicated handle disables touch scrolling. The rest of the card and
// calendar remains scrollable; tapping the card opens the existing accessible form.
export default function TouchDragHandle({drag}:{drag:TouchDrag}){
 const current=useRef(drag);current.current=drag;
 const active=useRef<{id:number;x:number;y:number;frame:number;hover:HTMLElement|null}|null>(null);
 const locate=(x:number,y:number)=>{
  const top=document.elementFromPoint(x,y);
  if(!top?.closest('.weekly-slots'))return null;
  return (document.elementsFromPoint(x,y).find(e=>e instanceof HTMLElement&&e.matches('[data-schedule-slot][data-drop]')) as HTMLElement|undefined)??null;
 };
 const highlight=()=>{
  const a=active.current;if(!a)return;
  const target=locate(a.x,a.y);
  if(a.hover!==target){if(a.hover)delete a.hover.dataset.hover;a.hover=target;if(target)target.dataset.hover='true';}
  const calendar=document.querySelector<HTMLElement>('.weekly-scroll');
  const main=document.querySelector<HTMLElement>('.main-column');
  const edge=44;
  const delta=(value:number,min:number,max:number)=>value<min+edge?-12:value>max-edge?12:0;
  if(calendar){const r=calendar.getBoundingClientRect();if(a.x>=r.left&&a.x<=r.right&&a.y>=r.top&&a.y<=r.bottom){calendar.scrollBy(delta(a.x,r.left,r.right),delta(a.y,r.top,r.bottom));}}
  if(main){const r=main.getBoundingClientRect();if(a.y>=r.top&&a.y<=r.bottom)main.scrollBy(0,delta(a.y,r.top,r.bottom));}
  a.frame=requestAnimationFrame(highlight);
 };
 const clear=()=>{const a=active.current;if(!a)return;cancelAnimationFrame(a.frame);if(a.hover)delete a.hover.dataset.hover;active.current=null;};
 useEffect(()=>()=>{if(active.current)clear();},[]);
 const down=(e:PointerEvent<HTMLSpanElement>)=>{
  if(e.pointerType==='mouse'||active.current)return;
  e.preventDefault();e.stopPropagation();
  if(!current.current.start())return;
  try{e.currentTarget.setPointerCapture(e.pointerId);}catch{current.current.finish(null);return;}
  active.current={id:e.pointerId,x:e.clientX,y:e.clientY,frame:0,hover:null};
  active.current.frame=requestAnimationFrame(highlight);
 };
 const move=(e:PointerEvent<HTMLSpanElement>)=>{const a=active.current;if(a?.id!==e.pointerId)return;e.preventDefault();e.stopPropagation();a.x=e.clientX;a.y=e.clientY;};
 const finish=(e:PointerEvent<HTMLSpanElement>,cancel=false)=>{
  if(active.current?.id!==e.pointerId)return;e.preventDefault();e.stopPropagation();
  const element=cancel?null:locate(e.clientX,e.clientY);
  const dataset:DOMStringMap=element?.dataset??{};
  const {staffId,day,start}=dataset;clear();
  if(e.currentTarget.hasPointerCapture(e.pointerId))e.currentTarget.releasePointerCapture(e.pointerId);
  current.current.finish(staffId&&day&&start?{staffId:Number(staffId),day,start}:null);
 };
 return <span className="touch-drag-handle" data-touch-drag-handle aria-hidden="true" title="按住此處拖曳" onPointerDown={down} onPointerMove={move} onPointerUp={e=>finish(e)} onPointerCancel={e=>finish(e,true)} onLostPointerCapture={e=>finish(e,true)} onClick={e=>{e.preventDefault();e.stopPropagation();}}>⠿</span>;
}
