"""Isolated historical-profile adoption-speed research runtime; no production clinical approval."""
import hashlib
import json
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
from adoption_priority_policy import VERSION, QUESTIONS, rank_candidates, validate_answers

FEATURES = ('Type','Age','Breed1','Gender','Vaccinated','Dewormed','Sterilized','Health')
CAT = tuple(k for k in FEATURES if k != 'Age')
SOURCE = 'PetFinder.my historical profile research demo'
SCHEMA = 'adoption-speed-native-v1'
MODEL_ONLY_SCHEMA = 'adoption-speed-model-only-v1'
MODEL_FILES = {'model.ubj','encoder.json'}
FLAGS = {1:'yes',2:'no',3:'unknown'}
LIMITATIONS = ['歷史刊登資料與模擬領養資格，非目前待領養動物或實際病歷。', '領養難度為 0–4 序位模型分數，越大越優先，非天數或成功率。', '資料未知或狀態變更須重新評估；不核准實際領養。']

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def validate_profile(f):
    if not isinstance(f, dict) or set(f) != set(FEATURES) or any(type(v) is not int for v in f.values()):
        raise ValueError('Invalid feature schema')
    if f['Type'] not in (1,2) or not 0<=f['Age']<=300 or f['Breed1']<0 or f['Gender'] not in (1,2) or f['Health'] not in (1,2,3):
        raise ValueError('Invalid profile domain')
    if any(f[k] not in FLAGS for k in ('Vaccinated','Dewormed','Sterilized')):
        raise ValueError('Invalid care domain')
    return f

def project(f, breed):
    validate_profile(f)
    return dict(species={1:'dog',2:'cat'}[f['Type']], age_months=f['Age'], breed=breed,
                sex={1:'male',2:'female'}[f['Gender']], vaccinated=FLAGS[f['Vaccinated']],
                dewormed=FLAGS[f['Dewormed']], sterilized=FLAGS[f['Sterilized']],
                health_status={1:'healthy',2:'needs_review',3:'serious'}[f['Health']])

def installed_xgboost_version():
    """Resolve distribution metadata without importing the native runtime.

    Both packages provide the same Python module; installing both is unsafe.
    The parent must keep checking the manifest without loading the model.
    """
    from importlib.metadata import PackageNotFoundError, version
    installed = []
    for name in ('xgboost', 'xgboost-cpu'):
        try:
            installed.append((name, version(name)))
        except PackageNotFoundError:
            pass
    if not installed:
        raise PackageNotFoundError('xgboost or xgboost-cpu')
    if len(installed) != 1:
        raise ValueError('Conflicting XGBoost distributions')
    return installed[0][1]


def native_xgboost():
    expected = installed_xgboost_version()
    import xgboost as xgb
    if xgb.__version__ != expected:
        raise ValueError('XGBoost distribution/module version mismatch')
    return xgb


def read_model_archive(archive,expected_sha,installed_version):
    raw = Path(archive).read_bytes()
    if not expected_sha or hashlib.sha256(raw).hexdigest()!=expected_sha:
        raise ValueError('Untrusted model archive')
    with ZipFile(BytesIO(raw)) as z:
        entries = z.infolist()
        if (len(entries)!=3 or {e.filename for e in entries}!=MODEL_FILES|{'model-manifest.json'}
                or any(e.file_size>8*1024*1024 for e in entries)):
            raise ValueError('Invalid model-only archive')
        m=json.loads(z.read('model-manifest.json'))
        if (m['schema']!=MODEL_ONLY_SCHEMA or m['features']!=list(FEATURES)
                or m['xgboost_version']!=installed_version or m['target']!='AdoptionSpeed'
                or set(m['sha256'])!=MODEL_FILES):
            raise ValueError('Incompatible model-only manifest')
        data={name:z.read(name) for name in MODEL_FILES}
        if any(hashlib.sha256(raw_bytes).hexdigest()!=m['sha256'][name]
               for name,raw_bytes in data.items()):
            raise ValueError('Model-only member hash mismatch')
    return m,data

class AdoptionSpeedPredictor:
    """Model-only inference from a pinned archive, without listings or labels."""

    def __init__(self, archive, expected_sha):
        xgb=native_xgboost()
        m,data=read_model_archive(archive,expected_sha,xgb.__version__)
        self._load_native(data['encoder.json'],data['model.ubj'])
        self.manifest=m

    def _load_native(self, encoder_bytes, model_bytes):
        import xgboost as xgb
        self.encoder=json.loads(encoder_bytes)
        self.model=xgb.Booster()
        self.model.load_model(bytearray(model_bytes))
        if self.model.num_features()!=self.encoder['width']:
            raise ValueError('Feature count mismatch')

    def encode_profiles(self, profiles):
        import numpy as np
        from scipy.sparse import csr_matrix
        e=self.encoder; data=[]; indices=[]; indptr=[0]
        for f in profiles:
            validate_profile(f)
            age=(f['Age']-e['age_mean'])/e['age_scale']
            if age!=0:indices.append(0);data.append(age)
            for k in CAT:
                idx=e['columns'][k].get(str(f[k]))
                if idx is not None:indices.append(idx);data.append(1.)
            indptr.append(len(data))
        return csr_matrix((np.array(data),np.array(indices,dtype=np.int32),np.array(indptr,dtype=np.int32)),shape=(len(profiles),e['width']))

    def predict(self, profiles):
        import numpy as np
        import xgboost as xgb
        if not profiles:return []
        y=self.model.predict(xgb.DMatrix(self.encode_profiles(profiles)))
        if len(y)!=len(profiles) or not np.isfinite(y).all():raise ValueError('Invalid model predictions')
        return [float(v) for v in np.clip(y,0,4)]

