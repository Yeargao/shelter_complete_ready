import {useQuery} from '@tanstack/react-query';
import {api} from '../services/api';

export default function AdoptionPage(){
 const query=useQuery({queryKey:['adoption-questionnaire'],queryFn:api.adoptionQuestionnaire,retry:false});
 return <section className="space-y-5">
  <div><h1>領養</h1><p className="muted">人犬性格媒合 · 研究展示</p></div>
  <div className="panel space-y-3">
   <h2>領養媒合問卷</h2>
   <p>預計使用 Big Five 人格與犬隻 C-BARQ 行為資料提供媒合建議。研究犬並非真實待領養犬，醫療與行政資料屬展示模擬。</p>
   <p>推薦不代表領養成功率或領養核准，不會修改任何動物或照護紀錄。</p>
   {query.isPending?<p role="status">正在檢查問卷與模型…</p>:query.isError?<p role="alert">{query.error instanceof Error?query.error.message:'領養媒合暫時無法使用'}</p>:<p role="status">問卷尚未完成研究驗證，目前不提供排名。</p>}
   <button type="button" className="secondary" onClick={()=>{if(!query.isFetching)void query.refetch()}} aria-disabled={query.isFetching}>重新檢查</button>
  </div>
 </section>
}
