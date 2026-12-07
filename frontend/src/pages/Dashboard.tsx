import { Link } from 'react-router-dom';
import { ArrowRight, PawPrint, Plus } from 'lucide-react';
import ResourceOverview from '../components/common/ResourceOverview';
import LlmUsage from '../components/common/LlmUsage';
import {useQuery} from '@tanstack/react-query';
import {api} from '../services/api';

export default function Dashboard() {
 const amendments=useQuery({queryKey:['report-amendments','admin'],queryFn:api.amendments,refetchInterval:15000});
 return <section className="space-y-6">
  <div className="shelter-page-heading"><div><span className="shelter-kicker">SHELTER WORKSPACE</span><h1>智慧收容所管理總覽</h1><p className="muted">掌握收容動物、照護工作及待處理事項。</p></div><Link className="action-link shelter-heading-action" to="/animals/new"><Plus size={18} aria-hidden="true"/>新增動物</Link></div>
  <div className="hero shelter-dashboard-hero"><div><span className="eyebrow">TODAY · 收容所營運</span><h2>每一份照護，都是家的起點。</h2><p>從即時資源概況掌握今天的工作，查看待審核及健康行政事項。</p></div><PawPrint className="shelter-hero-art" strokeWidth={1.1} aria-hidden="true"/></div>
  <ResourceOverview/>
  <div className="grid md:grid-cols-2 xl:grid-cols-4 gap-4">
   <Link className="quick dashboard-link" to="/resources"><strong>待審核異常回報 {amendments.data?amendments.data.filter(a=>['pending','awaiting_impact'].includes(a.status)).length:amendments.error?'查詢失敗':'載入中'} 件</strong><span>前往異常回報審核 <ArrowRight size={16} aria-hidden="true"/></span></Link>
   {[
    {to:'/animals',title:'動物名單',action:'查看與管理'},
    {to:'/health',title:'健康行政核對',action:'健康任務核對'},
    {to:'/resources',title:'資源配置',action:'查看與管理排程'},
   ].map(({to,title,action})=><Link className="quick dashboard-link" to={to} key={to}>
    <strong>{title}</strong><span>{action}<ArrowRight size={16} aria-hidden="true"/></span>
   </Link>)}
  </div>
  <LlmUsage/>
 </section>;
}
