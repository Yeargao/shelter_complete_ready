import '../pages/ResourceBoard.css';
import {useQuery} from '@tanstack/react-query';
import {api,type CareGuide} from '../services/api';
import {ErrorView} from '../components/common/States';
const examples:Record<string,[string,string]> = {
 report_care_task:['照護任務回報','回報 Lulu 健康狀態待確認 結果：健康'],
 query_shelter:['查詢收容所資料','Lulu 最近的健康狀況如何？'],
 submit_report_amendment:['提出異常回報','我剛剛把 Lulu 的健康狀況回報錯了'],
 query_report_amendment:['查詢異常回報','我的異常回報處理到哪裡？'],
 list_correction_requests:['查詢歷史更正申請','查看更正申請紀錄'],
 query_amendment_capability:['查詢更正資格','這項已完成的照護任務能否提出異常回報？'],
 verify_legacy_recovery:['核對歷史復原紀錄','核對舊版更正紀錄'],
 guide_care_workflow:['照護流程指引','疫苗流程'],
 explain_hypothetical:['假設情境說明','如果動物受傷，後續是什麼？'],
 guide_report_amendment:['異常回報指引','如何提出異常回報？'],
 correct_animal_record:['行政資料更正草案','動物 #1 健康改為待確認'],
 cancel_draft:['取消未送出草案','取消草案'],
};
function FlowGraph({group}:{group:CareGuide['groups'][number]}){
 const nodes=new Map(group.nodes.map(n=>[n.id,n]));
 const renderNode=(id:string)=>{const n=nodes.get(id);return <div className={n?.priority==null?'care-flow-terminal':'weekly-task care-flow-node'} data-priority={n?.priority??undefined}>{n?.label??id}</div>};
 return <div className="care-flow-diagram" role="group" aria-label={group.group+'任務流程'}>
 {group.nodes.filter(n=>group.edges.some(e=>e.source===n.id)).map(n=><div className="care-graph-source" key={n.id}>
  {renderNode(n.id)}
  <div className="care-graph-branches">{group.edges.filter(e=>e.source===n.id).map((e,i)=><div className="care-graph-branch" key={e.result+':'+i} data-flow-source={e.source} data-flow-result={e.result} data-flow-target={e.target}>
   <div className="care-graph-edge"><span>{e.title}{e.condition&&<small>{e.condition}</small>}</span><svg viewBox="0 0 52 12" aria-hidden="true"><path d="M1 6H49M43 1L49 6L43 11" fill="none" stroke="currentColor" strokeWidth="1.5"/></svg></div>
   {renderNode(e.target)}
  </div>)}</div>
 </div>)}</div>
}

function GuideSteps({steps}:{steps:string[]}){
 return <ol className="guide-steps">{steps.map(step=><li key={step}>{step}</li>)}</ol>;
}

function GuidePath({steps}:{steps:string[]}){
 return <ol className="guide-path">{steps.map((step,i)=><li key={step}>{i>0&&<span aria-hidden="true">→</span>}{step}</li>)}</ol>;
}

export default function AgentEvaluation(){
 const guide=useQuery({queryKey:['care-guide'],queryFn:api.careGuide,staleTime:Infinity});
 return <section className="space-y-4">
  <h1>使用說明</h1>
  <details className="panel space-y-3">
   <summary className="cursor-pointer font-semibold text-lg"><span aria-hidden="true">💬</span> <span>收容所助理｜功能與權限</span></summary>
   <GuidePath steps={['輸入問題或回報','檢查回答或草案','確認後送出草案']}/>
   <p>助理優先使用本機規則。查詢可視設定使用 Gemini。草案需要確認才會寫入。</p>
   {guide.isLoading&&<p role="status">載入功能與權限…</p>}{guide.error&&<ErrorView error={guide.error}/>}
   <div className="guide-card-grid">{guide.data?.capabilities.map(c=><article key={c.name} className="panel">
    <h3>{examples[c.name]?.[0]??c.name}</h3>
    <p>{c.roles.map(r=>r==='manager'?'管理者':'照護人員').join('、')} · {c.writes?'可提交操作':'唯讀'}{c.confirmation?' · 需確認':''}</p>
    {examples[c.name]&&<p className="muted">{examples[c.name][1]}</p>}
   </article>)}</div>
   <p className="muted">資料來源包括動物登錄、每週任務、醫療紀錄及規則表。醫療判斷與處置由合格人員負責。</p>
  </details>
  <details className="panel space-y-3">
   <summary className="cursor-pointer font-semibold text-lg"><span aria-hidden="true">🧭</span> <span>新手使用指南</span></summary>
   <div className="guide-card-grid">
    <article className="panel"><h3>管理者</h3><GuideSteps steps={['在總覽確認待辦與資源。','到資源配置，選擇任務、員工與日期。','在員工設定管理人員、班表與請假，確認變更對既有工作的影響。','在健康行政核對查看照護結果及資料異常。','在異常回報審核確認衍生任務的處理方式。']}/></article>
    <article className="panel"><h3>照護人員</h3><GuideSteps steps={['在個人工作台查看今日任務。','完成照護後，選擇對應結果。','必要時填寫施打日期，確認後送出。','發現回報錯誤時，提出異常回報。','在我的異常回報查看審核狀態。']}/></article>
   </div>
   <p className="muted">回報後可查詢後續步驟及目前可回報的任務。今日清單只顯示當日已指派的工作。</p>
  </details>
  <details className="panel space-y-3">
   <summary className="cursor-pointer font-semibold text-lg"><span aria-hidden="true">🔎</span> <span>資料來源與搜尋說明</span></summary>
   <GuidePath steps={['輸入外觀描述','本機翻譯','依外觀相似度排序']}/>
   <div className="guide-card-grid">
    <article className="panel"><h3>外觀搜尋</h3><p>使用 CLIP 比對外觀。中文描述透過 Helsinki-NLP / OPUS-MT 本機翻譯（CC BY 4.0，Second Dawn INT8 轉換）。翻譯與相似度可能有誤。</p></article>
    <article className="panel"><h3>資料與判讀限制</h3><p>展示別名來自 Austin Animal Center Intakes，照片及來源身分沿用原研究資料。照護狀態是合成展示資料。健康、個性及領養資格需另行核對。</p></article>
   </div>
  </details>
  <h2>四大照護流程</h2>
  <div className="space-y-3">
   {guide.isLoading&&<p role="status">載入照護流程…</p>}{guide.error&&<ErrorView error={guide.error}/>}
   {guide.data?.groups.map(group=><details key={group.group} className="panel space-y-3">
    <summary className="cursor-pointer font-semibold"><span aria-hidden="true">{({健康照護:'🩺',疫苗:'💉',驅蟲:'🛡️',絕育:'🏥'} as Record<string,string>)[group.group]}</span> {group.group}</summary>
    <FlowGraph group={group}/>
   </details>)}
   <p className="muted">常用問句：第一次使用、健康照護流程、疫苗流程、驅蟲流程、絕育流程。</p>
  </div>
 </section>;
}
