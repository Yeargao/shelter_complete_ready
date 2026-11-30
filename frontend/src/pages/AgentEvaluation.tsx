import {useRef,useState} from 'react';
import {useStored} from '../components/common/smartState';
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

type Metric={name:string;value:number|null;unit:string;n:number;detail:string};
type Evaluation={at:string;metrics:Metric[];cases:{name:string;passed:boolean;detail:string}[]};
export default function AgentEvaluation(){
 const [result,setResult]=useStored<Evaluation|null>('agent-evaluation-amendment-v3',null);
 const [busy,setBusy]=useState(false),[error,setError]=useState('');
 const lock=useRef(false);
 const guide=useQuery({queryKey:['care-guide'],queryFn:api.careGuide,staleTime:Infinity});
 async function run(){
  if(lock.current)return;lock.current=true;setBusy(true);setError('');
  try{
   const res=await fetch((import.meta.env.VITE_API_URL||'').replace(/\/+$/,'')+'/api/agent/evaluate',{method:'POST',headers:{Authorization:'Bearer '+sessionStorage.getItem('shelter_token')}});
   const body=await res.json();if(!res.ok)throw Error(body.detail??'測試失敗');setResult(body);
  }catch(e){setError(e instanceof Error?e.message:String(e))}finally{lock.current=false;setBusy(false)}
 }
 return <section className="space-y-4"><h1>AI 評估</h1><details className="panel space-y-3"><summary className="cursor-pointer font-semibold text-lg">收容所助理｜功能與權限</summary><div className="space-y-2"><p>本機規則優先辨識照護結果、查詢資料與建立確認草案；查詢可視設定使用 Gemini。未確認的草案不寫入資料庫。</p>{guide.isLoading&&<p role="status">載入功能與權限…</p>}{guide.error&&<ErrorView error={guide.error}/>}<div className="guide-card-grid">{guide.data?.capabilities.map(c=><article key={c.name} className="panel"><strong>{examples[c.name]?.[0]??c.name}</strong><p>{c.roles.map(r=>r==='manager'?'管理者':'照護人員').join('、')} · {c.writes?'受控業務操作': '不直接修改業務資料'}{c.confirmation?' · 需確認':''}</p>{examples[c.name]&&<p className="muted">例如：{examples[c.name][1]}</p>}</article>)}</div><p>資料來源：動物登錄、每週任務、醫療紀錄及規則表。助理不代替獸醫診斷、醫療處置或員工實際執行。</p></div></details><details className="panel space-y-3"><summary className="cursor-pointer font-semibold text-lg">新手使用指南</summary><div className="space-y-2"><div className="guide-card-grid"><article className="panel"><h3>管理者</h3><ol className="list-decimal pl-5 space-y-1"><li>在總覽確認待辦與資源。</li><li>前往資源配置，選擇任務、員工與日期。</li><li>在健康行政核對查看照護結果及資料異常。</li><li>在異常回報審核中分析衍生任務、確認處理方式。</li></ol></article><article className="panel"><h3>照護人員</h3><ol className="list-decimal pl-5 space-y-1"><li>在個人工作台查看今日任務。</li><li>實際執行照護，選擇正確結果。</li><li>必要時填寫施打日期，確認後送出。</li><li>發現回報錯誤，使用異常回報。</li><li>在我的異常回報查看審核狀態。</li></ol></article></div><p>回報完成後，助理顯示依規則的後續步驟，並可重新查看該動物目前可回報的任務。未指派或未到日期的任務不會出現在員工今日清單；管理者仍需核對派工。實際健康處置應由合格人員完成。</p></div></details><details className="panel space-y-3"><summary className="cursor-pointer font-semibold text-lg">四大照護流程</summary><div className="space-y-2">{guide.isLoading&&<p role="status">載入照護流程…</p>}{guide.error&&<ErrorView error={guide.error}/>} {guide.data?.groups.map(group=><details key={group.group} className="rounded-xl border border-slate-200 p-3"><summary className="cursor-pointer font-semibold">{({健康照護:'🩺',疫苗:'💉',驅蟲:'🛡️',絕育:'🏥'} as Record<string,string>)[group.group]} {group.group}</summary><FlowGraph group={group}/></details>)}<p className="muted">常用問句：第一次使用、健康照護流程、疫苗流程、驅蟲流程、絕育流程。</p></div></details><details className="panel space-y-3 desktop-hidden-evaluation"><summary className="cursor-pointer font-semibold text-lg">Chatbot 回歸測試</summary><p className="muted">在隔離資料庫執行新版 189 筆 HTTP 照護情境（149 筆原有非收回流程及 40 筆異常回報）。與凍結研究 v2 分開計算。停用 Gemini；未量測正式流量與網路端到端延遲。</p><button type="button" disabled={busy} onClick={()=>void run()}>{busy?'測試中…':result?'重新測試':'執行測試'}</button>{busy&&<p role="status">正在執行隔離測試，請勿重複送出。</p>}{error&&<p role="alert" className="text-red-700">{error}</p>}{result&&<p>測試時間：{new Date(result.at).toLocaleString('zh-TW',{timeZone:'Asia/Taipei'})}</p>}
 <div role="region" aria-label="Chatbot 回歸測試指標" tabIndex={0} style={{overflowX:'auto'}}><table className="data-table"><thead><tr><th>指標</th><th>結果</th><th>樣本數</th><th>定義／範圍</th></tr></thead><tbody>{(result?.metrics??['Care Outcome Recognition','Care Transition Coverage','Intent Accuracy','Multi-intent F1','Slot F1','Joint Goal Accuracy','Date Parsing Accuracy','Task Success Rate','Amendment Review Success Rate','Unauthorized Execution Rate','LLM Invocation Rate','Average Response Time','Duplicate Execution Rate'].map(name=>({name,value:null,unit:'',n:0,detail:'尚未測試'}))).map(m=><tr key={m.name}><td>{m.name}</td><td>{m.value===null?'未測量':m.value.toFixed(2)+' '+m.unit}</td><td>{m.n||'—'}</td><td>{m.detail}</td></tr>)}</tbody></table></div></details>
 {result&&<details className="panel space-y-2 desktop-hidden-evaluation"><summary className="cursor-pointer font-semibold text-lg">測試案例（{result.cases.filter(c=>c.passed).length}／{result.cases.length} 通過）</summary>{result.cases.map(c=><div key={c.name} className="rounded border p-2"><strong className={c.passed?'text-green-700':'text-red-700'}>{c.passed?'通過':'失敗'} · {c.name}</strong><p>{c.detail}</p></div>)}</details>}</section>
}
