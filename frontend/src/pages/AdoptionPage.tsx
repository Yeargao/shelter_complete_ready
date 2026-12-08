import {useEffect,useState} from 'react';
import {useQuery} from '@tanstack/react-query';
import {Link} from 'react-router-dom';
import {api} from '../services/api';
import {ArrowRight,PawPrint} from 'lucide-react';
const FILTERS=[
 ['dewormed','驅蟲已完成','yes'],['vaccinated','疫苗已接種','yes'],
 ['sterilized','已絕育','yes'],['health','健康（不需傷病照護）','healthy']
] as const;
function Browse(){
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
   <label>描述想找的動物<input value={input} maxLength={180} aria-invalid={tooLong} aria-describedby="adoption-query-limit" onChange={e=>setInput(e.target.value)} placeholder="例如：黑白長毛狗、a brown dog with floppy ears"/></label>
   <p id="adoption-query-limit" className="muted" role={tooLong?"alert":undefined}>中文或中英混合描述最多25字（不含空白）{isChinese?`，目前 ${chineseLength}/25 字`:""}{tooLong?"，請縮短描述。":""}</p>
   <p className="muted">請描述毛色、毛長或其他外觀；照護條件請在下方勾選。照片比對結果僅供參考，不能判定健康、個性或領養資格。</p>
   <div className="adoption-search-actions"><button type="submit" disabled={busy||tooLong}>搜尋</button><button type="button" className="secondary" disabled={busy} onClick={()=>{setInput('');restart('')}}>清除搜尋</button><button type="button" className="secondary" onClick={()=>changeFilters({})}>清除篩選</button></div>
   <fieldset className="space-y-2 min-w-0"><legend className="font-medium">照護條件篩選（預設不限）</legend>
    <div className="adoption-filter-options">{FILTERS.map(([field,label])=><label key={field} className="flex items-center gap-1"><input type="checkbox" checked={!!filters[field]} onChange={e=>changeFilters({...filters,[field]:e.target.checked})}/>{label}</label>)}</div>
   </fieldset>
  </form>
  {query.isFetching&&<p role="status">正在計算領養排序{ submitted?'及外觀相似度':''}…</p>}
  {pageQuery.isFetching&&<p role="status">正在載入當頁縮圖…</p>}
  {(error||invalid)&&<div className="panel space-y-3"><p role="alert">{invalid?'搜尋結果已失效，請重新搜尋':error instanceof Error?error.message:'搜尋失敗'}</p><button type="button" disabled={busy} onClick={()=>restart(submitted)}>{invalid?'重新搜尋':'重試'}</button></div>}
  {result&&!error&&!invalid&&!busy&&<div className="space-y-3">
   <h2>領養優先推薦</h2>
   <p role="status">符合篩選：{total} 隻 · {submitted?'依外觀相似度排序':'依領養優先順序排序'}</p>
   {submitted&&<p className="muted adoption-query-description">外觀相似度不是領養成功率。</p>}
   {!results.length&&<p role="status">目前沒有符合條件的動物。</p>}
   <div className="shelter-adoption-grid">{results.map((a,i)=><article key={a.animal_id} className="panel space-y-2 min-w-0 shelter-adoption-card">
    {a.photo_preview&&<img src={a.photo_preview} alt={a.name+' 的照片'} loading="lazy" className="w-full rounded-lg" style={{height:160,objectFit:'contain'}}/>}
    <h3>{currentOffset+i+1}. <Link to={'/animals/'+a.animal_id}>{a.name}</Link></h3>
    <p>{a.species==='dog'?'犬':a.species==='cat'?'貓':'其他'} · {a.breed??'品種未知'} · {a.age_months===null?'年齡未知':a.age_months+' 個月'}</p>
    <p>驅蟲：{a.dewormed==='yes'?'已完成':'未完成'} · 疫苗：{a.vaccinated==='yes'?'已接種':'未接種'} · 絕育：{a.sterilized==='yes'?'已絕育':'未絕育'}</p>
    <p>健康：{a.health==='healthy'?'健康（合成）':'傷病照護（合成）'}</p>
    {a.visual_score!==undefined&&<p>外觀相似度：{a.visual_score.toFixed(3)}</p>}
    <p className="muted">領養難度：{a.predicted_adoption_speed?.toFixed(3)??'不可用'} / 4（非天數或成功率）</p>
    <Link className="shelter-adoption-detail" to={'/animals/'+a.animal_id} aria-label={'查看詳情：'+a.name}><ArrowRight size={16} aria-hidden="true"/> 查看詳情</Link>
   </article>)}</div>
   {total>0&&<nav className="flex flex-wrap items-center gap-2" aria-label="領養結果分頁"><button type="button" className="secondary" disabled={busy||currentOffset===0} onClick={()=>{setPageRequested(true);setOffset(Math.max(0,currentOffset-12))}}>上一頁</button><span role="status">第 {Math.floor(currentOffset/12)+1} / {Math.ceil(total/12)} 頁</span><button type="button" className="secondary" disabled={busy||currentOffset+12>=total} onClick={()=>{setPageRequested(true);setOffset(currentOffset+12)}}>下一頁</button></nav>}
  </div>}
 </div>
}
export default function AdoptionPage(){
 const query=useQuery({queryKey:['adoption-questionnaire'],queryFn:api.adoptionQuestionnaire,retry:false,refetchOnWindowFocus:false});
 return <section className="space-y-5">
  <div className="shelter-adoption-heading"><span className="shelter-kicker">FIND A COMPANION</span><h1>領養</h1><p className="muted">依外觀與照護條件尋找動物</p></div>
  {(query.isPending||query.isError)&&<div className="panel space-y-3">
   {query.isPending?<p role="status">正在載入領養資料…</p>:query.isError?<p role="alert">{query.error instanceof Error?query.error.message:'領養媒合暫時無法使用'}</p>:null}
   {query.isError&&<button type="button" className="secondary" onClick={()=>{if(!query.isFetching)void query.refetch()}} aria-disabled={query.isFetching}>重新檢查</button>}
  </div>}
  {query.data&&(query.data.visual_browse?<Browse/>:<div className="panel space-y-3"><p role="alert">領養搜尋暫時無法使用</p><button type="button" className="secondary" disabled={query.isFetching} onClick={()=>void query.refetch()}>重新檢查</button></div>)}
 </section>
}
