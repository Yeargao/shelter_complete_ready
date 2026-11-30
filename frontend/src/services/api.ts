import type { Animal, AnimalInput, ModuleResult } from "../types";

const base = import.meta.env.VITE_API_URL || "";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(base + path, {
    ...options,
    headers: { "Content-Type": "application/json", ...(sessionStorage.getItem("shelter_token") ? { Authorization: `Bearer ${sessionStorage.getItem("shelter_token")}` } : {}), ...options?.headers },
  });
  if (!response.ok) {
    let message = `請求失敗（${response.status}）`;
    try {
      const body = await response.json();
      message = body.detail ? (typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail)) : body.error?.message || message;
    } catch {
      message = `請求失敗（${response.status}）`;
    }
    throw new Error(message);
  }
  const data=await response.json();
  if(options?.method&&['POST','PATCH','PUT','DELETE'].includes(options.method.toUpperCase())&&!/\/summary|\/photos|\/preview|\/answer|\/photo-analysis|\/photo-compare/.test(path))window.dispatchEvent(new Event('shelter-data-changed'));
  return data;
}

export type ShelterProfile = {
  id: number;
  shelter_id: string;
  name: string;
  capacity: number;
  budget: number;
  staff_hours: number;
  food_rate: number;
  care_minutes: number;
  unit_cost: number;
  food_stock_kg: number;
};

export type Staff = {id:number;profile_id:number;name:string;skills:string[];available_hours:number;scheduled_hours:number;attending:boolean;weekly_hours:number;shift_start:string;shift_end:string;break_start:string|null;break_end:string|null};
export type Task = {id:string;animal_id:number;animal_name:string;category:string;skill:string;label:string;hours:number;serious:boolean;state:"pending"|"done"|"removed";due_date?:string|null;priority?:number;source?:string;is_new?:boolean;completed_at?:string|null;result?:string|null;note?:string|null};
export type CareSummary = {
 animal_summary:string; known_issues:string[]; observations:string[]; unconfirmed:string[];
 mode:'llm'|'cache'|'rule_based'; fallback_reason:string|null; source_record_ids:string[];
};
export type ChatAnswer = {answer:string;source:'db'|'rules'|'gemini';sources:string[];
 context:string|null;fallback_reason:string|null;queried_at:string};
export type LlmUsage = {day:string;local_daily_budget:number;used:number;successes:number;failures:number;
 chat_requests:number;chat_interactions:number;summary_requests:number;cache_hit_rate:number|null;rule_answers:number;
 connection:string;cooling:boolean;last_error:string|null};
export type WeeklyTask = {
 task_id:string; animal_id:number; animal_name:string; label:string; priority:number; hours:number;
 earliest:string; due:string|null; day:string|null; staff_id:number|null; start_time:string|null; recurring:number; skill:string;
 end_time:string|null; state:string; locked:number; reason:string|null; note:string|null;
 species:string; breed:string|null; age_months:number|null; health_status:string; photo_url:string|null;
 is_active:number; intake_date?:string|null; is_new?:boolean; is_derived?:boolean; display_priority?:number; photos:string[]; issue:{resolved_at:string|null}|null; report:{result:string;note:string;reported_at:string}|null;
 summary?:CareSummary;
 care_revision?:number;
 withdrawal?:{allowed:boolean;reason:string|null;requires_review:boolean;can_correct:boolean;can_request?:boolean;report_id?:string|null;cancel_count?:number;retain_count?:number};
};
export type Placement = [number|null,string|null,number|null];
export type WeeklyShift = Staff & {day:string;assignable_hours?:number;daily_capacity_hours?:number;break_windows?:[string,string][]};
export type Week = {days:string[]; event_id:number; workers:Staff[]; shifts:WeeklyShift[]; tasks:WeeklyTask[];
 schedule_status:string|null;overdue:Pick<WeeklyTask,'task_id'|'label'|'due'|'day'|'animal_name'>[]};
