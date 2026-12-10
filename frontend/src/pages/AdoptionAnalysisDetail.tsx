import {useQuery} from '@tanstack/react-query';
import {Link, useParams} from 'react-router-dom';
import {api, type AnalysisStatus} from '../services/api';
import {stayLabel} from '../services/stayDuration';

export const analysisStatusLabel: Record<AnalysisStatus,string> = {
 analyzed: '已分析', unanalysed: '尚未分析', stale: '分析已過期', unavailable: '分析不可用',
};

const names: Record<string,string> = {
 Type: '物種', Age: '年齡（月）', Breed1: '品種編碼', Gender: '性別編碼',
 Vaccinated: '疫苗編碼', Dewormed: '驅蟲編碼', Sterilized: '絕育編碼', Health: '健康編碼',
};

export default function AdoptionAnalysisDetail() {
 const {id = ''} = useParams();
 const query = useQuery({
  queryKey: ['adoption-analysis', id],
  queryFn: ({signal}) => api.adoptionAnalysis(id, signal),
  retry: false,
 });
 const analysis = query.data;
 if (!analysis) return <section className="panel space-y-3">
  <Link to="/adoption">返回領養分析</Link>
  <p role={query.isError ? 'alert' : 'status'}>{query.isError ? query.error.message : '正在載入分析…'}</p>
 </section>;
 const animal = analysis.animal;
 const terms = [...(analysis.contributions_json ?? [])].sort(
  (a, b) => Math.abs(b.shap) - Math.abs(a.shap) || a.feature.localeCompare(b.feature),
 );
 const max = Math.max(0.000001, ...terms.map(term => Math.abs(term.shap)));
 const increasing = terms.find(term => term.shap > 0);
 const decreasing = terms.find(term => term.shap < 0);
 let running = analysis.base_value ?? 0;
 const waterfall = terms.map(term => {
  const from = running;
  running += term.shap;
  return {...term, from, to:running};
 });
 const low = Math.min(analysis.base_value ?? 0, ...waterfall.map(term => term.to));
 const high = Math.max(analysis.base_value ?? 0, ...waterfall.map(term => term.to));
 const position = (value: number) => (value-low) / Math.max(high-low, 0.000001) * 100;
 return <section className="space-y-4 adoption-analysis-detail">
  <Link to="/adoption">返回領養分析</Link>
  <div className="panel space-y-2">
   {analysis.photo_preview
    ? <img className="analysis-detail-photo rounded-lg" src={analysis.photo_preview} alt={animal.name + ' 的照片'}/>
    : <div className="shelter-adoption-photo shelter-adoption-placeholder">無縮圖</div>}
   <h1>{animal.name}</h1>
   <p>{stayLabel(animal.intake_date)}</p>
   <p>{animal.species === 'dog' ? '犬' : animal.species === 'cat' ? '貓' : '其他'} · {animal.breed || '品種未知'} · {animal.age_months ?? '未知'} 月</p>
   <p>{analysisStatusLabel[analysis.status]}</p>
   {analysis.status === 'stale' && <p>下列歷史結果對應舊資料。</p>}
   {analysis.score != null && <p>領養等待指數 {analysis.score.toFixed(3)} / 4</p>}
   
   {analysis.model_version && null}
   {analysis.analyzed_at && <p>分析時間 <time dateTime={analysis.analyzed_at}>{new Date(analysis.analyzed_at).toLocaleString('zh-TW', {timeZone:'Asia/Taipei'})}</time>（台北）</p>}
  </div>
  {terms.length > 0 && <div className="panel space-y-3">
   <h2>SHAP 特徵貢獻</h2>
   <p>原始模型尺度 · 基準值 {analysis.base_value?.toFixed(6)} · 加總後 {analysis.raw_margin?.toFixed(6)}</p>
   
   {increasing && <p>主要提高因素 {names[increasing.feature] ?? increasing.feature}</p>}
   {decreasing && <p>主要降低因素 {names[decreasing.feature] ?? decreasing.feature}</p>}
   <ul className="space-y-3">
    {terms.map(({feature,value,shap}) => <li key={feature}>
     <p>{names[feature] ?? feature} · 特徵值 {value} · 貢獻 {shap > 0 ? '+' : ''}{shap.toFixed(6)}</p>
     <div className="analysis-bar" aria-hidden="true">
      <span style={{width:`${Math.abs(shap)/max*50}%`, left:`${shap < 0 ? 50-Math.abs(shap)/max*50 : 50}%`}}
       className={shap < 0 ? 'analysis-bar-negative' : 'analysis-bar-positive'}/>
     </div>
    </li>)}
   </ul>
   <h3>SHAP 瀑布圖</h3>
   
   <ol className="space-y-2">
    {waterfall.map(term => <li key={term.feature}>
     <p>{names[term.feature] ?? term.feature} · {term.from.toFixed(6)} → {term.to.toFixed(6)}</p>
     <div className="analysis-waterfall-bar" aria-hidden="true">
      <span style={{left:`${position(Math.min(term.from,term.to))}%`,
        width:`${Math.abs(position(term.to)-position(term.from))}%`}}
       className={term.shap < 0 ? 'analysis-bar-negative' : 'analysis-bar-positive'}/>
     </div>
    </li>)}
   </ol>
  </div>}
 </section>;
}
