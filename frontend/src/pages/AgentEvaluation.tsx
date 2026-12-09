import './ResourceBoard.css';
import './AgentEvaluation.css';
import {useQuery} from '@tanstack/react-query';
import {useId,useRef,type ReactNode} from 'react';
import {
 ArrowRight, BookOpen, CalendarDays, ClipboardCheck, ClipboardList, Filter, HeartHandshake,
 Image, Info, ListChecks, MessageCircle, PawPrint, Search, ShieldCheck, Sparkles, Stethoscope,
 Syringe, Undo2, Users, type LucideIcon,
} from 'lucide-react';
import {api,type CareGuide} from '../services/api';
import {ErrorView} from '../components/common/States';

const sibetanPhoto = new URL('./guide-assets/sibetan-11.jpg', import.meta.url).href;
const ytPhoto = new URL('./guide-assets/yt-bb-dog-2408.jpg', import.meta.url).href;

type CapabilityExample = [title:string, prompt:string];
const capabilityGroups:{title:string;icon:LucideIcon;tone:string;examples:Record<string,CapabilityExample>}[] = [
 {
  title:'資料查詢', icon:Search, tone:'blue',
  examples:{
   query_shelter:['查詢收容所資料','Lulu 最近的健康狀況如何？'],
   query_shelter_knowledge:['查詢收容所知識','知識庫：傷病治療尚未康復的下一步'],
  },
 },
 {
  title:'照護回報', icon:ClipboardCheck, tone:'green',
  examples:{report_care_task:['照護任務回報','回報 Lulu 健康狀態待確認 結果：健康']},
 },
 {
  title:'異常回報與更正查詢', icon:ShieldCheck, tone:'orange',
  examples:{
   submit_report_amendment:['提出異常回報','我剛剛把 Lulu 的健康狀況回報錯了'],
   query_report_amendment:['查詢異常回報','我的異常回報處理到哪裡？'],
   list_correction_requests:['查詢歷史更正申請','查看更正申請紀錄'],
   query_amendment_capability:['查詢更正資格','這項已完成的照護任務能否提出異常回報？'],
   verify_legacy_recovery:['核對歷史復原紀錄','核對舊版更正紀錄'],
  },
 },
 {
  title:'流程指引與假設情境', icon:BookOpen, tone:'purple',
  examples:{
   guide_care_workflow:['照護流程指引','疫苗流程'],
   explain_hypothetical:['假設情境說明','如果動物受傷，後續是什麼？'],
   guide_report_amendment:['異常回報指引','如何提出異常回報？'],
   preview_dynamic_schedule:['預覽動態排程','預覽重新排程 今天 全域'],
  },
 },
 {
  title:'行政資料更正', icon:ClipboardList, tone:'blue',
  examples:{correct_animal_record:['行政資料更正草案','動物 #1 健康改為待確認']},
 },
 {
  title:'草案管理', icon:Undo2, tone:'purple',
  examples:{cancel_draft:['取消未送出草案','取消草案']},
 },
];

type GuideStep = {title:string; detail:string; icon:LucideIcon};
const managerSteps:GuideStep[] = [
 {title:'確認今日營運狀況', detail:'在總覽查看待辦、資源用量與需要優先處理的工作。', icon:ListChecks},
 {title:'安排照護工作', detail:'在資源配置選擇任務、具備資格的員工和可用時段。', icon:CalendarDays},
 {title:'管理員工與班表', detail:'在員工設定維護班表及請假，確認設定變更對既有工作的影響。', icon:Users},
 {title:'核對照護紀錄', detail:'在健康行政核對查看執行結果、待辦及資料異常。', icon:ClipboardCheck},
 {title:'審核異常回報', detail:'核對原回報與更正內容，再確認如何處理相關的照護任務。', icon:ShieldCheck},
];
const caregiverSteps:GuideStep[] = [
 {title:'查看今日任務', detail:'在個人工作台查看當日已指派的工作與動物資料。', icon:ClipboardList},
 {title:'執行動物照護', detail:'依任務內容完成照護，記錄必要的日期與現場結果。', icon:PawPrint},
 {title:'回報執行結果', detail:'選擇符合實際情況的結果，核對內容後送出回報。', icon:ClipboardCheck},
 {title:'處理錯誤回報', detail:'如發現已送出的資料有誤，從該筆任務提出異常回報。', icon:Undo2},
 {title:'追蹤處理進度', detail:'在「我的異常回報」查看審核狀態與處理結果。', icon:Search},
];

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

function GuideHeading({icon:Icon,title}:{icon:LucideIcon;title:string}){
 return <><span className="guide-icon"><Icon size={18} aria-hidden="true"/></span><span>{title}</span></>;
}

