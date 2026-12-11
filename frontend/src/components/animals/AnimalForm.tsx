import {displayText} from '../../services/displayValues';
import {PhotoComparison} from '../common/SmartPanels';
import {taipeiToday} from '../common/scheduleDates';
import { useEffect,useRef,useState } from "react";
import CameraCapture from '../common/CameraCapture';
import {api,type PhotoObservation,type ClipCheck,type ClipDecision} from '../../services/api';
import type { AnimalInput } from "../../types";

const defaults: AnimalInput = {
  name: "",
  description: "",
  species: "dog",
  breed: null,
  age_months: null,
  sex: "unknown",
  health_status: "unknown",
  vaccinated: "unknown",
  sterilized: "unknown",
  dewormed: "unknown",
  intake_date: taipeiToday(),
  photo_url: null,
};

export default function AnimalForm({ initial, onSubmit, photoCacheId, animalId, clipMode=false, onClipComplete }: { initial?: AnimalInput; onSubmit: (animal: AnimalInput) => Promise<void>; photoCacheId?:string; animalId?:number; clipMode?:boolean; onClipComplete?:(id:number)=>Promise<void> }) {
  const [values, setValues] = useState<AnimalInput>(()=>initial||{...defaults,intake_date:taipeiToday()});
  const [busy, setBusy] = useState(false);
  const submitting=useRef(false);
  const [error, setError] = useState("");
  const [analysis,setAnalysis]=useState<PhotoObservation>();
  const [analyzing,setAnalyzing]=useState(false);
  const [photoError,setPhotoError]=useState('');
  const dataPhoto=values.photo_url?.startsWith('data:image/jpeg;base64,')?values.photo_url.split(',')[1]:null;
  const hasLocalPhoto=Boolean(values.photo_url?.startsWith('data:image/'));
  const [check,setCheck]=useState<{url:string;description:string;result:ClipCheck}>();
  const [checking,setChecking]=useState(false),[clipError,setClipError]=useState(''),[retry,setRetry]=useState(0);
  const [decision,setDecision]=useState<ClipDecision>(),[candidate,setCandidate]=useState<number|null>(null);
  const [reason,setReason]=useState(''),[approved,setApproved]=useState(false);
  const dialog=useRef<HTMLDialogElement>(null);
  const description=(values.description??"").trim();
  const currentCheck=check?.url===values.photo_url&&check?.description===description?check:undefined;
  useEffect(()=>{
    let valid=true;
    setCheck(undefined);setApproved(false);setDecision(undefined);setCandidate(null);setReason('');setClipError('');
    if(dialog.current?.open)dialog.current.close();
    if(!clipMode||!values.photo_url){setChecking(false);return;}
    const url=values.photo_url;setChecking(true);
    void api.clipCheck(url,description).then(result=>{
      if(!valid)return;
      if((result.mode!=='clip_embedding'&&result.mode!=='sha256')||!result.confirmation_required)throw Error('未完成重複建檔檢查');
      setCheck({url,description,result});
    }).catch(e=>{if(valid)setClipError(e instanceof Error?e.message:String(e));}).finally(()=>{if(valid)setChecking(false);});
    return()=>{valid=false;};
  },[clipMode,values.photo_url,retry]);
  useEffect(()=>{if(currentCheck&&dialog.current&&!dialog.current.open)dialog.current.showModal();},[currentCheck]);
  const canConfirm=Boolean(decision&&reason.trim()&&(decision==='new'||candidate!==null));
  const saveDisabled=busy||analyzing||checking||Boolean(clipMode&&values.photo_url&&(!currentCheck||!approved||!canConfirm));
  const update = (key: keyof AnimalInput, value: AnimalInput[keyof AnimalInput]) => setValues((prev) => ({ ...prev, [key]: value }));

  return (
    <form className="panel grid md:grid-cols-2 gap-4" aria-busy={busy} onSubmit={async (event) => {
      event.preventDefault();
      if(submitting.current||analyzing||checking)return;
      submitting.current=true;setBusy(true);
      setError("");
      try {
        if(!values.name.trim())throw Error('請填寫動物名稱');
        if(values.intake_date>taipeiToday())throw Error('入所日期不能晚於今日');
        const animal={...values,name:values.name.trim(),description};
        if(clipMode&&animal.photo_url){
          if(!currentCheck||!approved||!decision||!canConfirm||!onClipComplete)throw Error('請完成重複建檔檢查與人工確認');
          const result=await api.clipConfirm({check_id:currentCheck.result.check_id,animal,decision,existing_id:decision==='new'?null:candidate,reason:reason.trim()});
          await onClipComplete(result.animal_id);
        }else await onSubmit(animal);
      } catch (err) {
        setError(err instanceof Error ? err.message : String(err));
      } finally {
        submitting.current=false;setBusy(false);
      }
    }}>
      <label>名稱（必填）<input required value={values.name} onChange={(event) => update("name", event.target.value)} /></label>
      <label className="md:col-span-2">文字描述（選填）<textarea rows={3} maxLength={1000} value={values.description??""} onChange={event=>{update("description",event.target.value);setApproved(false);}} placeholder="例如：黑白短毛、左耳有缺口"/><small className="muted">可填寫辨識特徵；請勿輸入個人資料。{clipMode&&values.photo_url&&"修改描述後須重新檢查。"}</small></label>
      <label>種類<select value={values.species} onChange={(event) => update("species", event.target.value as AnimalInput["species"])}>{[["dog","犬"],["cat","貓"],["other","其他"]].map(([value,label]) => <option key={value} value={value}>{label}</option>)}</select></label>
      <label>品種<input value={displayText(values.breed || "")} onChange={(event) => {const value=event.target.value;if(value!==displayText(values.breed||""))update("breed",value||null);}} /></label>
      <label>年齡（月）<input type="number" min="0" value={values.age_months ?? ""} onChange={(event) => update("age_months", event.target.value === "" ? null : Number(event.target.value))} /></label>
      <label>性別<select value={values.sex} onChange={(event) => update("sex", event.target.value as AnimalInput["sex"])}>{[["unknown","未知"],["male","雄性"],["female","雌性"]].map(([value,label]) => <option key={value} value={value}>{label}</option>)}</select></label>
      <label>健康狀況<select value={values.health_status} onChange={(event) => update("health_status", event.target.value)}>{[["unknown","未註明"],["healthy","健康"],["needs_review","待確認"],["serious","嚴重狀況（舊資料）"],...(["sick","injured"].includes(values.health_status)?[[values.health_status,values.health_status==="sick"?"生病":"受傷"]]:[])].map(([value,label]) => <option key={value} value={value}>{label}</option>)}</select></label>
      {(["vaccinated", "sterilized", "dewormed"] as const).map((key) => (
        <label key={key}>{({vaccinated:"疫苗施打",sterilized:"絕育",dewormed:"驅蟲"})[key]}
          <select value={values[key]} onChange={(event) => update(key, event.target.value as AnimalInput["vaccinated"])}>
            <option value="unknown">未知</option>
            <option value="yes">是</option>
            <option value="no">否</option>
          </select>
        </label>
      ))}
      <label>入所日期（必填）<input required type="date" max={taipeiToday()} value={values.intake_date} onChange={(event) => update("intake_date", event.target.value)} /></label>
      <div className="md:col-span-2 space-y-2">
       {!clipMode&&<label>照片網址（選填）<input value={dataPhoto?'':values.photo_url||''} disabled={busy||analyzing} onChange={event=>{update('photo_url',event.target.value||null);setAnalysis(undefined);setPhotoError('');}} /></label>}
       {clipMode&&<p className="muted">上傳照片後自動檢查相同圖片及疑似重複動物；保留原始照片。相似度不是個體身分機率。</p>}
       <CameraCapture actions={<button type="submit" disabled={saveDisabled}>{busy?"儲存中…":"儲存動物"}</button>} preserveOriginal={clipMode} disabled={busy||analyzing||checking} onPhoto={photo=>{update('photo_url',photo);setAnalysis(undefined);setPhotoError('');}}/>
       {(clipMode?hasLocalPhoto:!!dataPhoto)&&<><img className="rounded-lg max-w-xs w-full" src={values.photo_url||''} alt="動物照片預覽"/>
        <div className="flex flex-wrap gap-2">
         {!clipMode&&dataPhoto&&<button type="button" className="secondary" disabled={busy||analyzing} onClick={async()=>{setAnalyzing(true);setPhotoError('');setAnalysis(undefined);try{setAnalysis(await api.analyzePhoto(dataPhoto));}catch(e){setPhotoError(e instanceof Error?e.message:String(e));}finally{setAnalyzing(false);}}}>{analyzing?'AI 分析中…':'辨識照片外觀'}</button>}
         <button type="button" className="secondary" disabled={busy||analyzing} onClick={()=>{update('photo_url',null);setAnalysis(undefined);setPhotoError('');}}>移除照片</button>
        </div></>}
       {photoError&&<p role="alert">{photoError}</p>}
       {analysis&&<div className="rounded-lg border p-3 space-y-2"><strong>AI 外觀建議（須人工確認）</strong>
        <p>種類：{analysis.species} · 可能品種：{displayText(analysis.breed||'不確定')} · 毛色：{analysis.coat_color||'不確定'}</p>
        <p>{analysis.observation}</p><p>照片品質：{analysis.image_quality}</p>
        <button type="button" className="secondary" disabled={busy||analysis.image_quality==='unusable'} onClick={()=>{const species=analysis.species;setValues(v=>({...v,species:species==='unknown'?v.species:species,breed:analysis.breed||v.breed}));}}>套用種類與品種建議</button>
        <p className="muted">毛色僅作觀察提示；不由照片判斷健康、年齡、性別或醫療紀錄。</p>
       </div>}
      </div>
      {photoCacheId&&!clipMode&&<PhotoComparison cacheId={photoCacheId} currentPhoto={values.photo_url} animalId={animalId} embedded/>}
      {clipMode&&values.photo_url&&<section aria-label="重複建檔檢查" className="md:col-span-2 space-y-2">
        {checking&&<p role="status">正在比對照片與文字描述…</p>}
        {!checking&&!currentCheck&&!clipError&&<button type="button" className="secondary" onClick={()=>setRetry(x=>x+1)}>重新檢查照片與描述</button>}
        {clipError&&<><p role="alert">{clipError}</p><button type="button" className="secondary" onClick={()=>setRetry(x=>x+1)}>重新檢查</button></>}
        {currentCheck&&<><p role="status">已比對 {currentCheck.result.gallery_photos} 張照片、{currentCheck.result.gallery_animals} 隻動物。{approved?'已人工確認選擇':'尚未人工確認'}</p>
          <button type="button" className="secondary" onClick={()=>dialog.current?.showModal()}>檢視疑似重複候選</button>
          <button type="button" className="secondary" onClick={()=>setRetry(x=>x+1)}>重新檢查</button></>}
        <dialog className="intake-review" ref={dialog} aria-label="疑似重複建檔提醒" onCancel={()=>setApproved(false)}
          style={{width:'min(92vw,720px)',maxHeight:'85dvh',overflowY:'auto',borderRadius:12,padding:16,margin:'auto'}}>
          {currentCheck&&<div className="space-y-3">
            <h2>疑似重複建檔提醒</h2><p>{currentCheck.result.warning}</p>
            <p className="muted">顯示 {currentCheck.result.candidates.length} 筆候選。</p>
            {currentCheck.result.candidates.map(c=><div key={c.animal_id} className="rounded-lg border p-2 flex flex-wrap gap-2 items-start">
              <img src={c.photo_preview} alt={c.name} style={{width:72,height:72,objectFit:'contain'}}/>
              <div className="space-y-1" style={{minWidth:0,flex:'1 1 120px'}}>
                <strong>#{c.animal_id} {c.name}</strong>
                <p>{c.is_active?'在所':'已離所'}{c.score!==null&&' · 相似度 '+c.score.toFixed(4)}</p>
                {c.description&&<p className="break-words">文字描述：{c.description}</p>}
                {c.description_score!=null&&<p>文字相似度：{(c.description_score*100).toFixed(0)}%</p>}
                {c.exact_sha256_match&&<p>原始照片完全相同</p>}
                <label><input type="radio" name="clip-choice" checked={candidate===c.animal_id&&decision!=='new'} onChange={()=>{setCandidate(c.animal_id);setDecision(c.is_active?'existing':'readmit');setApproved(false);}}/> {c.is_active?'沿用此編號':'以此編號重新入所'}</label>
              </div>
            </div>)}
            <label><input type="radio" name="clip-choice" checked={decision==='new'} onChange={()=>{setDecision('new');setCandidate(null);setApproved(false);}}/> 確認為不同動物，繼續新建</label>
            <label>人工確認理由<textarea value={reason} maxLength={500} onChange={e=>{setReason(e.target.value);setApproved(false);}}/></label>
            <div className="flex flex-wrap gap-2">
              <button type="button" disabled={!canConfirm} onClick={()=>{setApproved(true);dialog.current?.close();}}>確認此選擇</button>
              <button type="button" className="secondary" onClick={()=>{setApproved(false);dialog.current?.close();}}>取消確認</button>
            </div>
          </div>}
        </dialog>
      </section>}
      <div className="md:col-span-2">
        {error && <p role="alert" className="text-red-700">{error}</p>}

      </div>
    </form>
  );
}
