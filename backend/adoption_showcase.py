"""Read-only adoption-speed adapter for a separately authorized showcase copy.

No historical PetFinder profile is asserted for existing animals. A pinned
review manifest can attest breed-code mapping and eligibility for an unchanged
animal row. Unknown current clinical facts are never converted into approval.
The native model is used only after deterministic screening.
"""
import hashlib
import json
from pathlib import Path
from adoption_speed import AdoptionSpeedPredictor, FEATURES, CAT, FLAGS, validate_profile
from adoption_priority_policy import VERSION, QUESTIONS, CARE_RULES, rank_candidates, validate_answers

MODEL_SHA='d0ef93fc38ecef719fc5303ba53b752a5adae8d608ac4bdbe067e6e0e6dd3c49'
ARCHIVE=Path(__file__).resolve().parent/'adoption_assets'/'adoption_speed_model_only.zip'
SCOPE='showcase_current_review'
SCHEMA='adoption-showcase-review-v1'
FIELDS=('id','name','species','breed','age_months','sex','health_status','vaccinated','dewormed','sterilized','intake_date','is_active')
LIMITATIONS=['本模式僅使用隔離展示資料庫現有在所動物，不是 PetFinder 歷史樣本。',
             '品種編碼、領養資格及現行照護事實須經核對；未知、缺值或變更列入待確認。',
             '領養難度是 0–4 序位預測，非天數或成功率，不核准實際領養。']

def fingerprint(row):
    raw=json.dumps({k:row[k] for k in FIELDS},sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()

def load_reviews(path=None,expected_sha=None):
    if not path and not expected_sha:return {}
    if not path or not expected_sha:raise ValueError('Both review path and hash required')
    with Path(path).open('rb') as f:raw=f.read(2*1024*1024+1)
    if len(raw)>2*1024*1024 or hashlib.sha256(raw).hexdigest()!=expected_sha:raise ValueError('Review digest mismatch')
    doc=json.loads(raw)
    if not isinstance(doc,dict) or set(doc)!={'schema','reviews'} or doc['schema']!=SCHEMA or not isinstance(doc['reviews'],list):
        raise ValueError('Invalid review manifest')
    reviews={}
    for item in doc['reviews']:
        if (not isinstance(item,dict) or set(item)!={'animal_id','profile_sha256','breed_code','breed_source','adoption_eligible','reviewed_by','eligibility_source'}
                or type(item['animal_id']) is not int or item['animal_id']<=0 or item['animal_id'] in reviews
                or type(item['reviewed_by']) is not int or item['reviewed_by']!=1
                or type(item['adoption_eligible']) is not bool
                or type(item['breed_code']) is not int or item['breed_code']<0
                or not isinstance(item['profile_sha256'],str) or len(item['profile_sha256'])!=64
                or any(c not in '0123456789abcdef' for c in item['profile_sha256'])
                or any(not isinstance(item[k],str) or not 1<=len(item[k].strip())<=1000 for k in ('breed_source','eligibility_source'))):
            raise ValueError('Invalid or duplicate reviewed profile')
        reviews[item['animal_id']]=item
    return reviews

def verified_review(row,reviews):
    review=reviews.get(row['id'])
    return review if review and review['profile_sha256']==fingerprint(row) else None

def profile(row,review,encoder):
    if not review or not row['breed'] or row['species'] not in ('dog','cat'):raise ValueError('Missing verified breed mapping')
    health={'healthy':1,'injured':2}.get(row['health_status'])
    f={'Type':{'dog':1,'cat':2}[row['species']], 'Age':row['age_months'], 'Breed1':review['breed_code'],
       'Gender':{'male':1,'female':2}.get(row['sex']), 'Health':health}
    inverse={v:k for k,v in FLAGS.items()}
    for field in ('Vaccinated','Dewormed','Sterilized'):f[field]=inverse.get(row[field.lower()])
    validate_profile(f)
    if any(str(f[k]) not in encoder['columns'][k] for k in CAT):
        raise ValueError('Unseen category; no implicit unknown-code fallback')
    return f

class ShowcaseAdoptionService:
    def __init__(self,predictor,reviews):
        self.predictor=predictor
        self.reviews=reviews

    def public_questionnaire(self):
        return {'questionnaire_version':VERSION,'model_version':self.predictor.manifest['model_version'],
                'language':'zh-TW','limitations':LIMITATIONS,'data_scope':SCOPE,
                'items':[{'id':k,'text':v,'options':[{'value':1,'label':'否'},{'value':2,'label':'是（不限是否已完成該條件）'} if k!='accept_injured' else {'value':2,'label':'是（限經專業人員確認可領養）'}]} for k,v in QUESTIONS.items()],
                'options':[]}

    def recommendations(self,db,answers):
        if set(answers)!=set(QUESTIONS) or any(type(v) is not int or v not in (1,2) for v in answers.values()):raise ValueError('Invalid questionnaire')
        a={k:v==2 for k,v in answers.items()};validate_answers(a)
        rows=db.execute('SELECT '+','.join(FIELDS)+' FROM animals WHERE is_active=1 ORDER BY id').fetchall()
        candidates=[];features=[];valid=[];details={};na=0
        for row in rows:
            review=verified_review(row,self.reviews)
            eligible=review['adoption_eligible'] if review else None
            health=row['health_status'] if row['health_status'] in ('healthy','injured') else 'unknown'
            item={'animal_id':row['id'],'is_active':True,'adoption_eligible':eligible,
                  'vaccinated':row['vaccinated'],'dewormed':row['dewormed'],'sterilized':row['sterilized'],'health':health}
            if row['species'] not in ('dog','cat'):
                item['adoption_eligible']=False;na+=1
            candidates.append(item)
            # Never predict an unapproved animal or a rejected/unknown care condition.
            if item['adoption_eligible'] is not True:continue
            if any(item[field] not in (acceptable,unacceptable) or
                   (item[field]==unacceptable and not a[question])
                   for field,acceptable,unacceptable,question in CARE_RULES):continue
            try:f=profile(row,review,self.predictor.encoder)
            except (ValueError,KeyError,TypeError):continue
            features.append(f);valid.append(item)
            details[row['id']]={k:row[k] for k in ('name','breed','age_months','species','dewormed','vaccinated','sterilized')}
            details[row['id']]['health']=health
        if features:
            scores=self.predictor.predict(features)
            if len(scores)!=len(valid):raise ValueError('Prediction length mismatch')
            for item,score in zip(valid,scores):item['predicted_adoption_speed']=score
        result=rank_candidates(candidates,a)
        return {'changed':False,'data_scope':SCOPE,'model_version':self.predictor.manifest['model_version'],
                'questionnaire_version':VERSION,'candidate_count':len(rows),'excluded_count':len(result['excluded_ids']),
                'needs_review_count':len(result['needs_review_ids']),'not_applicable_count':na,
                'limitations':LIMITATIONS,'recommendations':[dict(v,**details[v['animal_id']]) for v in result['recommendations']]}