function GuideSteps({title,steps,tone}:{title:string;steps:GuideStep[];tone:string}){
 return <article className={`guide-card guide-role guide-${tone}`}>
  <h3>{title}</h3>
  <ol>{steps.map(({title,detail,icon:Icon},index)=><li key={title}>
   <span className="guide-step-index" aria-hidden="true">{index+1}</span>
   <div><h4><Icon size={16} aria-hidden="true"/>{title}</h4><p>{detail}</p></div>
  </li>)}</ol>
 </article>;
}

function GuidePath({steps,label}:{steps:{title:string;detail?:string;icon:LucideIcon}[];label:string}){
 return <ol className="guide-sequence" aria-label={label}>{steps.map(({title,detail,icon:Icon},index)=><li key={title}>
  {index>0&&<ArrowRight className="guide-arrow" size={16} aria-hidden="true"/>}
  <span className="guide-icon"><Icon size={18} aria-hidden="true"/></span>
  <div><strong>{title}</strong>{detail&&<p>{detail}</p>}</div>
 </li>)}</ol>;
}

function CapabilityCard({capability,example}:{capability:CareGuide['capabilities'][number];example?:CapabilityExample}){
 const {name,roles,writes,confirmation}=capability;
 return <article className="guide-card guide-capability" data-capability={name}>
  <h4>{example?.[0]??name}</h4>
  {example&&<blockquote><MessageCircle size={15} aria-hidden="true"/><span>{example[1]}</span></blockquote>}
  <dl>
   <div><dt>角色</dt><dd>{roles.map(role=>({manager:'管理者',caregiver:'照護人員'}[role]??role)).join('、')||'—'}</dd></div>
   <div><dt>修改資料</dt><dd>{writes?'可修改':'唯讀'}</dd></div>
   <div><dt>操作確認</dt><dd>{confirmation?'需要確認':'無須確認'}</dd></div>
  </dl>
 </article>;
}

function GuideCapabilities({capabilities}:{capabilities:CareGuide['capabilities']}){
 const knownIds=new Set(capabilityGroups.flatMap(group=>Object.keys(group.examples)));
 const ungrouped=capabilities.filter(item=>!knownIds.has(item.name));
 return <div className="guide-capability-groups">
  {capabilityGroups.map(({title,icon,tone,examples})=>{
   const entries=capabilities.filter(item=>Object.hasOwn(examples,item.name));
   return entries.length>0&&<section className={`guide-category guide-${tone}`} key={title}>
    <h3><GuideHeading icon={icon} title={title}/></h3>
    <div className="guide-capability-grid">{entries.map(item=><CapabilityCard key={item.name} capability={item} example={examples[item.name]}/>)}</div>
   </section>;
  })}
  {ungrouped.length>0&&<section className="guide-category"><h3>其他功能</h3>
   <div className="guide-capability-grid">{ungrouped.map(item=><CapabilityCard key={item.name} capability={item}/>)}</div>
  </section>}
 </div>;
}

const careIcons:Record<string,LucideIcon>={健康照護:Stethoscope,疫苗:Syringe,驅蟲:ShieldCheck,絕育:HeartHandshake};

