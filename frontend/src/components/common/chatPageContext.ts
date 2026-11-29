import {useEffect} from 'react';

export type PageContext={
 page:'animal_detail'|'animal_list'|'staff_home'|'resources'|'health'|'dashboard'|'other';
 animal_id?:number;task_id?:string;selected_date?:string;intake_date?:string;filters?:Record<string,string>;
};
let current:PageContext|undefined;
export function useChatPageContext(value:PageContext){
 const encoded=JSON.stringify(value);
 useEffect(()=>{
  const next=JSON.parse(encoded) as PageContext;
  current=next;
  return ()=>{if(current===next)current=undefined};
 },[encoded]);
}
export function readChatPageContext(page:PageContext['page']){
 return current?.page===page?current:undefined;
}