export type Plan = {plan_id:string|null;solver_status:string;changes:{task_id:string;animal_name:string;label:string;before:Placement;after:Placement;reason:string|null;adjustment_reason:string}[]};
export type AuditFinding={animal_id:number;name:string;kind:string;detail:string;source:string};
export type PhotoMatch={animal_id:number;name:string;is_active:number;source:string;task_id:string|null;photo_id:string|null;score:number};
export type PhotoObservation={species:'dog'|'cat'|'other'|'unknown';breed:string;coat_color:string;visible_features:string[];observation:string;image_quality:'clear'|'limited'|'unusable'};
export type CarePhoto={photo_id:string;task_id:string;staff_id:number;uploaded_at:string;label:string;note:string;result:string};
export type CorrectionRequest={request_id:string;report_id:string;task_id:string;label?:string;animal_id?:number;applicant_id:number;mode:'completion'|'correction';reason:string;status:string;decision_reason?:string|null};
export type AmendmentOptions={report_id:string;task_id:string;label:string;display_label:string;original_result:string;original_note:string;submission_result:string;submission_note:string;effective_date:string|null;base_version_id:string|null;choices:{code:string;title:string;compatibility_only:boolean}[]};
export type AmendmentRequest={request_id:string;task_id:string;label?:string;animal_id:number;animal_name?:string;staff_name?:string;applicant_id:number;reported_at?:string;original_result:string;proposed_result:string;original_note:string;proposed_note:string|null;proposed_date:string|null;reason:string;evidence_reference:string;status:string;review_reason:string|null;photo_ids:string[]};
export type AmendmentInput={report_id:string;base_version_id:string|null;proposed_result:string;proposed_note:string;proposed_date:string|null;reason:string;evidence_reference:string;photos?:string[]};
export type AmendmentPreview={request:AmendmentRequest;impact_version:string;impact:{old_rule_target:string|null;new_rule_target:string|null;tasks:{task_id:string;label:string;state:string;review_action:string;allowed_decisions:string[]}[];target_plan:{label:string;earliest:string;allowed_decisions:string[];satisfied_by?:{task_id:string;report_id:string;reported_at:string}|null}|null;clinical_plan:{kind?:'verified_insert';before:Record<string,unknown>|null;after:Record<string,unknown>;schedule_changes:unknown[]}|null;clinical_void_plan:{records:{table:string;key:Record<string,unknown>;record:Record<string,unknown>}[];cancellations:{task:{task_id:string;label:string}}[]}|null;field_plan:{field:string;old_projection:string;projected:string}|null;existing_target_candidates:{task_id:string;label:string;state:string}[];blockers:string[];application_available:boolean;application_blocker:string|null}};
export type AmendmentNotice={notice_id:string;request_id:string;kind:string;created_at:string;read_at:string|null;urgent:boolean;status:string;label:string|null;animal_name:string|null;message:string};
export type ReversalNotice={notification_id:string;task_id:string;kind:string;payload:string;created_at:string};
export type FactReviewItem={fact_id:string;report_id:string;animal_id:number;kind:string;status:string;task_id:string};
export type FactReviewPreview={fact_id:string;fingerprint:string;allowed:string[];status:string;blocked_reason:string|null;payload:unknown;impact:{tasks:{task_id:string;label:string;state:string}[]}};
export type ClinicalRecord={table:'vaccination_records'|'deworming_events';key:Record<string,string|number>;record:Record<string,unknown>|null;matches:boolean;verified:boolean};
export type ClinicalDateInput={table:ClinicalRecord['table'];key:ClinicalRecord['key'];new_date:string};
export type ClinicalDatePreview={fingerprint:string;before:Record<string,unknown>;after:Record<string,unknown>;blockers:string[];schedule_changes:{before:Record<string,unknown>;after:Record<string,unknown>}[]};
export type ClinicalVoidPreview={fingerprint:string;blockers:string[];records:ClinicalRecord[];clinical_changes:Record<string,unknown>;cancellations:{task:{task_id:string;label:string;staff_id:number|null;quarters:number}}[];preserved_independent_doses:{key:Record<string,unknown>;record:Record<string,unknown>}[]};
export type CareGuide={groups:{group:string;nodes:{id:string;label:string;priority:number|null}[];edges:{source:string;result:string;title:string;target:string;condition:string|null}[]}[];capabilities:{name:string;roles:string[];writes:boolean;confirmation:boolean}[]};
export const api = {
  careGuide:()=>request<CareGuide>('/api/agent/care-guide'),
  clinicalVoidPreview:(id:string)=>request<ClinicalVoidPreview>(`/api/schedule/care-facts/${encodeURIComponent(id)}/clinical-void/preview`),
  voidClinicalRecord:(id:string,body:{reason:string;evidence_reference:string;fingerprint:string;idempotency_key:string})=>request<{ok:boolean;status:string;task_remains_completed:boolean}>(`/api/schedule/care-facts/${encodeURIComponent(id)}/clinical-void`,{method:'POST',body:JSON.stringify(body)}),
  clinicalRecords:(id:string)=>request<ClinicalRecord[]>(`/api/schedule/care-facts/${encodeURIComponent(id)}/clinical-records`),
  clinicalDatePreview:(id:string,body:ClinicalDateInput)=>request<ClinicalDatePreview>(`/api/schedule/care-facts/${encodeURIComponent(id)}/clinical-records/preview`,{method:'POST',body:JSON.stringify(body)}),
  amendClinicalDate:(id:string,body:ClinicalDateInput&{reason:string;evidence_reference:string;fingerprint:string;idempotency_key:string})=>request<{ok:boolean;amendment_id:string}>(`/api/schedule/care-facts/${encodeURIComponent(id)}/clinical-records/amend`,{method:'POST',body:JSON.stringify(body)}),
  careFacts:()=>request<FactReviewItem[]>('/api/schedule/care-facts'),
  careFactPreview:(id:string)=>request<FactReviewPreview>(`/api/schedule/care-facts/${encodeURIComponent(id)}/preview`),
  reviewCareFact:(id:string,body:{decision:string;reason:string;evidence_reference:string;fingerprint:string;idempotency_key:string})=>request<{ok:boolean;status:string}>(`/api/schedule/care-facts/${encodeURIComponent(id)}/review`,{method:'POST',body:JSON.stringify(body)}),
  amendmentOptions:(id:string)=>request<AmendmentOptions>(`/api/schedule/tasks/${encodeURIComponent(id)}/amendment-options`),
  submitAmendment:(id:string,body:AmendmentInput)=>request<AmendmentRequest>(`/api/schedule/tasks/${encodeURIComponent(id)}/amendments`,{method:'POST',body:JSON.stringify(body)}),
  amendments:()=>request<AmendmentRequest[]>('/api/schedule/amendments'),
  amendmentNotifications:()=>request<AmendmentNotice[]>('/api/schedule/amendment-notifications'),
  readAmendmentNotice:(id:string)=>request<{ok:boolean}>('/api/schedule/amendment-notifications/'+encodeURIComponent(id)+'/read',{method:'POST'}),
  async amendmentPhoto(id:string,photo:string) {
    const response=await fetch(base+'/api/schedule/amendments/'+encodeURIComponent(id)+'/photos/'+encodeURIComponent(photo),{headers:{Authorization:'Bearer '+sessionStorage.getItem('shelter_token')}});
    if(!response.ok)throw Error('無法讀取異常回報照片');
    return response.blob();
  },
  previewAmendment:(id:string)=>request<AmendmentPreview>(`/api/schedule/amendments/${encodeURIComponent(id)}/preview`,{method:'POST'}),
  rejectAmendment:(id:string,reason:string)=>request<AmendmentRequest>(`/api/schedule/amendments/${encodeURIComponent(id)}/reject`,{method:'POST',body:JSON.stringify({reason})}),
  applyAmendment:(id:string,body:{impact_version:string;decisions:Record<string,string>;reason:string;idempotency_key:string;confirm:boolean})=>request<AmendmentRequest>(`/api/schedule/amendments/${encodeURIComponent(id)}/apply`,{method:'POST',body:JSON.stringify(body)}),
  corrections:()=>request<CorrectionRequest[]>('/api/schedule/corrections'),
  requestCorrection:(id:string,mode:'completion'|'correction',reason:string)=>request<CorrectionRequest>(`/api/schedule/tasks/${encodeURIComponent(id)}/corrections`,{method:'POST',body:JSON.stringify({mode,reason})}),
  decideCorrection:(id:string,decision:'rejected'|'withdrawn',reason='')=>request<{ok:boolean}>(`/api/schedule/corrections/${encodeURIComponent(id)}/decision`,{method:'POST',body:JSON.stringify({decision,reason})}),
  reversalNotifications:()=>request<ReversalNotice[]>('/api/schedule/reversal-notifications'),
  readReversalNotice:(id:string)=>request<{ok:boolean}>(`/api/schedule/reversal-notifications/${encodeURIComponent(id)}/read`,{method:'POST'}),
  analyzePhoto:(photo:string,taskId?:string)=>request<PhotoObservation>(taskId?'/api/schedule/tasks/'+encodeURIComponent(taskId)+'/photo-analysis':'/api/photos/analysis',{method:'POST',body:JSON.stringify({photo})}),
  animalPhotos:(id:number)=>request<CarePhoto[]>(`/api/schedule/animals/${id}/photos`),
  compareCarePhotos:(id:number,previous_id:string,current_id:string)=>request<PhotoObservation>(`/api/schedule/animals/${id}/photo-compare`,{method:'POST',body:JSON.stringify({previous_id,current_id})}),
  auditData:(scope:'all'|'health'|'resources'='all',animalId?:number)=>request<{findings:AuditFinding[];model_groups:number;warning:string|null;checked_count:number;checked_at:string|null;initial:boolean}>('/api/ai-tools/quality?'+new URLSearchParams({scope,...(animalId===undefined?{}:{animal_id:String(animalId)})})),
  comparePhotos:(photo:string)=>request<{mode:string;warning:string|null;results:PhotoMatch[];processed:number;skipped:number;remote_skipped:number;limit:number}>('/api/ai-tools/photos',{method:'POST',body:JSON.stringify({photo})}),
  withdrawPreview:(id:string,mode:'completion'|'correction')=>{
    let hint:{task_id:string;mode:string;preview_id:string}|null=null;
    try{hint=JSON.parse(sessionStorage.getItem('shelter-chat-reversal')||'null')}catch{}
    const matched=hint?.task_id===id&&hint?.mode===mode;
    if(matched)sessionStorage.removeItem('shelter-chat-reversal');
    return request<{preview_id:string;blocked:string|null;policy:{allowed:boolean;requires_review:boolean;reason:string|null};children:{label:string;action:string;reason:string;released_quarters:number}[];clinical_changes:Record<string,unknown>}>(`/api/schedule/tasks/${encodeURIComponent(id)}/withdraw-preview?mode=${mode}${matched?'&preview_id='+encodeURIComponent(hint!.preview_id):''}`);
  },
  withdrawReport:(id:string,body:{mode:'completion'|'correction';reason?:string;acknowledge_downstream?:boolean;preview_id:string;correction_request_id?:string;idempotency_key?:string})=>request<{ok:boolean;preserved:string[]}>(`/api/schedule/tasks/${encodeURIComponent(id)}/withdraw-report`,{method:'POST',body:JSON.stringify(body)}),
  chat:(question:string,context:string|null,signal:AbortSignal)=>request<ChatAnswer>('/api/chat',
    {method:'POST',body:JSON.stringify({question,context}),signal}),
  llmUsage:()=>request<LlmUsage>('/api/llm/usage'),
  taskSummary:(id:string)=>request<CareSummary>(`/api/schedule/tasks/${encodeURIComponent(id)}/summary`,{method:'POST'}),
  week:(week:string)=>request<Week>(`/api/schedule/week?week=${week}&rolling=true`),
  previewWeek:(week:string)=>request<Plan>(`/api/schedule/preview?week=${week}&rolling=true`,{method:'POST'}),
  applyWeek:(id:string)=>request<object>(`/api/schedule/apply/${id}`,{method:'POST'}),
  place:(id:string,body:{staff_id:number|null;day?:string;start_time?:string;locked?:boolean})=>request<object>(`/api/schedule/tasks/${encodeURIComponent(id)}/placement`,{method:'PATCH',body:JSON.stringify(body)}),
  createWeeklyTask:(body:object)=>request<object>('/api/schedule/tasks',{method:'POST',body:JSON.stringify(body)}),
  saveShift:(s:WeeklyShift)=>request<object>(`/api/schedule/shifts/${s.id}/${s.day}`,{method:'PUT',body:JSON.stringify(s)}),
  resolveIssue:(id:string)=>request<object>('/api/schedule/tasks/'+encodeURIComponent(id)+'/resolve',{method:'POST'}),
  reopenIssue:(id:string)=>request<object>('/api/schedule/tasks/'+encodeURIComponent(id)+'/reopen-issue',{method:'POST'}),
  taskEvent:(id:string,body:object)=>request<object>('/api/schedule/tasks/'+encodeURIComponent(id)+'/event',{method:'POST',body:JSON.stringify(body)}),
  async taskPhoto(id:string,photo:string) {
   const response=await fetch(base+'/api/schedule/tasks/'+encodeURIComponent(id)+'/photos/'+encodeURIComponent(photo),{headers:{Authorization:'Bearer '+sessionStorage.getItem('shelter_token')}});
   if(!response.ok)throw Error('無法讀取回報照片');
   return response.blob();
  },
  reportWeekly:(id:string,body:object,onUpload?: (percent:number)=>void)=>{
   const path=`/api/schedule/tasks/${encodeURIComponent(id)}/report`;
   if(!onUpload)return request<object>(path,{method:'POST',body:JSON.stringify(body)});
   return new Promise<object>((resolve,reject)=>{
    const xhr=new XMLHttpRequest();
    xhr.open('POST',base+path);
    xhr.timeout=60000;
    xhr.responseType='json';
    xhr.setRequestHeader('Content-Type','application/json');
    const token=sessionStorage.getItem('shelter_token');
    if(token)xhr.setRequestHeader('Authorization',`Bearer ${token}`);
    xhr.upload.onprogress=event=>{if(event.lengthComputable)onUpload(Math.round(event.loaded/event.total*100));};
    xhr.onerror=()=>reject(Error('照片上傳連線失敗'));
    xhr.ontimeout=()=>reject(Error('照片上傳逾時，請確認任務狀態後重試'));
    xhr.onload=()=>{
     if(xhr.status>=200&&xhr.status<300&&xhr.response?.ok)resolve(xhr.response);
     else reject(Error(typeof xhr.response?.detail==='string'?xhr.response.detail:`回報失敗（HTTP ${xhr.status}）`));
    };
    xhr.send(JSON.stringify(body));
   });
  },
  animalNeeds:()=>request<Array<{id:number;name:string;species:string;food_grams_per_day:number|null;routine_care_hours_per_day:number|null;resource_source?:string}>>('/api/resources/animal-needs'),
  batchReassign:(task_ids:string[],staff_id:number)=>request<{results:object[];count:number}>('/api/staff/assignments/batch',{method:'POST',body:JSON.stringify({task_ids,staff_id})}),
  reassign:(task_id:string,staff_id:number)=>request<object>(`/api/staff/assignments/${encodeURIComponent(task_id)}`,{method:'PATCH',body:JSON.stringify({staff_id})}),
  staffAssignments:()=>request<{assignments:Array<{task_id:string;animal_id:number;animal_name:string;staff_id:number|null;staff_name:string|null;category:string;label:string;date:string|null;hours:number;state:string;start_time?:string|null;end_time?:string|null;result?:string|null;resolved?:string|null;note?:string|null;administered_date?:string|null}>;planning_start:string;reset_mode?:boolean;note:string}>("/api/staff/assignments"),
  healthTasks:()=>request<Task[]>("/api/schedule/health-tasks"),
  tasks:()=>request<Task[]>("/api/tasks"),
  setTask:(body:{animal_id:number;label:string;state:"pending"|"done"|"removed";result?:"healthy"|"sick"|"injured"|"yes"|"no";resolved?:"yes"|"no";note?:string;administered_date?:string;edit_report?:boolean})=>request<object>("/api/tasks",{method:"PUT",body:JSON.stringify(body)}),
  staff:(profile_id:number)=>request<Staff[]>(`/api/resources/staff?profile_id=${profile_id}`),
  createStaff:(body:Omit<Staff,"id">)=>request<Staff>("/api/resources/staff",{method:"POST",body:JSON.stringify(body)}),
  updateStaff:(id:number,body:Omit<Staff,"id">)=>request<Staff>(`/api/resources/staff/${id}`,{method:"PUT",body:JSON.stringify(body)}),
  deleteStaff:(id:number)=>request<{deleted:boolean}>(`/api/resources/staff/${id}`,{method:"DELETE"}),
  animals: (q = "", species = "", dataset = "user", skip = 0, limit = 50) => request<Animal[]>(`/api/animals?q=${encodeURIComponent(q)}&species=${encodeURIComponent(species)}&dataset=${encodeURIComponent(dataset)}&skip=${skip}&limit=${limit}`),
  summary: () => request<Record<string, unknown>>("/api/stats/summary"),
  evaluation: () => request<Record<string, unknown>>("/api/model/evaluation"),
  stage2Evaluation: () => request<any>("/api/stage2/evaluation?days=30"),
  animal: (id: number) => request<Animal>(`/api/animals/${id}`),
  create: (animal: AnimalInput) => request<Animal>("/api/animals", { method: "POST", body: JSON.stringify(animal) }),
  update: (id: number, animal: Partial<AnimalInput>) => request<Animal>(`/api/animals/${id}`, { method: "PATCH", body: JSON.stringify(animal) }),
  adoption: (id: number) => request<ModuleResult>(`/api/adoption/predict?animal_id=${id}`, { method: "POST" }),
  health: (id: number) => request<ModuleResult>(`/api/health/assess?animal_id=${id}`, { method: "POST" }),
  resourceOverview: () => request<{date:string;current_count:number;capacity:number;remaining_capacity:number;daily_food_kg:number;daily_care_hours:number;available_hours:number;pending_tasks:number;urgent_tasks:number;open_issues:number;schedule_status:string}>('/api/schedule/overview'),
  profiles: () => request<ShelterProfile[]>("/api/resources/profiles"),
  createProfile: (body: Omit<ShelterProfile, "id" | "shelter_id">) => request<ShelterProfile>("/api/resources/profiles", { method: "POST", body: JSON.stringify(body) }),
  updateProfile: (id: number, body: Omit<ShelterProfile, "id" | "shelter_id">) => request<ShelterProfile>(`/api/resources/profiles/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
  deleteProfile: (id: number) => request<{ deleted: boolean }>(`/api/resources/profiles/${id}`, { method: "DELETE" }),
  exitAnimal: ({id,exit_date,exit_reason}:{id:number;exit_date:string;exit_reason:string}) => request<{ exited: boolean }>(`/api/animals/${id}/exit`, { method: "POST", body:JSON.stringify({exit_date,exit_reason}) }),
  exitedAnimals: (q = "") => request<Animal[]>(`/api/animals/exited?q=${encodeURIComponent(q)}`),
  readmitAnimal: ({id,intake_date}:{id:number;intake_date:string}) => request<Animal>(`/api/animals/${id}/readmit`, { method: "POST", body:JSON.stringify({intake_date}) }),
  animalStays: (id: number) => request<Array<{intake_date:string;exit_date:string|null;exit_reason:string|null}>>(`/api/animals/${id}/stays`),
  resetTasksPending: () => request<{reset:boolean;tasks_reset:number;derived_tasks_cleared:number}>("/api/tasks/reset-pending", { method: "POST" }),
  healthBatch: () => request<Array<Record<string, unknown>>>("/api/health/batch"),
  demoSnapshot: () => request<Record<string, unknown>>("/api/demo/snapshot"),
  demoResetA: () => request<{mode:string;backup:string;message:string}>("/api/demo/reset/A",{method:"POST",body:JSON.stringify({mode:"A",confirm:"RESET_TASKS"})}),
};
