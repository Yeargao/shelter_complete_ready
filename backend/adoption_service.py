"""Read-only, opt-in research matchmaking against an isolated demo DB."""
import json
from adoption_features import SCHEMA_VERSION,vector
from adoption_model import DogModel,CLASS_LABELS,HUMAN_FILES,read_json
from adoption_human import (validate_questionnaire,validate_profile,human_scores,classify,dog_ocean,human_ocean,cosine,TRAITS,SCORE_VERSION,COMPATIBILITY_VERSION)
LIMITATIONS=["僅研究原型，非原作者完整重現；相似度不是領養成功率。",
             "研究犬行為為過去飼主觀察資料，並非目前收容環境中的評估。",
             "仍須由專業人員確認行為、家庭環境與照護能力；不核准或拒絕領養。"]
DOG_LABELS=dict(zip(CLASS_LABELS,("精力旺盛","平靜順從","活力可訓練","焦慮可訓練","活力果斷")))
TRAIT_NAMES={"O":"開放性","C":"盡責性","E":"外向性","A":"宜人性","N":"神經質"}

class AdoptionService:
    def __init__(self,directory):
        from pathlib import Path
        directory=Path(directory);self.model=DogModel(directory);m=self.model.manifest
        if not set(HUMAN_FILES).issubset(m["sha256"]):raise ValueError("Full adoption bundle required")
        self.questionnaire=read_json(directory/"questionnaire.json")
        self.profile=read_json(directory/"human_profile.json")
        compatibility=read_json(directory/"compatibility.json")
        validate_questionnaire(self.questionnaire);validate_profile(self.profile)
        if (m["questionnaire_version"]!=self.questionnaire["version"] or m["scoring_version"]!=SCORE_VERSION
                or m["compatibility_version"]!=COMPATIBILITY_VERSION or compatibility["version"]!=COMPATIBILITY_VERSION
                or compatibility["scope"]!="experimental"):
            raise ValueError("Human/matching bundle mismatch")

    def public_questionnaire(self):
        return {"questionnaire_version":self.questionnaire["version"],"model_version":self.model.manifest["model_version"],
                "language":self.questionnaire["language"],"limitations":LIMITATIONS,
                "items":[{"id":i["id"],"text":i["text"]} for i in self.questionnaire["items"]],
                "options":[{"value":1,"label":"非常不符合"},{"value":2,"label":"不符合"},
                           {"value":3,"label":"中立"},{"value":4,"label":"符合"},{"value":5,"label":"非常符合"}]}

    def recommendations(self,db,answers):
        h=human_scores(self.questionnaire,answers);hv=human_ocean(h)
        if not any(hv.values()):raise ValueError("人格向量為零，無法計算相似度")
        rows=db.execute("""SELECT a.id,a.name,a.breed,a.age_months,a.sex,a.sterilized,
                     f.features_json,f.feature_schema_version
            FROM animals a JOIN adoption_dog_features f ON a.id=f.animal_id
            WHERE a.is_active=1 AND a.species='dog' ORDER BY a.id""").fetchall()
        valid=[];rejected=0
        for row in rows:
            try:
                f=json.loads(row["features_json"])
                if row["feature_schema_version"]!=SCHEMA_VERSION:raise ValueError("schema")
                vector(f);d=dog_ocean(f);score=cosine(hv,d)
                if score is None:raise ValueError("zero vector")
                valid.append((row,f,d,score))
            except (ValueError,TypeError,KeyError):rejected+=1
        classes=self.model.predict([r[1] for r in valid]);ranked=[]
        for (row,features,d,score),cls in zip(valid,classes):
            close=sorted(TRAITS,key=lambda t:(abs(hv[t]-d[t]),TRAITS.index(t)))[:2]
            ranked.append({"animal_id":row["id"],"name":row["name"],"breed":row["breed"],
                "age_months":row["age_months"],"sex":row["sex"],"sterilized":row["sterilized"],
                "trait_label":DOG_LABELS[CLASS_LABELS[cls]],"class_id":cls,"similarity":score,
                "reason":"在 "+"、".join(TRAIT_NAMES[t] for t in close)+" 的研究映射分數較接近。",
                "limitations":LIMITATIONS})
        ranked.sort(key=lambda row:(-row["similarity"],row["animal_id"]))
        for i,row in enumerate(ranked,1):row["rank"]=i
        return {"changed":False,"model_version":self.model.manifest["model_version"],
            "questionnaire_version":self.questionnaire["version"],"human_type":classify(h,self.profile),
            "human_scores":h,"candidate_count":len(rows),"excluded_count":rejected,
            "limitations":LIMITATIONS,"recommendations":ranked}
