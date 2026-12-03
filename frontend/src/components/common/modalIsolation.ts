import {useLayoutEffect,type RefObject} from 'react';

// Count nested acquisitions so either cleanup order restores the original
// inert state of each body sibling. ARIA alone does not isolate the AX tree.
const held=new Map<HTMLElement,{count:number;original:boolean}>();
export function useModalIsolation(active:boolean,overlay:RefObject<HTMLDivElement>){
 useLayoutEffect(()=>{
  const portal=overlay.current;
  if(!active||!portal||portal.parentElement!==document.body)return;
  const siblings=Array.from(document.body.children).filter((element):element is HTMLElement=>
   element instanceof HTMLElement&&element!==portal&&!element.matches('script,style,link,template'));
  for(const element of siblings){
   const entry=held.get(element);
   if(entry)entry.count++;
   else held.set(element,{count:1,original:element.inert});
   element.inert=true;
  }
  return()=>{
   for(const element of siblings){
    const entry=held.get(element);
    if(!entry)continue;
    if(--entry.count===0){
     element.inert=entry.original;
     held.delete(element);
    }
   }
  };
 },[active,overlay]);
}
