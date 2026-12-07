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

export default function AgentEvaluation(){
 const guide=useQuery({queryKey:['care-guide'],queryFn:api.careGuide,staleTime:Infinity});
 return <section className="space-y-4"><h1>使用說明</h1><details className="panel space-y-3"><summary className="cursor-pointer font-semibold text-lg">收容所助理｜功能與權限</summary><div className="space-y-2"><p>本機規則優先辨識照護結果、查詢資料與建立確認草案；查詢可視設定使用 Gemini。未確認的草案不寫入資料庫。</p>{guide.isLoading&&<p role="status">載入功能與權限…</p>}{guide.error&&<ErrorView error={guide.error}/>}<div className="guide-card-grid">{guide.data?.capabilities.map(c=><article key={c.name} className="panel"><strong>{examples[c.name]?.[0]??c.name}</strong><p>{c.roles.map(r=>r==='manager'?'管理者':'照護人員').join('、')} · {c.writes?'受控業務操作': '不直接修改業務資料'}{c.confirmation?' · 需確認':''}</p>{examples[c.name]&&<p className="muted">例如：{examples[c.name][1]}</p>}</article>)}</div><p>資料來源：動物登錄、每週任務、醫療紀錄及規則表。助理不代替獸醫診斷、醫療處置或員工實際執行。</p></div></details><details className="panel space-y-3"><summary className="cursor-pointer font-semibold text-lg">新手使用指南</summary><div className="space-y-2"><div className="guide-card-grid"><article className="panel"><h3>管理者</h3><ol className="list-decimal pl-5 space-y-1"><li>在總覽確認待辦與資源。</li><li>前往資源配置，選擇任務、員工與日期。</li><li>在員工設定管理員工、每日班表與多時段請假。系統先檢查設定影響；有衝突時再確認處理。</li><li>在健康行政核對查看照護結果及資料異常。</li><li>開啟異常回報審核後，核對系統分析的衍生任務並確認處理方式。</li></ol></article><article className="panel"><h3>照護人員</h3><ol className="list-decimal pl-5 space-y-1"><li>在個人工作台查看今日任務。</li><li>實際執行照護，選擇正確結果。</li><li>必要時填寫施打日期，確認後送出。</li><li>發現回報錯誤，使用異常回報。</li><li>在我的異常回報查看審核狀態。</li></ol></article></div><p>回報完成後，助理顯示依規則的後續步驟，並可重新查看該動物目前可回報的任務。未指派或未到日期的任務不會出現在員工今日清單；管理者仍需核對派工。實際健康處置應由合格人員完成。</p></div></details><details className="panel space-y-3"><summary className="cursor-pointer font-semibold text-lg">資料來源與搜尋說明</summary><p>外觀搜尋使用 CLIP，中文描述透過本機翻譯模型 Helsinki-NLP / OPUS-MT（CC BY 4.0，Second Dawn INT8 轉換）。翻譯與外觀相似度可能有誤；不由照片推斷健康、個性、照護或領養資格。領養優先順序不代表實際成功率或核准結果。</p><p>獨立 V7 展示名冊名稱取自 Austin Animal Center Intakes 原始 CSV，僅為展示別名；照片與身分來源仍為原研究資料集。展示照護狀態為合成資料，不代表實際醫療紀錄。</p></details><h1>四大照護流程</h1><div className="space-y-2">{guide.isLoading&&<p role="status">載入照護流程…</p>}{guide.error&&<ErrorView error={guide.error}/>} {guide.data?.groups.map(group=><details key={group.group} className="rounded-xl border border-slate-200 p-3"><summary className="cursor-pointer font-semibold">{({健康照護:'🩺',疫苗:'💉',驅蟲:'🛡️',絕育:'🏥'} as Record<string,string>)[group.group]} {group.group}</summary><FlowGraph group={group}/></details>)}<p className="muted">常用問句：第一次使用、健康照護流程、疫苗流程、驅蟲流程、絕育流程。</p></div></section>
}
