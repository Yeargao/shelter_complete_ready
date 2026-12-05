"""Export a trusted locally trained pipeline to native XGBoost and a private demo manifest."""
import argparse, hashlib, json, sys
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import xgboost as xgb
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'backend'))
from adoption_speed import FEATURES,CAT,SCHEMA,SOURCE,sha,project,AdoptionSpeedModel

def main():
    p=argparse.ArgumentParser()
    for k in ('experiment','train','breeds','colors','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();sys.path.insert(0,str(a.experiment));from train_adoption_speed import load,split
    report=json.loads((a.experiment/'output/metrics.json').read_text())
    if report['selected_model']!='xgboost' or report['source_sha256']!={k:sha(getattr(a,k)) for k in ('train','breeds','colors')} or report['model_sha256']!=sha(a.experiment/'output/model.joblib'):raise ValueError('Source/model mismatch')
    # Only deserialize the locally generated trusted pipeline, never remote uploads.
    pipe=joblib.load(a.experiment/'output/model.joblib');pre=pipe.named_steps['preprocess'];enc=pre.named_transformers_['categorical'];scaler=pre.named_transformers_['age']
    if not pre.sparse_output_:raise ValueError('Expected sparse training representation')
    raw,df,_=load(a);tr,va,te,demo=split(raw,df,report['seed'])
    if hashlib.sha256('\n'.join(sorted(map(str,demo.PetID))).encode()).hexdigest()!=report['splits']['demo']['listing_id_sha256']:raise ValueError('Demo split mismatch')
    out=a.out;out.mkdir(parents=True,exist_ok=False)
    def dump(name,value):(out/name).write_text(json.dumps(value,ensure_ascii=False,sort_keys=True,allow_nan=False)+'\n',encoding='utf-8')
    columns={};baseline=[int(c[0]) for c in enc.categories_]
    for i,k in enumerate(CAT):
        probe=baseline.copy();probe[i]=-999999
        missing=enc.transform(pd.DataFrame([probe],columns=CAT)).toarray()[0]
        columns[k]={}
        for val in enc.categories_[i]:
            probe[i]=int(val);v=enc.transform(pd.DataFrame([probe],columns=CAT)).toarray()[0]
            idx=np.flatnonzero(v-missing)
            if len(idx)!=1:raise ValueError('Unexpected encoder mapping')
            columns[k][str(int(val))]=int(idx[0]+1)
    dump('encoder.json',{'width':len(pre.get_feature_names_out()),'age_mean':float(scaler.mean_[0]),'age_scale':float(scaler.scale_[0]),'columns':columns})
    pipe.named_steps['regressor'].get_booster().save_model(str(out/'model.ubj'))
    breed=pd.read_csv(a.breeds).set_index('BreedID').BreedName.to_dict()
    records=[]
    for _,r in demo.iterrows():
        f={k:int(r[k]) for k in FEATURES};name=breed.get(f['Breed1'],'未知品種')
        records.append({'source_id':hashlib.sha256(str(r.PetID).encode()).hexdigest(),'features':f,'projection':project(f,name)})
    dump('demo.json',{'schema':SCHEMA,'source':SOURCE,'records':records,'seed':report['seed']})
    golden=demo.iloc[:10][list(FEATURES)];scores=np.clip(pipe.predict(golden),0,4)
    dump('golden.json',[{'features':{k:int(r[k]) for k in FEATURES},'score':float(s)} for (_,r),s in zip(golden.iterrows(),scores)])
    dump('manifest.json',{'schema':SCHEMA,'features':list(FEATURES),'target':'AdoptionSpeed','model_version':'petfinder-xgb-'+report['model_sha256'][:12],'xgboost_version':xgb.__version__,'sha256':{n:sha(out/n) for n in ('model.ubj','encoder.json','golden.json','demo.json')}})
    model=AdoptionSpeedModel(out,sha(out/'manifest.json'))
    for name,part in [('train',tr),('validation',va),('test',te),('demo',demo)]:
        profiles=[{k:int(r[k]) for k in FEATURES} for _,r in part.iterrows()]
        expected=np.clip(pipe.predict(part[list(FEATURES)]),0,4);actual=model.predict(profiles)
        delta=float(np.max(np.abs(expected-actual)));assert delta<=1e-6,(name,delta);print(name,len(part),'max_abs_error',delta)
    print('manifest_sha256',sha(out/'manifest.json'))
if __name__=='__main__':main()