function GuidePopup({heading,children,tone}:{heading:ReactNode;children:ReactNode;tone:string}){
 const ref=useRef<HTMLDialogElement>(null);
 const id=useId();
 const trigger=useRef<HTMLButtonElement>(null);
 return <article className={'guide-card guide-section '+tone}>
  <button ref={trigger} type="button" aria-haspopup="dialog" className="secondary shelter-v3-guide-trigger" onClick={()=>ref.current?.showModal()}>{heading}</button>
  <dialog ref={ref} className="panel shelter-v3-guide-dialog" aria-labelledby={id} onClose={()=>trigger.current?.focus()} onClick={e=>{if(e.target===e.currentTarget)ref.current?.close()}}>
   <div className="shelter-v3-guide-dialog-inner"><header><h2 id={id}>{heading}</h2><button type="button" className="secondary" autoFocus onClick={()=>ref.current?.close()}>關閉</button></header><div className="shelter-v3-guide-dialog-body">{children}</div></div>
  </dialog>
 </article>;
}
export default function AgentEvaluation(){
 const guide=useQuery({queryKey:['care-guide'],queryFn:api.careGuide,staleTime:Infinity});
 return <section className="usage-guide" aria-labelledby="usage-guide-title">
  <div className="shelter-guide-heading"><span className="shelter-kicker">HELP CENTER</span><h1 id="usage-guide-title">使用說明</h1><p className="muted">依工作情境認識系統操作、功能及使用限制。</p></div>

  <GuidePopup tone="guide-blue" heading={<GuideHeading icon={MessageCircle} title="收容所助理｜功能與權限"/>}>
   <div className="guide-section-body">
    <p>用自然語言查詢動物與照護工作、取得流程指引，或準備回報與更正草案。可用操作依登入角色而定。</p>
    <GuidePath label="助理操作流程" steps={[
     {title:'輸入指令',icon:MessageCircle},{title:'辨識需求',icon:Search},
     {title:'確認內容（必要時）',icon:ClipboardCheck},{title:'執行操作',icon:Sparkles},
    ]}/>
    {guide.isLoading&&<p role="status">載入功能與權限…</p>}
    {guide.error&&<ErrorView error={guide.error}/>}
    {guide.data&&<GuideCapabilities capabilities={guide.data.capabilities}/>}
    <p className="guide-note">助理優先使用動物登錄、任務、醫療紀錄及本機規則。查詢可視設定使用 Gemini。醫療判斷與處置由合格人員負責。</p>
   </div>
  </GuidePopup>

  <GuidePopup tone="guide-green" heading={<GuideHeading icon={BookOpen} title="新手使用指南"/>}>
   <div className="guide-section-body">
    <div className="guide-role-grid">
     <GuideSteps title="管理者" steps={managerSteps} tone="blue"/>
     <GuideSteps title="照護人員" steps={caregiverSteps} tone="green"/>
    </div>
    <section className="guide-lifecycle">
     <h3>照護任務生命週期</h3>
     <GuidePath label="照護任務生命週期" steps={[
      {title:'待指派任務池',icon:ClipboardList},{title:'管理者指派',icon:CalendarDays},
      {title:'員工執行與回報',icon:ClipboardCheck},
      {title:'依規則處理結果',detail:'符合條件時產生後續照護任務，其餘依規則完成照護紀錄。',icon:ListChecks},
     ]}/>
    </section>
   </div>
  </GuidePopup>

  <GuidePopup tone="guide-purple" heading={<GuideHeading icon={Search} title="資料來源與搜尋說明"/>}>
   <div className="guide-section-body">
    <div className="guide-search-grid">
     <article className="guide-card guide-blue">
      <h3><GuideHeading icon={Image} title="照片比對"/></h3>
      <p>上傳照片，尋找外觀相似的動物。</p>
      <figure>
       <div className="guide-photo-pair">
        <img src={sibetanPhoto} width="80" height="81" alt="站立的灰白犬"/>
        <img src={ytPhoto} width="122" height="174" alt="俯視角度拍攝的淺棕犬"/>
       </div>
       <figcaption>靜態照片範例</figcaption>
      </figure>
     </article>
     <article className="guide-card guide-purple">
      <h3><GuideHeading icon={Search} title="外觀描述搜尋"/></h3>
      <p>輸入毛色、花紋、耳朵等可觀察特徵。</p>
      <blockquote>例如「灰白毛色、立耳、捲尾」。</blockquote>
     </article>
     <article className="guide-card guide-green">
      <h3><GuideHeading icon={Filter} title="照護條件篩選"/></h3>
      <p>依既有動物照護資料縮小範圍，例如疫苗已接種或驅蟲已完成。</p>
     </article>
     <article className="guide-card guide-orange">
      <h3><GuideHeading icon={HeartHandshake} title="領養推薦"/></h3>
      <p>填寫問卷後，系統分析條件並排序推薦動物。</p>
     </article>
    </div>
    <aside className="guide-note guide-technical">
     <h3><Info size={16} aria-hidden="true"/>技術與資料來源</h3>
     <ul>
      <li>外觀搜尋使用 CLIP。中文透過 Helsinki-NLP / OPUS-MT 本機翻譯（CC BY 4.0，Second Dawn INT8 轉換）。翻譯與外觀比對可能有誤。</li>
      <li>展示別名來自 Austin Animal Center Intakes。範例照片來自 <a href="https://www.lirmm.fr/YT-BB-Dog_Sibetan/">Sibetan 與 YT-BB-Dog 資料集</a>，Eugênio Dias Ribeiro Neto 等人（<a href="https://doi.org/10.1016/j.ecoinf.2025.103547">Ecological Informatics，2025</a>），授權為 <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>。YT-BB-Dog 另引用 <a href="https://research.google.com/youtube-bb/">Real 等人，YouTube-BoundingBoxes（CVPR 2017）</a>。</li>
      <li>照護狀態為合成展示資料。健康、個性與領養資格需另行核對，推薦排序僅供參考。</li>
     </ul>
    </aside>
   </div>
  </GuidePopup>

  <section className="guide-flow-section" aria-labelledby="usage-care-flows">
   <h2 id="usage-care-flows">四大照護流程</h2>
   {guide.isLoading&&<p role="status">載入照護流程…</p>}
   {guide.error&&<ErrorView error={guide.error}/>}
   {guide.data?.groups.map(group=><GuidePopup key={group.group} tone="guide-green" heading={<GuideHeading icon={careIcons[group.group]??ClipboardList} title={group.group}/>}>
    <FlowGraph group={group}/>
   </GuidePopup>)}
   <p className="guide-note">常用問句：第一次使用、健康照護流程、疫苗流程、驅蟲流程、絕育流程。</p>
  </section>
 </section>;
}
