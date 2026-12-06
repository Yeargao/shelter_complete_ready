import {useEffect,useRef,useState} from 'react';
import {useQuery,useMutation} from '@tanstack/react-query';
import {Link} from 'react-router-dom';
import {api,ApiError,type AdoptionResult,type AdoptionQuestionnaire} from '../services/api';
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
    <h2 ref={heading} tabIndex={-1}>{speed?'領養優先推薦（研究展示）':'媒合結果（歷史研究原型）'}</h2>
    <p>候選動物：{result.candidate_count}，不符合條件：{result.excluded_count}{speed?'，待確認：'+(result.needs_review_count??0):''}{showcase?'（不適用物種：'+(result.not_applicable_count??0)+'，已計入不符合條件）':''}</p>
    {result.limitations.map(t=><p key={t} className="muted">{t}</p>)}
    <button type="button" className="secondary" onClick={reset}>重新填寫</button>
   </div>
   {!result.recommendations.length&&<div role="status" className="panel">目前沒有符合條件的研究展示動物。</div>}
   {result.recommendations.map(d=><article className="panel space-y-2" key={d.animal_id}>
    <h3>第 {d.rank} 名 · <Link to={'/animals/'+d.animal_id}>{d.name}</Link></h3>
    {speed?<><p>{d.species==='dog'?'狗':d.species==='cat'?'貓':'物種未知'} · {d.breed??'品種未知'} · {d.age_months===null?'年齡未知':d.age_months+' 個月'}</p>
    <p>驅蟲：{d.dewormed==='yes'?'已完成':'尚未完成'} · 疫苗：{d.vaccinated==='yes'?'已接種':'尚未接種'} · 絕育：{d.sterilized==='yes'?'已絕育':'尚未絕育'} · 健康：{synthetic?(d.health==='healthy'?'健康（合成）':'傷病照護（合成）'):showcase?(d.health==='healthy'?'健康（已核對）':'傷病照護（已核對）'):(d.health==='healthy'?'歷史健康':'歷史輕微健康問題')}</p>
    <p className="muted">領養難度：{d.predicted_adoption_speed?.toFixed(3)??'不可用'} / 4（越高越優先，非天數）</p></>:<>
    <p>{d.breed??'品種未知'} · {({baby:'幼犬',young:'年輕犬',adult:'成犬',senior:'高齡犬'} as Record<string,string>)[d.age_class??'']??'年齡未知'} · {({small:'小型',medium:'中型',large:'大型','extra large':'超大型'} as Record<string,string>)[d.size_class??'']??'體型未知'}</p>
    <p>{d.trait_label}</p><p>{d.reason}</p>
    <p className="muted">研究用模型分數：{d.similarity?.toFixed(3)??'不可用'}（非成功率）</p></>}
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
function Browse({proposalAvailable=false}:{proposalAvailable?:boolean}){
 const [input,setInput]=useState(''),[criteria,setCriteria]=useState('');
 const [submitted,setSubmitted]=useState<{visual:string;criteria:string;rewrite?:string[]}>({visual:'',criteria:''});
 const [filters,setFilters]=useState<Record<string,boolean>>({});
 const [draft,setDraft]=useState<string[]>([]),[external,setExternal]=useState(false);
 const preview=useMutation({mutationFn:api.adoptionCriteriaPreview,gcTime:0,retry:false,
  onSuccess:review=>setDraft(review.clauses.map(row=>row.canonical??''))});
 const query=useQuery({queryKey:['adoption-browse',submitted],queryFn:()=>api.adoptionBrowse(submitted.visual,undefined,submitted.criteria,submitted.rewrite),retry:false,refetchOnWindowFocus:false,staleTime:0,gcTime:0});
 function clearReview(){preview.reset();setDraft([]);setExternal(false)}
 const matchingInput=input.trim()===submitted.visual&&criteria.trim()===submitted.criteria;
 const canReview=query.isError&&query.error instanceof ApiError&&query.error.status===422&&matchingInput&&!!submitted.criteria;
 const review=canReview&&preview.variables?.criteria_text===submitted.criteria?preview.data:undefined;
 const busy=query.isFetching||preview.isPending;
 const normalized=input.normalize('NFKC');
 const isChinese=/[\u3400-\u9fff\u{20000}-\u{2fa1f}]/u.test(normalized);
 const chineseLength=Array.from(normalized.replace(/\s/gu,'')).length;
 const tooLong=isChinese&&chineseLength>25;
 const results=(query.data?.recommendations??[]).filter(a=>FILTERS.every(([field,,value])=>!filters[field]||a[field]===value));
 return <div className="space-y-4">
  <form className="panel space-y-3" onSubmit={e=>{e.preventDefault();if(busy||tooLong)return;clearReview();const q={visual:input.trim(),criteria:criteria.trim()};if(q.visual===submitted.visual&&q.criteria===submitted.criteria&&!submitted.rewrite)void query.refetch();else setSubmitted(q)}}>
   <h2>搜尋領養動物</h2>
   <label>描述想找的動物<input value={input} maxLength={180} aria-invalid={tooLong} aria-describedby="adoption-query-limit" disabled={preview.isPending} onChange={e=>{clearReview();setInput(e.target.value)}} placeholder="例如：黑白長毛狗、a brown dog with floppy ears"/></label>
   <p id="adoption-query-limit" className="muted" role={tooLong?"alert":undefined}>中文或中英混合描述最多25字（不含空白）{isChinese?`，目前 ${chineseLength}/25 字`:""}{tooLong?"，請縮短描述。":""}</p>
   <p className="muted">CLIP 依照片外觀搜尋；中文描述會先在本機模型翻譯為英文，再交給 CLIP；英文直接搜尋。翻譯與外觀相似度可能有誤，健康、個性、照護與資格不由照片推斷。</p>
   <p className="muted">翻譯模型：Helsinki-NLP / OPUS-MT（CC BY 4.0，Second Dawn INT8 轉換）。</p>
   <label>必要照護條件（可留空）<input value={criteria} maxLength={180} disabled={preview.isPending} onChange={e=>{clearReview();setCriteria(e.target.value)}} placeholder="例如：已絕育且已接種疫苗的狗" aria-describedby="adoption-criteria-help"/></label>
   <p id="adoption-criteria-help" className="muted">支援犬貓、已／未絕育、已／未接種疫苗、已／未驅蟲、健康及需傷病照護；用「且」連接。外觀請填上方欄位。不確定的條件不會自動忽略。</p>
   <div className="flex flex-wrap gap-2"><button type="submit" disabled={busy||tooLong}>搜尋</button><button type="button" className="secondary" disabled={busy} onClick={()=>{clearReview();setInput('');setCriteria('');setSubmitted({visual:'',criteria:''})}}>清除搜尋</button></div>
   <fieldset className="space-y-2 min-w-0"><legend className="font-medium">照護條件篩選（預設不限）</legend>
    <div className="adoption-filter-options">{FILTERS.map(([field,label])=><label key={field} className="flex items-center gap-1"><input type="checkbox" checked={!!filters[field]} onChange={e=>setFilters(f=>({...f,[field]:e.target.checked}))}/>{label}</label>)}</div>
    <button type="button" className="secondary" onClick={()=>setFilters({})}>清除篩選</button>
   </fieldset>
  </form>
  {query.isFetching&&<p role="status">正在計算領養排序{ submitted.visual?'及 CLIP 圖文相似度':''}…</p>}
  {query.isError&&<div className="panel space-y-3"><p role="alert">{query.error instanceof Error?query.error.message:'搜尋失敗'}</p><button type="button" disabled={busy} onClick={()=>{clearReview();void query.refetch()}}>重試</button>
   {canReview&&<>
    {proposalAvailable&&<label className="flex items-start gap-2"><input type="checkbox" checked={external} disabled={preview.isPending} onChange={e=>{preview.reset();setDraft([]);setExternal(e.target.checked)}}/>允許將必要照護條件傳送外部語意模型（勿填個人資料）；僅提案，不會自動搜尋。</label>}
    <button type="button" className="secondary" disabled={busy} onClick={()=>preview.mutate({criteria_text:submitted.criteria,allow_external_proposal:proposalAvailable&&external})}>檢查並修正照護條件</button>
    {preview.isPending&&<p role="status">正在檢查條件…</p>}
    {preview.isError&&<p role="alert">{preview.error instanceof Error?preview.error.message:'條件檢查失敗'}</p>}
    {review&&review.clauses.length>0&&<fieldset className="space-y-2 min-w-0">
     <legend className="font-medium">逐一確認照護條件</legend>
     <p className="muted">{review.status==='needs_confirmation'?'外部提案可能有誤，請逐一核對。':'請將未知子句改成明確照護條件。'} 已辨識的限制不可變更；未確認前不會搜尋。</p>
     {review.clauses.map((row,i)=><div key={i} className="space-y-1">
      <p className="break-words">原始條件 {i+1}：{row.text}</p>
      <label>確認條件 {i+1}<input value={draft[i]??''} readOnly={row.locked} maxLength={180} onChange={e=>setDraft(d=>d.map((v,j)=>j===i?e.target.value:v))}/></label>
     </div>)}
     <div className="flex flex-wrap gap-2">
      <button type="button" disabled={busy||tooLong||draft.length!==review.clauses.length||draft.some(v=>!v.trim())} onClick={()=>{const rewrite=draft.slice();clearReview();setSubmitted({visual:submitted.visual,criteria:submitted.criteria,rewrite})}}>確認條件並搜尋</button>
      <button type="button" className="secondary" onClick={clearReview}>取消修正</button>
     </div>
    </fieldset>}
   </>}
  </div>}
  {query.data&&!query.isError&&<div className="space-y-3">
   <h2>領養優先推薦（研究展示）</h2>
   <p role="status">符合篩選：{results.length} 隻 · {submitted.visual?'CLIP 圖文相似度排序':'XGBoost 領養難度排序'}</p>
   {submitted.criteria&&<p className="muted adoption-query-description">必要條件：{submitted.rewrite?submitted.rewrite.join('且'):submitted.criteria}</p>}
   {submitted.visual&&<p className="muted adoption-query-description">模型使用的英文描述：{query.data.query}；相似度不是領養成功率。</p>}
   {!results.length&&<p role="status">目前沒有符合條件的研究展示動物。</p>}
   <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">{results.map((a,i)=><article key={a.animal_id} className="panel space-y-2 min-w-0">
    {a.photo_preview&&<img src={a.photo_preview} alt={a.name+' 的照片'} loading="lazy" className="w-full rounded-lg" style={{height:160,objectFit:'contain'}}/>}
    <h3>{i+1}. <Link to={'/animals/'+a.animal_id}>{a.name}</Link></h3>
    <p>{a.species==='dog'?'犬':a.species==='cat'?'貓':'其他'} · {a.breed??'品種未知'} · {a.age_months===null?'年齡未知':a.age_months+' 個月'}</p>
    <p>驅蟲：{a.dewormed==='yes'?'已完成':'未完成'} · 疫苗：{a.vaccinated==='yes'?'已接種':'未接種'} · 絕育：{a.sterilized==='yes'?'已絕育':'未絕育'}</p>
    <p>健康：{a.health==='healthy'?'健康（合成）':'傷病照護（合成）'}</p>
    {a.visual_score!==undefined&&<p>CLIP 相似度：{a.visual_score.toFixed(3)}</p>}
    <p className="muted">領養難度：{a.predicted_adoption_speed?.toFixed(3)??'不可用'} / 4（非天數或成功率）</p>
   </article>)}</div>
  </div>}
 </div>
}
export default function AdoptionPage(){
 const query=useQuery({queryKey:['adoption-questionnaire'],queryFn:api.adoptionQuestionnaire,retry:false,refetchOnWindowFocus:false});
 return <section className="space-y-5">
  <div><h1>領養</h1><p className="muted">照護條件篩選與領養優先順序 · 研究展示</p></div>
  <div className="panel space-y-3">
   <p>{query.data?.data_scope==='bifor_synthetic_showcase'?'原始研究犬隻照片與合成照護資料；僅供展示，不代表真實醫療或領養資格。':query.data?.data_scope==='showcase_current_review'?'使用隔離展示資料庫現有動物；缺值及未核對資格不列入推薦。':'歷史刊登動物並非目前待領養動物，照護狀態與領養資格為研究展示。'}推薦不代表實際領養成功率或核准，不會修改動物或照護紀錄。</p>
   {query.isPending?<p role="status">正在檢查領養資料與模型…</p>:query.isError?<p role="alert">{query.error instanceof Error?query.error.message:'領養媒合暫時無法使用'}</p>:null}
   {query.isError&&<button type="button" className="secondary" onClick={()=>{if(!query.isFetching)void query.refetch()}} aria-disabled={query.isFetching}>重新檢查</button>}
  </div>
  {query.data&&(query.data.visual_browse?<Browse proposalAvailable={query.data.criteria_proposal_available}/>:<Questionnaire key={query.data.questionnaire_version+':'+query.data.model_version} data={query.data}/>)}
 </section>
}