class AdoptionSpeedModel(AdoptionSpeedPredictor):
    def __init__(self, directory, expected_sha, model_archive=None, archive_sha=None):
        xgb=native_xgboost()
        d=Path(directory)
        if not expected_sha or sha(d/'manifest.json') != expected_sha:
            raise ValueError('Untrusted manifest')
        m=json.loads((d/'manifest.json').read_text())
        if m['schema']!=SCHEMA or m['features']!=list(FEATURES) or m['xgboost_version']!=xgb.__version__ or m['target']!='AdoptionSpeed':
            raise ValueError('Incompatible model manifest')
        if set(m['sha256'])!={'model.ubj','encoder.json','golden.json','demo.json'}:
            raise ValueError('Incomplete bundle')
        # A separate model archive must match the original pinned private manifest.
        # This never relaxes the demo provenance, golden or isolated database checks.
        if bool(model_archive)!=bool(archive_sha):
            raise ValueError('Both model archive path and hash required')
        private_files=set(m['sha256'])-MODEL_FILES if model_archive else set(m['sha256'])
        for name in private_files:
            if sha(d/name)!=m['sha256'][name]:raise ValueError('Bundle hash mismatch')
        if model_archive:
            super().__init__(model_archive,archive_sha)
            if (self.manifest['model_version']!=m['model_version']
                    or any(self.manifest['sha256'][k]!=m['sha256'][k] for k in MODEL_FILES)):
                raise ValueError('Model archive/private manifest mismatch')
        else:
            self._load_native((d/'encoder.json').read_bytes(),(d/'model.ubj').read_bytes())
        self.manifest=m;self.demo_digest=m['sha256']['demo.json']
        demo=json.loads((d/'demo.json').read_text())
        self.demo={r['source_id']:r for r in demo['records']}
        if demo['schema']!=SCHEMA or demo['source']!=SOURCE or len(demo['records'])!=80 or len(self.demo)!=80:raise ValueError('Invalid demo bundle')
        golden=json.loads((d/'golden.json').read_text())
        if not golden or any(abs(a-b['score'])>1e-6 for a,b in zip(self.predict([g['features'] for g in golden]),golden)):
            raise ValueError('Golden prediction mismatch')

    def public_questionnaire(self):
        return {'questionnaire_version':VERSION,'model_version':self.manifest['model_version'],'language':'zh-TW','limitations':LIMITATIONS,'items':[{'id':k,'text':v,'options':[{'value':1,'label':'否'},{'value':2,'label':'是'}]} for k,v in QUESTIONS.items()],'options':[]}

    def recommendations(self,db,answers):
        if set(answers)!=set(QUESTIONS) or any(type(v) is not int or v not in (1,2) for v in answers.values()):raise ValueError('Invalid questionnaire')
        a={k:v==2 for k,v in answers.items()};validate_answers(a)
        marker=db.execute('SELECT manifest_sha256 FROM adoption_speed_import').fetchone()
        if marker is None or marker[0]!=self.demo_digest:raise ValueError('Demo/model mismatch')
        rows=db.execute('SELECT a.id,a.name,a.is_active,a.species,a.age_months,a.breed,a.sex,a.vaccinated,a.dewormed,a.sterilized,a.health_status,p.source_id,p.features_json,p.projection_json FROM animals a JOIN adoption_speed_profiles p ON p.animal_id=a.id ORDER BY a.id').fetchall()
        if len(rows)!=80:raise ValueError('Expected 80 isolated profiles')
        candidates=[];profiles=[];valid=[];details={}
        for row in rows:
            f=validate_profile(json.loads(row['features_json']));expected=json.loads(row['projection_json'])
            original=self.demo.get(row['source_id'])
            if not original or original['features']!=f or original['projection']!=expected:raise ValueError('Demo provenance mismatch')
            current={k:row[k] for k in expected}; unchanged=current==expected and expected==project(f,expected['breed'])
            item={'animal_id':row['id'],'is_active':row['is_active']==1,'adoption_eligible':(f['Health']!=3) if unchanged else None,
                  'dewormed':row['dewormed'],'vaccinated':row['vaccinated'],'sterilized':row['sterilized'], 'health':{1:'healthy',2:'injured',3:'unknown'}[f['Health']] if unchanged else 'unknown'}
            candidates.append(item);details[row['id']]=dict(name=row['name'],breed=row['breed'],age_months=row['age_months'],species=row['species'],dewormed=row['dewormed'],vaccinated=row['vaccinated'],sterilized=row['sterilized'],health=item['health'])
            if unchanged and item['is_active'] and item['adoption_eligible']:
                profiles.append(f);valid.append(item)
        for item,score in zip(valid,self.predict(profiles)):item['predicted_adoption_speed']=score
        result=rank_candidates(candidates,a)
        rec=[dict(r,**details[r['animal_id']]) for r in result['recommendations']]
        return {'changed':False,'model_version':self.manifest['model_version'],'questionnaire_version':VERSION,'candidate_count':len(rows),'excluded_count':len(result['excluded_ids']),'needs_review_count':len(result['needs_review_ids']),'limitations':LIMITATIONS,'recommendations':rec}
