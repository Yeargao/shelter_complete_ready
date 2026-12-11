// Presentation only: never rewrite stored breed labels, model inputs or provenance.
export function displayText(value: string): string {
 return value.replace(/（合成）|\(合成\)/g, '');
}

const names: Record<string,string> = {
 Type:'物種', Age:'年齡', Breed1:'品種', Gender:'性別',
 Vaccinated:'疫苗', Dewormed:'驅蟲', Sterilized:'絕育', Health:'健康狀態',
};
const values: Record<string,Record<number,string>> = {
 Type:{1:'狗',2:'貓'},
 Breed1:{307:'米克斯'},
 Gender:{1:'雄性',2:'雌性'},
 Vaccinated:{1:'已施打',2:'未施打',3:'未知'},
 Dewormed:{1:'已驅蟲',2:'未驅蟲',3:'未知'},
 Sterilized:{1:'已絕育',2:'未絕育',3:'未知'},
 Health:{1:'健康',2:'需傷病照護',3:'嚴重健康問題'},
};
// Decode the saved feature, not the animal's current (possibly edited) profile.
export function analysisFeatureLabel(feature:string,value:number):string {
 const name=names[feature]??feature;
 const label=feature==='Age'?value+' 個月':values[feature]?.[value]??'未知';
 return name+'：'+label;
}
