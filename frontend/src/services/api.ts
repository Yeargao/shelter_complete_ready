import type { Animal, AnimalInput } from "../types";

const base = import.meta.env.VITE_API_URL || "";

export class ApiError extends Error { constructor(message:string, public readonly status:number){super(message);this.name="ApiError";} }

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
    throw new ApiError(message,response.status);
  }
  const data=await response.json();
  if(options?.method&&['POST','PATCH','PUT','DELETE'].includes(options.method.toUpperCase())&&data?.changed!==false&&!/\/summary|\/photos|\/preview|\/answer|\/photo-analysis|\/photo-compare|\/impact-preview|\/placement-preview/.test(path))window.dispatchEvent(new Event('shelter-data-changed'));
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
export type StaffLeave = {full_day:boolean;intervals:[string,string][]};
export type WeeklyShift = Staff & {day:string;leave?:StaffLeave;assignable_hours?:number;daily_capacity_hours?:number;break_windows?:[string,string][]};
export type Week = {days:string[]; event_id:number; leave_revision?:string|null; workers:Staff[]; shifts:WeeklyShift[]; tasks:WeeklyTask[];
 schedule_status:string|null;overdue:Pick<WeeklyTask,'task_id'|'label'|'due'|'day'|'animal_name'>[]};
export type ScheduleStrategy = 'global'|'local';
export type SchedulePriorityPolicy = 'coverage_first'|'urgent_first';
export type SchedulePreviewRequest = {day:string;strategy:ScheduleStrategy;priorityPolicy:SchedulePriorityPolicy};
export type ResourceImpactDay = {staff_id:number;staff_name:string|null;day:string;capacity_quarters:number|null;occupied_quarters:number;remaining_quarters:number|null;over_capacity_quarters:number|null;completed_quarters:number;in_progress_quarters:number};
export type ResourceImpactTask = {task_id:string;animal_id:number;animal_name:string;label:string;skill:string;quarters:number;staff_id:number;staff_name:string|null;day:string;start_time:string|null;end_time:string|null;state:string;locked:boolean;fixed:boolean;rule_ids:string[]};
export type ResourceCandidate = {task_id:string;animal_id:number;animal_name:string;label:string;skill:string;quarters:number;priority:number;earliest:string;due:string|null;workers:{staff_id:number;staff_name:string;skill_qualified:boolean;max_remaining_quarters:number|null;compatible_days:string[];unknown_time_days:string[]}[]};
export type ResourceImpact = {analysis_start:string;analysis_end:string;analysis_days:string[];candidate_days:string[];scope:string;daily:ResourceImpactDay[];affected_tasks:ResourceImpactTask[];candidates:ResourceCandidate[];affected_task_count:number;over_capacity_day_count:number;checked_assignment_count:number;candidate_checks:number;solver_calls:number;elapsed_ms:number};
export type LeaveDispositionTask = Pick<WeeklyTask,'task_id'|'animal_name'|'label'|'start_time'|'end_time'>;
export type ResourceImpactPreview = {disposition_tasks?:LeaveDispositionTask[];operation:'change_staff'|'add_staff'|'change_shift'|'change_leave';preview_version:string;before_daily:ResourceImpactDay[];impact:ResourceImpact;skills_added:string[];skills_removed:string[];write_blocker:string|null;confirmation_required:boolean};
export type SchedulePlanFeedback = 'cancelled'|'stale'|'unknown';
export type ScheduleQuality = {pending_count?:number;assigned_count?:number;late_assigned_count?:number;unassigned_urgent_task_ids?:string[]};
export type ReschedulingDiagnostics = {quality?:ScheduleQuality;scope?:'global'|'local'|'global_fallback';affected_count?:number;movable_count?:number;expanded_count?:number;fallback_reason?:string|null;solver_attempts?:{scope?:string}[];preserved_backlog_task_ids?:string[]};
export type Plan = {origin?:'chat';strategy?:ScheduleStrategy;days?:string[];priority_policy?:SchedulePriorityPolicy;rescheduling?:ReschedulingDiagnostics;gui_request?:SchedulePreviewRequest;plan_id:string|null;solver_status:string;changes:{task_id:string;animal_name:string;label:string;before:Placement;after:Placement;reason:string|null;adjustment_reason:string}[]};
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
export type AnalysisStatus = 'analyzed' | 'unanalysed' | 'unavailable' | 'stale';
export type AdoptionAnalysis = {
  animal: {id:number; name:string; species:string; breed:string|null; age_months:number|null; intake_date:string};
  status: AnalysisStatus;
  photo_preview: string|null;
  score: number|null;
  base_value: number|null;
  raw_margin: number|null;
  model_output: number|null;
  model_version: string|null;
  analyzed_at: string|null;
  contributions_json: {feature:string; value:number; shap:number}[]|null;
};
export type AdoptionQuestionnaire={visual_browse?:boolean;offline_browse?:boolean;criteria_proposal_available?:boolean;data_scope?:string;questionnaire_version:string;model_version:string;language:string;limitations:string[];items:{id:string;text:string;options:{value:number;label:string}[]}[];options:{value:number;label:string}[]};
export type AdoptionCriteriaFilters={dewormed?:'yes'|'no';vaccinated?:'yes'|'no';sterilized?:'yes'|'no';health?:'healthy'|'injured';species?:'dog'|'cat'};
export type AdoptionCriteriaReview={status:'resolved'|'needs_manual'|'needs_confirmation';clauses:{text:string;canonical:string|null;locked:boolean}[];required_filters:AdoptionCriteriaFilters|null;llm_fallback_count:number;changed:false};
export type AdoptionBrowsePage={offset:number;limit:number;display_filters?:{dewormed?:'yes';vaccinated?:'yes';sterilized?:'yes';health?:'healthy'}};
export type AdoptionResult={snapshot_id?:string;page?:{offset:number;limit:number;total:number};query?:string;search_mode?:'clip_text'|'xgboost'|'offline_analysis';text_model_version?:string|null;data_scope?:string;not_applicable_count?:number;model_version:string;candidate_count:number;excluded_count:number;needs_review_count?:number;limitations:string[];recommendations:{visual_score?:number;photo_preview?:string|null;animal_id:number;rank:number;name:string;breed:string|null;age_months:number|null;age_class?:string;size_class?:string;trait_label?:string;similarity?:number;reason?:string;limitations?:string[];predicted_adoption_speed?:number|null;analysis_status?:AnalysisStatus;intake_date?:string;species?:string;dewormed?:string;vaccinated?:string;sterilized?:string;health?:string}[]};
export type BiforStatus={enabled:boolean;required:boolean;reason:string;research_only?:boolean};
export type BiforCheckInput={request_key:string;animal:AnimalInput;photos:string[];verified_single_dog:boolean;source_and_permission:string};
export type BiforCandidate={animal_id:number;image_id:number;photo_sha256:string;similarity:number;name:string;is_active:boolean;photo_preview?:string;photo_source?:string;photo_license?:string};
export type BiforCheck={check_id:string;state:'NEEDS_REVIEW';candidates:BiforCandidate[];model_version:string;changed:false;warning:string;can_confirm_active_existing?:boolean};
export type BiforConfirmInput=BiforCheckInput&{check_id:string;decision:'new'|'existing';existing_id:number|null;reason:string};
export type BiforConfirmation={animal_id:number;state:'CONFIRMED_NEW'|'CONFIRMED_EXISTING';animal:Animal;warning:string};
export type ClipCandidate={animal_id:number;name:string;description?:string;description_score?:number|null;is_active:boolean;score:number|null;exact_sha256_match:boolean;source:string;source_key:string;photo_preview:string};
export type ClipCheck={mode:'clip_embedding'|'sha256';check_id:string;model_version:string;preprocess_version:string;gallery_photos:number;gallery_animals:number;candidates:ClipCandidate[];confirmation_required:true;threshold_validated:boolean;warning:string};
export type ClipDecision='new'|'existing'|'readmit';
export const api = {
  clipStatus:()=>request<{enabled:boolean;required:boolean;model_version:string|null;reason:string}>('/api/animals/clip/status'),
  clipCheck:(photo_url:string,description="")=>request<ClipCheck>('/api/animals/clip/check-preview',{method:'POST',body:JSON.stringify({photo_url,description})}),
  clipConfirm:(body:{check_id:string;animal:AnimalInput;decision:ClipDecision;existing_id:number|null;reason:string})=>request<{animal_id:number;animal:Animal;changed:boolean}>('/api/animals/clip/confirm',{method:'POST',body:JSON.stringify(body)}),
  downloadClipPhoto:async(source:string,key:string)=>{
    const response=await fetch(base+'/api/animals/clip/original/'+encodeURIComponent(source)+'/'+encodeURIComponent(key),{headers:{Authorization:'Bearer '+(sessionStorage.getItem('shelter_token')||'')}});
    if(!response.ok)throw Error('無法取得原始照片');
    const blob=await response.blob(),url=URL.createObjectURL(blob),a=document.createElement('a');
    try{a.href=url;a.download='animal-'+key+'.'+(blob.type==='image/png'?'png':blob.type==='image/webp'?'webp':'jpg');a.click();}finally{setTimeout(()=>URL.revokeObjectURL(url),1000);}
  },
  biforStatus:()=>request<BiforStatus>('/api/animals/bifor/status'),
  biforCheck:(body:BiforCheckInput)=>request<BiforCheck>('/api/animals/bifor/check-preview',{method:'POST',body:JSON.stringify(body)}),
  biforConfirm:(body:BiforConfirmInput)=>request<BiforConfirmation>('/api/animals/bifor/confirm',{method:'POST',body:JSON.stringify(body)}),
  adoptionAnalysis:(id:string, signal?:AbortSignal)=>request<AdoptionAnalysis>('/api/adoption/analysis/'+encodeURIComponent(id),{signal}),
  adoptionBrowse:(query:string,required_filters?:AdoptionCriteriaFilters,criteria_text?:string,criteria_rewrite?:string[],page?:AdoptionBrowsePage,signal?:AbortSignal)=>request<AdoptionResult>('/api/adoption/browse',{method:'POST',body:JSON.stringify({query,required_filters,criteria_text,criteria_rewrite,page}),signal}),
  adoptionSnapshot:(query:string,signal?:AbortSignal)=>request<AdoptionResult>('/api/adoption/browse',{method:'POST',body:JSON.stringify({query,snapshot:true,page:{offset:0,limit:12}}),signal}),
  adoptionSnapshotPage:(snapshot_id:string,page:AdoptionBrowsePage,signal?:AbortSignal)=>request<AdoptionResult>('/api/adoption/browse-page',{method:'POST',body:JSON.stringify({snapshot_id,page}),signal}),
  adoptionCriteriaPreview:(body:{criteria_text:string;allow_external_proposal?:boolean})=>request<AdoptionCriteriaReview>('/api/adoption/criteria-preview',{method:'POST',body:JSON.stringify(body)}),
  adoptionQuestionnaire:()=>request<AdoptionQuestionnaire>('/api/adoption/questionnaire'),
  adoptionRecommend:(body:{questionnaire_version:string;answers:Record<string,number>})=>request<AdoptionResult>('/api/adoption/recommendations',{method:'POST',body:JSON.stringify(body)}),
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
  decideCorrection:(id:string,decision:'rejected'|'withdrawn',reason='')=>request<{ok:boolean}>(`/api/schedule/corrections/${encodeURIComponent(id)}/decision`,{method:'POST',body:JSON.stringify({decision,reason})}),
  reversalNotifications:()=>request<ReversalNotice[]>('/api/schedule/reversal-notifications'),
  readReversalNotice:(id:string)=>request<{ok:boolean}>(`/api/schedule/reversal-notifications/${encodeURIComponent(id)}/read`,{method:'POST'}),
  analyzePhoto:(photo:string,taskId?:string)=>request<PhotoObservation>(taskId?'/api/schedule/tasks/'+encodeURIComponent(taskId)+'/photo-analysis':'/api/photos/analysis',{method:'POST',body:JSON.stringify({photo})}),
  animalPhotos:(id:number)=>request<CarePhoto[]>(`/api/schedule/animals/${id}/photos`),
  compareCarePhotos:(id:number,previous_id:string,current_id:string)=>request<PhotoObservation>(`/api/schedule/animals/${id}/photo-compare`,{method:'POST',body:JSON.stringify({previous_id,current_id})}),
  auditData:(scope:'all'|'health'|'resources'='all',animalId?:number)=>request<{findings:AuditFinding[];model_groups:number;warning:string|null;checked_count:number;checked_at:string|null;initial:boolean}>('/api/ai-tools/quality?'+new URLSearchParams({scope,...(animalId===undefined?{}:{animal_id:String(animalId)})})),
  comparePhotos:(photo:string)=>request<{mode:string;warning:string|null;results:PhotoMatch[];processed:number;skipped:number;remote_skipped:number;limit:number}>('/api/ai-tools/photos',{method:'POST',body:JSON.stringify({photo})}),
  llmUsage:()=>request<LlmUsage>('/api/llm/usage'),
  taskSummary:(id:string)=>request<CareSummary>(`/api/schedule/tasks/${encodeURIComponent(id)}/summary`,{method:'POST'}),
  week:(week:string)=>request<Week>(`/api/schedule/week?week=${week}&rolling=true`),
  previewWeek:(week:string,options:{strategy?:ScheduleStrategy;priorityPolicy?:SchedulePriorityPolicy;background?:boolean}={})=>request<Plan>('/api/schedule/preview?'+new URLSearchParams({week,rolling:'true',strategy:options.strategy??'global',priority_policy:options.priorityPolicy??'coverage_first'}),{method:'POST',...(options.background?{headers:{'X-Shelter-Background':'login-schedule'}}:{})}),
  initialPreview:()=>request<{initial_status:'completed'}|{initial_status:'ready';plan:{plan_id:string;solver_status:string;change_count:number}}>('/api/schedule/initial-preview',{method:'POST'}),
  initialApply:(id:string)=>request<{ok:boolean;changed:boolean}>('/api/schedule/initial-apply/'+encodeURIComponent(id),{method:'POST'}),
  applyWeek:(id:string)=>request<object>(`/api/schedule/apply/${id}`,{method:'POST'}),
  cancelChatPreview:(id:string)=>request<{ok:boolean;status:'cancelled'|'no_op'}>(`/api/schedule/cancel-preview/${encodeURIComponent(id)}`,{method:'POST'}),
  previewPlacement:(id:string,body:{staff_id:number|null;day?:string;start_time?:string;locked?:boolean})=>request<{preview_version:string;blockers:{reason:string}[];application_available:boolean}>(`/api/schedule/tasks/${encodeURIComponent(id)}/placement-preview`,{method:'POST',body:JSON.stringify(body)}),
  place:(id:string,body:{staff_id:number|null;day?:string;start_time?:string;locked?:boolean;expected_preview?:string})=>request<object>(`/api/schedule/tasks/${encodeURIComponent(id)}/placement`,{method:'PATCH',body:JSON.stringify(body)}),
  createWeeklyTask:(body:object)=>request<object>('/api/schedule/tasks',{method:'POST',body:JSON.stringify(body)}),
  resourceImpact:(scope:{staffId?:number;day?:string}={})=>request<ResourceImpact>('/api/schedule/resource-impact?'+new URLSearchParams({...(scope.staffId===undefined?{}:{staff_id:String(scope.staffId)}),...(scope.day?{day:scope.day}:{})})),
  previewStaffImpact:(staff:Staff)=>request<ResourceImpactPreview>(staff.id?'/api/schedule/staff/'+staff.id+'/impact-preview':'/api/schedule/staff/impact-preview',{method:'POST',body:JSON.stringify(staff)}),
  previewLeaveImpact:(id:number,day:string,leave:StaffLeave)=>request<ResourceImpactPreview>(`/api/schedule/leave/${id}/${day}/impact-preview`,{method:'POST',body:JSON.stringify(leave)}),
  saveLeave:(id:number,day:string,leave:StaffLeave,version:string,disposition?:'pool'|'auto')=>request<{ok:boolean;changed:boolean}>(`/api/schedule/leave/${id}/${day}`,{method:'PUT',body:JSON.stringify({...leave,expected_preview:version,disposition})}),
  saveLeaveFromRevision:(id:number,day:string,leave:StaffLeave,revision:string)=>request<{ok:boolean;changed:boolean}>(`/api/schedule/leave/${id}/${day}`,{method:'PUT',body:JSON.stringify({...leave,expected_revision:revision})}),
  previewShiftImpact:(s:WeeklyShift)=>request<ResourceImpactPreview>(`/api/schedule/shifts/${s.id}/${s.day}/impact-preview`,{method:'POST',body:JSON.stringify(s)}),
  saveShift:(s:WeeklyShift,expectedPreview?:string)=>request<object>(`/api/schedule/shifts/${s.id}/${s.day}`,{method:'PUT',body:JSON.stringify({...s,...(expectedPreview?{expected_preview:expectedPreview}:{})})}),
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
  healthTasks:()=>request<Task[]>("/api/schedule/health-tasks"),
  tasks:()=>request<Task[]>("/api/tasks"),
  updateStaff:(id:number,body:Omit<Staff,"id">,expectedPreview?:string)=>request<Staff>(`/api/resources/staff/${id}`+(expectedPreview?'?expected_preview='+encodeURIComponent(expectedPreview):''),{method:"PUT",body:JSON.stringify(body)}),
  addStaff:(body:Omit<Staff,"id">,expectedPreview:string)=>request<Staff>('/api/resources/staff?expected_preview='+encodeURIComponent(expectedPreview),{method:"POST",body:JSON.stringify(body)}),
  animalPage:(filters:{q:string;species:string;health:string;stay:string;sort:string;task:string;skip:string;page_size:string},signal?:AbortSignal)=>request<{items:(Pick<Animal,'id'|'name'|'species'|'breed'|'age_months'|'health_status'|'vaccinated'|'sterilized'|'dewormed'|'intake_date'|'stay_days'|'photo_url'>&{photo_preview_unavailable:boolean})[];total:number;offset:number;limit:number}>('/api/animals/page?'+new URLSearchParams(filters),{signal}),
  animals: (q = "", species = "", dataset = "user", skip = 0, limit = 50) => request<Animal[]>(`/api/animals?q=${encodeURIComponent(q)}&species=${encodeURIComponent(species)}&dataset=${encodeURIComponent(dataset)}&skip=${skip}&limit=${limit}`),
  animal: (id: number) => request<Animal>(`/api/animals/${id}`),
  create: (animal: AnimalInput) => request<Animal>("/api/animals", { method: "POST", body: JSON.stringify(animal) }),
  update: (id: number, animal: Partial<AnimalInput>) => request<Animal>(`/api/animals/${id}`, { method: "PATCH", body: JSON.stringify(animal) }),
  resourceOverview: () => request<{date:string;current_count:number;capacity:number;remaining_capacity:number;daily_food_kg:number;daily_care_hours:number;available_hours:number;pending_tasks:number;urgent_tasks:number;open_issues:number;schedule_status:string}>('/api/schedule/overview'),
  exitAnimal: ({id,exit_date,exit_reason}:{id:number;exit_date:string;exit_reason:string}) => request<{ exited: boolean }>(`/api/animals/${id}/exit`, { method: "POST", body:JSON.stringify({exit_date,exit_reason}) }),
  exitedAnimals: (q = "") => request<Animal[]>(`/api/animals/exited?q=${encodeURIComponent(q)}`),
  readmitAnimal: ({id,intake_date}:{id:number;intake_date:string}) => request<Animal>(`/api/animals/${id}/readmit`, { method: "POST", body:JSON.stringify({intake_date}) }),
};
