import {useEffect,useRef,useState} from 'react';
import {useQuery,useMutation} from '@tanstack/react-query';
import {Link} from 'react-router-dom';
import {api,type AdoptionResult,type AdoptionQuestionnaire} from '../services/api';
const TYPES:Record<string,string>={resilient:'心理韌性者',calm_leader:'冷靜領導者',conscientious_organizer:'盡責組織者',creative_thinker:'創意思考者',overcontrolled:'過度自控者',unclassified:'尚無明確類型'};
const PAGE_SIZE=15;
function Questionnaire({data}:{data:AdoptionQuestionnaire}){
 const [answers,setAnswers]=useState<Record<string,number>>({});
 const [page,setPage]=useState(0),[consent,setConsent]=useState(false);
 const [result,setResult]=useState<AdoptionResult|null>(null);
 const heading=useRef<HTMLHeadingElement>(null);
 const mutation=useMutation({mutationFn:api.adoptionRecommend,onSuccess:setResult,gcTime:0});
 const pages=Math.ceil(data.items.length/PAGE_SIZE),items=data.items.slice(page*PAGE_SIZE,(page+1)*PAGE_SIZE);
 const count=Object.keys(answers).length,complete=items.every(i=>answers[i.id]!==undefined);
 useEffect(()=>{heading.current?.focus()},[page,result]);
 function reset(){setAnswers({});setPage(0);setResult(null);setConsent(false);mutation.reset()}
 if(result)return <div className="space-y-4">
   <div className="panel space-y-2">
    <h2 ref={heading} tabIndex={-1}>媒合結果（研究原型）</h2>
    <p>人格類型：{TYPES[result.human_type]??'尚無明確類型'}</p>
    <p>候選犬隻：{result.candidate_count}，資料不足：{result.excluded_count}</p>
    {result.limitations.map(t=><p key={t} className="muted">{t}</p>)}
    <button type="button" className="secondary" onClick={reset}>重新填寫</button>
   </div>
   {!result.recommendations.length&&<div role="status" className="panel">目前沒有可推薦的研究犬。</div>}
   {result.recommendations.map(d=><article className="panel space-y-2" key={d.animal_id}>
    <h3>第 {d.rank} 名 · <Link to={'/animals/'+d.animal_id}>{d.name}</Link></h3>
    <p>{d.breed??'品種未知'} · {d.age_months===null?'年齡未知':d.age_months+' 個月（觀測時）'}</p>
    <p>犬隻類別：{d.trait_label}</p><p>{d.reason}</p>
    <p className="muted">研究用餘弦相似度：{d.similarity.toFixed(3)}（非成功率）</p>
   </article>)}
  </div>;
 return <div className="panel space-y-4">
  <h2 ref={heading} tabIndex={-1}>領養媒合問卷</h2>
  <p>原始 IPIP-NEO-300 英文題目；目前未提供經驗證的中文版。每題依自己的實際情況作答。</p>
  <label className="flex items-start gap-2"><input type="checkbox" checked={consent} onChange={e=>setConsent(e.target.checked)} disabled={mutation.isPending}/>我了解這是研究展示，不會自動核准領養，答案不會儲存到收容所資料庫。</label>
  <p role="status">已完成 {count} / {data.items.length} 題 · 第 {page+1} / {pages} 頁</p>
  {consent&&<form className="space-y-4" onSubmit={e=>{e.preventDefault();if(mutation.isPending||!complete)return;if(page+1<pages){setPage(page+1);return}if(count===data.items.length)mutation.mutate({questionnaire_version:data.questionnaire_version,answers})}}>
   {items.map((item,i)=><fieldset className="space-y-2 min-w-0" key={item.id} disabled={mutation.isPending}>
    <legend className="font-medium break-words" lang="en">{page*PAGE_SIZE+i+1}. {item.text}</legend>
    <div className="flex flex-wrap gap-2">{data.options.map(option=><label className="flex items-center gap-1" key={option.value}>
     <input required type="radio" name={'item-'+item.id} value={option.value} checked={answers[item.id]===option.value} onChange={()=>setAnswers(a=>({...a,[item.id]:option.value}))}/>{option.label}
    </label>)}</div>
   </fieldset>)}
   {mutation.error&&<p role="alert">{mutation.error instanceof Error?mutation.error.message:'媒合失敗'}</p>}
   <div className="flex flex-wrap gap-2">
    <button type="button" className="secondary" disabled={page===0||mutation.isPending} onClick={()=>setPage(p=>p-1)}>上一頁</button>
    <button type="submit" disabled={!complete||mutation.isPending||(page+1===pages&&count!==data.items.length)}>{mutation.isPending?'計算中…':page+1===pages?'取得推薦':'下一頁'}</button>
   </div>
  </form>}
 </div>
}
export default function AdoptionPage(){
 const query=useQuery({queryKey:['adoption-questionnaire'],queryFn:api.adoptionQuestionnaire,retry:false,refetchOnWindowFocus:false});
 return <section className="space-y-5">
  <div><h1>領養</h1><p className="muted">人犬性格媒合 · 研究展示</p></div>
  <div className="panel space-y-3">
   <p>研究犬並非真實待領養犬，醫療與行政資料屬展示模擬。推薦不代表領養成功率或核准，不會修改動物或照護紀錄。</p>
   {query.isPending?<p role="status">正在檢查問卷與模型…</p>:query.isError?<p role="alert">{query.error instanceof Error?query.error.message:'領養媒合暫時無法使用'}</p>:null}
   {query.isError&&<button type="button" className="secondary" onClick={()=>{if(!query.isFetching)void query.refetch()}} aria-disabled={query.isFetching}>重新檢查</button>}
  </div>
  {query.data&&<Questionnaire key={query.data.questionnaire_version+':'+query.data.model_version} data={query.data}/>}
 </section>
}
