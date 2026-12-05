import {useRef,useState} from 'react';
import {Link} from 'react-router-dom';
import {api,ApiError,type BiforCheck,type BiforCheckInput,type BiforConfirmInput} from '../../services/api';
import type {AnimalInput} from '../../types';
import CameraCapture from '../common/CameraCapture';

const PREFIX='data:image/jpeg;base64,';
export default function BiforReview({animal,onCancel,onComplete}:{animal:AnimalInput;onCancel:()=>void;onComplete:(id:number)=>Promise<void>}){
 const [photos,setPhotos]=useState<string[]>(animal.photo_url?.startsWith(PREFIX)?[animal.photo_url]:[]);
 const [verified,setVerified]=useState(false),[source,setSource]=useState('');
 const [result,setResult]=useState<BiforCheck|null>(null);
 const [choice,setChoice]=useState(''),[reason,setReason]=useState('');
 const [busy,setBusy]=useState(false),[error,setError]=useState('');
 const [attempted,setAttempted]=useState<BiforConfirmInput|null>(null);
 const request=useRef<BiforCheckInput|null>(null),running=useRef(false);
 function resetCheck(){
  setResult(null);setChoice('');setReason('');setAttempted(null);request.current=null;setError('');
 }
 function editPhotos(update:(current:string[])=>string[]){
  setPhotos(update);setVerified(false);resetCheck();
 }
 async function check(){
  if(running.current||!verified||!source.trim()||photos.length===0)return;
  running.current=true;setBusy(true);setError('');
  try{
   const body=request.current??{request_key:crypto.randomUUID(),animal,photos:photos.map(p=>p.slice(PREFIX.length)),verified_single_dog:verified,source_and_permission:source.trim()};
   request.current=body;
   const value=await api.biforCheck(body);setResult(value);setChoice('');setReason('');
  }catch(e){
   setError(e instanceof Error?e.message:String(e));
   if(e instanceof ApiError&&e.status===409)request.current=null;
  }finally{running.current=false;setBusy(false);}
 }
 async function confirm(){
  if(running.current||!result||!request.current)return;
  if(!attempted&&(!choice||!reason.trim()))return;
  const selected=result.candidates.find(c=>String(c.animal_id)===choice);
  if(!attempted&&choice!=='new'&&(!selected||(selected.is_active&&!result.can_confirm_active_existing)))return;
  const body=attempted??{...request.current,check_id:result.check_id,decision:choice==='new'?'new':'existing',existing_id:choice==='new'?null:Number(choice),reason:reason.trim()};
  running.current=true;setBusy(true);setError('');setAttempted(body);
  try{
   const value=await api.biforConfirm(body);
   await onComplete(value.animal_id);
  }catch(e){
   if(e instanceof ApiError&&e.status===409){
    resetCheck();setError('原檢查已失效，請重新檢查。'+e.message);
   }else setError((e instanceof Error?e.message:String(e))+'。請使用相同確認重試，不要另外新增動物。');
  }finally{running.current=false;setBusy(false);}
 }
 return <section className="panel space-y-4" aria-busy={busy} aria-labelledby="bifor-title">
  <h2 id="bifor-title">犬隻重複建檔檢查（隔離研究）</h2>
  <p>即將建檔：{animal.name}。請核對照片中的單一犬隻，先檢查是否已存在。相似度不代表同一犬隻機率。</p>
  {!result&&<>
   <p className="muted">請提供 1–3 張已裁切、只有該犬隻且具有使用權的照片。隔離展示資料庫會在確認後保存照片與更新索引；舊版唯讀索引仍需重新建立。</p>
   <div className="flex flex-wrap gap-3">
    {photos.map((p,i)=><div key={p} className="space-y-1 min-w-0"><img src={p} alt={'檢索照片 '+(i+1)} className="rounded-lg w-24 h-24 object-contain"/><button type="button" className="secondary" disabled={busy} onClick={()=>editPhotos(a=>a.filter((_,j)=>j!==i))}>移除照片 {i+1}</button></div>)}
   </div>
   {photos.length<3&&<CameraCapture disabled={busy} albumLimit={3-photos.length} label="拍攝檢索照片" onPhoto={p=>{if(p.startsWith(PREFIX))editPhotos(a=>a.includes(p)||a.length>=3?a:[...a,p]);}}/>}
   <label>照片來源與使用權<input maxLength={1000} value={source} disabled={busy} onChange={e=>{setSource(e.target.value);resetCheck();}}/></label>
   <label className="flex items-center gap-2"><input type="checkbox" checked={verified} disabled={busy} onChange={e=>{setVerified(e.target.checked);resetCheck();}}/>我已確認每張照片均為同一隻犬、單犬裁切且有使用權。</label>
   <button type="button" disabled={busy||!verified||!source.trim()||!photos.length} onClick={()=>void check()}>{busy?'比對中…':'執行重複建檔檢查'}</button>
  </>}
  {result&&<>
   <h3>本次檢索照片</h3><div className="flex flex-wrap gap-2">{photos.map((p,i)=><img key={p} src={p} alt={'檢索照片 '+(i+1)} className="w-24 h-24 object-contain rounded-lg"/>)}</div>
   <h3 tabIndex={-1}>候選犬隻（最多五隻）</h3>
   <p role="status">{result.warning}</p>
   {!result.candidates.length&&<p>目前沒有候選；不可因此自動判定為新個體。</p>}
   <fieldset className="space-y-3 min-w-0" disabled={busy||!!attempted}>
    <legend>人工核對結果</legend>
    {result.candidates.map(c=><div className="rounded-lg border p-3 space-y-2 min-w-0" key={c.animal_id}>
     <p className="break-words"><strong>#{c.animal_id} {c.name}</strong> · {c.is_active?'在所':'已離所'}</p>
     <p>Cosine similarity：{c.similarity.toFixed(4)}</p>
     {c.photo_preview&&<div className="space-y-1"><img src={c.photo_preview} alt={'候選比對照片 '+c.image_id} className="max-w-full w-40 h-40 object-contain rounded-lg"/><p className="muted break-words">{c.photo_source} · {c.photo_license}</p></div>}
     <p className="muted">比對照片 ID：{c.image_id}。{c.photo_preview?'請與原始檢索照片核對，不可只依分數確認。':'目前未提供精確比對照片預覽，請另開既有動物資料核對；不可只依分數確認。'}</p>
     <Link to={'/animals/'+c.animal_id} target="_blank" rel="noopener noreferrer">另開既有動物 #{c.animal_id} 資料</Link>
     {c.is_active&&!result.can_confirm_active_existing?<p className="muted">若確認為同一隻且仍在所，請停止新增，直接使用原紀錄。</p>:<label className="flex items-center gap-2"><input type="radio" name="bifor-choice" value={String(c.animal_id)} checked={choice===String(c.animal_id)} onChange={()=>setChoice(String(c.animal_id))}/>{c.is_active?'同一犬隻，沿用原在所紀錄':'同一犬隻，以原編號重新入所'}</label>}
    </div>)}
    <label className="flex items-center gap-2"><input type="radio" name="bifor-choice" value="new" checked={choice==='new'} onChange={()=>setChoice('new')}/>人工確認為不同犬隻，建立新個體</label>
    <label>人工確認依據<textarea maxLength={1000} rows={3} value={reason} onChange={e=>setReason(e.target.value)}/></label>
   </fieldset>
   <button type="button" disabled={busy||(!attempted&&(!choice||!reason.trim()))} onClick={()=>void confirm()}>{busy?'確認中…':attempted?'重試相同確認':'確認並儲存'}</button>
   {!attempted&&<button type="button" className="secondary" disabled={busy} onClick={resetCheck}>重新檢查</button>}
  </>}
  {error&&<p role="alert" className="text-red-700">{error}</p>}
  {!attempted&&<button type="button" className="secondary" disabled={busy} onClick={onCancel}>不確定／返回表單（不儲存）</button>}
 </section>;
}
