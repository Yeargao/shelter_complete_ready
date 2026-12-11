import {displayText} from '../services/displayValues';
import {stayLabel} from '../services/stayDuration';
import {analysisStatusLabel} from './AdoptionAnalysisDetail';
import {useEffect,useRef,useState} from 'react';
import {useQuery,useMutation} from '@tanstack/react-query';
import {Link} from 'react-router-dom';
import {api,type AdoptionResult,type AdoptionQuestionnaire} from '../services/api';
import {ArrowRight,PawPrint} from 'lucide-react';
const PAGE_SIZE=6;
function Questionnaire({data}:{data:AdoptionQuestionnaire}){
 const speed=data.questionnaire_version==='adoption-priority-v1';
 const synthetic=data.data_scope==='bifor_synthetic_showcase';
 const showcase=data.data_scope==='showcase_current_review';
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
    <h2 ref={heading} tabIndex={-1}>{speed?'領養優先推薦':'媒合結果'}</h2>
    <p>候選動物：{result.candidate_count}，不符合條件：{result.excluded_count}{speed?'，待確認：'+(result.needs_review_count??0):''}{showcase?'（不適用物種：'+(result.not_applicable_count??0)+'，已計入不符合條件）':''}</p>
    {result.limitations.map(t=><p key={t} className="muted">{displayText(t)}</p>)}
    <button type="button" className="secondary" onClick={reset}>重新填寫</button>
   </div>
   {!result.recommendations.length&&<div role="status" className="panel">目前沒有符合條件的動物。</div>}
   {result.recommendations.map(d=><article className="panel space-y-2" key={d.animal_id}>
    <h3>第 {d.rank} 名 · <Link to={'/animals/'+d.animal_id}>{d.name}</Link></h3>
    {speed?<><p>{d.species==='dog'?'狗':d.species==='cat'?'貓':'物種未知'} · {displayText(d.breed??'品種未知')} · {d.age_months===null?'年齡未知':d.age_months+' 個月'}</p>
    <p>驅蟲：{d.dewormed==='yes'?'已完成':'尚未完成'} · 疫苗：{d.vaccinated==='yes'?'已接種':'尚未接種'} · 絕育：{d.sterilized==='yes'?'已絕育':'尚未絕育'} · 健康：{synthetic?(d.health==='healthy'?'健康':'傷病照護'):showcase?(d.health==='healthy'?'健康（已核對）':'傷病照護（已核對）'):(d.health==='healthy'?'歷史健康':'歷史輕微健康問題')}</p>
    <p className="muted">領養難度：{d.predicted_adoption_speed?.toFixed(3)??'不可用'} / 4（越高越優先，非天數）</p></>:<>
    <p>{displayText(d.breed??'品種未知')} · {({baby:'幼犬',young:'年輕犬',adult:'成犬',senior:'高齡犬'} as Record<string,string>)[d.age_class??'']??'年齡未知'} · {({small:'小型',medium:'中型',large:'大型','extra large':'超大型'} as Record<string,string>)[d.size_class??'']??'體型未知'}</p>
    <p>{d.trait_label}</p><p>{d.reason}</p>
    <p className="muted">媒合相似度：{d.similarity?.toFixed(3)??'不可用'}（非成功率）</p></>}
   </article>)}
  </div>;
 return <div className="panel space-y-4">
  <h2 ref={heading} tabIndex={-1}>領養媒合問卷</h2>
  <p>{speed?'請選擇能接受的照護條件，先篩選符合的動物，再依預測領養難度排序。':'歷史 PetMatch 問卷：依照家庭條件與犬隻偏好回答。'}</p>
  <label className="flex items-start gap-2"><input type="checkbox" checked={consent} onChange={e=>setConsent(e.target.checked)} disabled={mutation.isPending}/>我了解這是研究展示，不會自動核准領養，答案不會儲存到收容所資料庫。</label>
  <p role="status">已完成 {count} / {data.items.length} 題 · 第 {page+1} / {pages} 頁</p>
  {consent&&<form className="space-y-4" onSubmit={e=>{e.preventDefault();if(mutation.isPending||!complete)return;if(page+1<pages){setPage(page+1);return}if(count===data.items.length)mutation.mutate({questionnaire_version:data.questionnaire_version,answers})}}>
   {items.map((item,i)=><fieldset className="space-y-2 min-w-0" key={item.id} disabled={mutation.isPending}>
    <legend className="font-medium break-words">{page*PAGE_SIZE+i+1}. {item.text}</legend>
    <div className="flex flex-wrap gap-2">{item.options.map(option=><label className="flex items-center gap-1" key={option.value}>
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
const FILTERS=[
 ['dewormed','驅蟲已完成','yes'],['vaccinated','疫苗已接種','yes'],
 ['sterilized','已絕育','yes'],['health','健康（不需傷病照護）','healthy']
] as const;
const careLabel = (value?:string) => value==='yes'?'已完成':value==='no'?'未完成':'未確認';
function Browse({visual}:{visual:boolean}){
 const [input,setInput]=useState('');
 const [submitted,setSubmitted]=useState('');
 const [filters,setFilters]=useState<Record<string,boolean>>({});
 const [offset,setOffset]=useState(0);
 const [pageRequested,setPageRequested]=useState(false);
 const [invalid,setInvalid]=useState(false);
 const query=useQuery({queryKey:['adoption-browse',submitted],queryFn:({signal})=>api.adoptionSnapshot(submitted,signal),retry:false,refetchOnWindowFocus:false,refetchOnReconnect:false,staleTime:Infinity,gcTime:0});
 const displayFilters=Object.fromEntries(FILTERS.filter(([field])=>filters[field]).map(([field,,value])=>[field,value]));
 const snapshotId=query.data?.snapshot_id;
 const usePage=pageRequested||Object.keys(displayFilters).length>0||offset>0;
 const pageQuery=useQuery({queryKey:['adoption-snapshot-page',snapshotId,offset,displayFilters],queryFn:({signal})=>api.adoptionSnapshotPage(snapshotId!,{offset,limit:12,display_filters:displayFilters},signal),enabled:!!snapshotId&&usePage&&!query.isFetching&&!invalid,retry:false,refetchOnWindowFocus:false,refetchOnReconnect:false,gcTime:0});
 const busy=query.isFetching||pageQuery.isFetching;
 const result=usePage?pageQuery.data:query.data;
 const error=query.error||(usePage?pageQuery.error:null);
 useEffect(()=>{if(!snapshotId)return;const invalidate=()=>setInvalid(true);window.addEventListener('shelter-data-changed',invalidate);const timer=window.setTimeout(invalidate,300000);return()=>{window.removeEventListener('shelter-data-changed',invalidate);window.clearTimeout(timer)}},[snapshotId]);
 const restart=(q:string)=>{setOffset(0);setPageRequested(Object.values(filters).some(Boolean));setInvalid(false);if(q===submitted)void query.refetch();else setSubmitted(q)};
 const changeFilters=(next:Record<string,boolean>)=>{setOffset(0);setPageRequested(true);setFilters(next)};
 const normalized=input.normalize('NFKC');
 const isChinese=/[\u3400-\u9fff\u{20000}-\u{2fa1f}]/u.test(normalized);
 const chineseLength=Array.from(normalized.replace(/\s/gu,'')).length;
 const tooLong=isChinese&&chineseLength>25;
 const results=result?.recommendations??[];const total=result?.page?.total??0;const currentOffset=result?.page?.offset??0;
 const heroAnimal=results.find(a=>a.photo_preview);
 return <div className="space-y-4">
  <section className="hero shelter-adoption-hero">
   <div><span className="eyebrow">FIND A HOME</span><h2>認識每一隻動物，<br/>找到適合彼此的家。</h2><p>依文字描述、照護條件及領養優先推薦認識牠們。</p></div>
   {heroAnimal?.photo_preview?<img className="shelter-hero-photo" src={heroAnimal.photo_preview} alt={heroAnimal.name+' 的照片'}/>:<div className="shelter-adoption-emblem" aria-hidden="true"><PawPrint size={48}/></div>}
  </section>
  <form className="panel space-y-3 shelter-adoption-search" onSubmit={e=>{e.preventDefault();if(busy||tooLong)return;const q=input.trim();restart(q)}}>
   <h2>搜尋領養動物</h2>
   {visual&&<><label>描述想找的動物<input value={input} maxLength={180} aria-invalid={tooLong} aria-describedby="adoption-query-limit" onChange={e=>setInput(e.target.value)} placeholder="例如：黑白長毛狗、a brown dog with floppy ears"/></label>
   <p id="adoption-query-limit" className="muted" role={tooLong?"alert":undefined}>中文或中英混合描述最多25字（不含空白）{isChinese?`，目前 ${chineseLength}/25 字`:""}{tooLong?"，請縮短描述。":""}</p>
   <p className="muted">請描述毛色、毛長或其他外觀；照護條件請在下方勾選。照片比對結果僅供參考，不能判定健康、個性或領養資格。</p>
   <div className="adoption-search-actions"><button type="submit" disabled={busy||tooLong}>搜尋</button><button type="button" className="secondary" disabled={busy} onClick={()=>{setInput('');restart('')}}>清除搜尋</button></div></>}
   <button type="button" className="secondary" onClick={()=>changeFilters({})}>清除篩選</button>
   <fieldset className="space-y-2 min-w-0"><legend className="font-medium">照護條件篩選（預設不限）</legend>
    <div className="adoption-filter-options">{FILTERS.map(([field,label])=><label key={field} className="flex items-center gap-1"><input type="checkbox" checked={!!filters[field]} onChange={e=>changeFilters({...filters,[field]:e.target.checked})}/>{label}</label>)}</div>
   </fieldset>
  </form>
  {query.isFetching&&<p role="status">正在載入領養分析{ submitted?'及外觀相似度':''}…</p>}
  {pageQuery.isFetching&&<p role="status">正在載入當頁縮圖…</p>}
  {(error||invalid)&&<div className="panel space-y-3"><p role="alert">{invalid?'搜尋結果已失效，請重新搜尋':error instanceof Error?error.message:'搜尋失敗'}</p><button type="button" disabled={busy} onClick={()=>restart(submitted)}>{invalid?'重新搜尋':'重試'}</button></div>}
  {result&&!error&&!invalid&&!busy&&<div className="space-y-3">
   <h2>領養優先推薦</h2>
   <p role="status">符合篩選：{total} 隻 · {submitted?'依外觀相似度排序':'依領養優先順序排序'}</p>
   {submitted&&<p className="muted adoption-query-description">外觀相似度不是領養成功率。</p>}
   {!results.length&&<p role="status">目前沒有符合條件的動物。</p>}
   <div className="shelter-adoption-grid">{results.map(a=><article key={a.animal_id} className="panel space-y-2 min-w-0 shelter-adoption-card pet-adoption-card"><div className="pet-adoption-image">{a.photo_preview?<img src={a.photo_preview} alt={a.name+' 的照片'} loading="lazy" className="shelter-adoption-photo w-full rounded-lg"/>:<div className="shelter-adoption-photo shelter-adoption-placeholder">無縮圖</div>}</div><div className="pet-adoption-body"><AdoptionStayText animal={a}/><div className="adoption-card-summary"><h3>{a.name}</h3>
     <p className="muted">{a.predicted_adoption_speed == null
      ? analysisStatusLabel[a.analysis_status ?? 'unanalysed']
      : `領養等待指數 ${a.predicted_adoption_speed.toFixed(3)} / 4`}</p>
    </div>{a.visual_score!==undefined&&<p>外觀相似度：{a.visual_score.toFixed(3)}</p>}<Link className="shelter-adoption-detail" to={'/adoption/'+a.animal_id} aria-label={'查看詳情：'+a.name}><ArrowRight size={16} aria-hidden="true"/> 查看詳情</Link></div></article>)}</div>
   {total>0&&<nav className="flex flex-wrap items-center gap-2" aria-label="領養結果分頁"><button type="button" className="secondary" disabled={busy||currentOffset===0} onClick={()=>{setPageRequested(true);setOffset(Math.max(0,currentOffset-12))}}>上一頁</button><span role="status">第 {Math.floor(currentOffset/12)+1} / {Math.ceil(total/12)} 頁</span><button type="button" className="secondary" disabled={busy||currentOffset+12>=total} onClick={()=>{setPageRequested(true);setOffset(currentOffset+12)}}>下一頁</button></nav>}
  </div>}
 </div>
}
export default function AdoptionPage(){
 const query=useQuery({queryKey:['adoption-questionnaire'],queryFn:api.adoptionQuestionnaire,retry:false,refetchOnWindowFocus:false});
 return <section className="space-y-5">
  <div className="shelter-adoption-heading"><span className="shelter-kicker">FIND A COMPANION</span><h1>領養分析</h1><p className="muted">依外觀與照護條件尋找動物</p></div>
  {(query.isPending||query.isError)&&<div className="panel space-y-3">
   {query.isPending?<p role="status">正在載入領養資料…</p>:query.isError?<p role="alert">{query.error instanceof Error?query.error.message:'領養媒合暫時無法使用'}</p>:null}
   {query.isError&&<button type="button" className="secondary" onClick={()=>{if(!query.isFetching)void query.refetch()}} aria-disabled={query.isFetching}>重新檢查</button>}
  </div>}
  {query.data&&((query.data.visual_browse||query.data.offline_browse)?<Browse visual={!!query.data.visual_browse}/>:<div className="panel space-y-3"><p role="alert">領養搜尋暫時無法使用</p><button type="button" className="secondary" disabled={query.isFetching} onClick={()=>void query.refetch()}>重新檢查</button></div>)}
 </section>
}

// The historical non-visual questionnaire is available only through the
// separate manager research route, never as an entry on normal adoption.
export function AdoptionResearchQuestionnaire(){
 const query=useQuery({queryKey:['adoption-questionnaire'],queryFn:api.adoptionQuestionnaire,retry:false,refetchOnWindowFocus:false});
 return <section className="space-y-4">
  <h1>領養研究驗證</h1>
  {query.isPending?<p role="status">正在載入領養研究設定…</p>:query.isError?<div className="panel space-y-2"><p role="alert">{query.error instanceof Error?query.error.message:'研究設定無法載入'}</p><button type="button" onClick={()=>void query.refetch()} disabled={query.isFetching}>重新檢查</button></div>:query.data.visual_browse?<p role="alert">目前為外觀搜尋模式，不提供歷史問卷。</p>:<Questionnaire data={query.data}/>}
 </section>;
}


function AdoptionStayText({animal}:{
    animal:{animal_id:number;stay_days?:number|null}
}){
    const query=useQuery({
        queryKey:['animal',animal.animal_id],
        queryFn:()=>api.animal(animal.animal_id),
        enabled:animal.stay_days==null,
        staleTime:300000,
        retry:false
    });

    const days=animal.stay_days??query.data?.stay_days;

    return <strong className="pet-adoption-stay">
        {days!=null
            ? '已收容 ' + days + ' 天'
            : query.isFetching
                ? '載入中'
                : '收容日數未知'}
    </strong>;
}
