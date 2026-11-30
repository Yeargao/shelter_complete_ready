import {useEffect,useState} from 'react';
import {api,type AmendmentRequest} from '../../services/api';
function EvidencePhoto({requestId,photoId}:{requestId:string;photoId:string}) {
 const [src,setSrc]=useState(''); const [error,setError]=useState(false);
 useEffect(()=>{let active=true,url='';api.amendmentPhoto(requestId,photoId).then(blob=>{if(active){url=URL.createObjectURL(blob);setSrc(url);}}).catch(()=>{if(active)setError(true);});return()=>{active=false;if(url)URL.revokeObjectURL(url);};},[requestId,photoId]);
 return error?<span>無法顯示佐證照片</span>:src?<img width={160} className="rounded-lg" src={src} alt="異常回報佐證照片"/>:null;
}
export default function AmendmentPhotos({request}:{request:AmendmentRequest}) {
 return <div className="flex flex-wrap gap-2">{(request.photo_ids??[]).map(id=><EvidencePhoto key={id} requestId={request.request_id} photoId={id}/>)}</div>;
}
