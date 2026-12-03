"""HTTP routes mounted inside the existing authenticated schedule router.
The parent schedule's staff_identity and transaction/migration are reused.
Approval is intentionally routed through the existing compensation endpoint.
"""
from fastapi import HTTPException, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field
from report_notes import AmendmentNote


def mount_recovery_routes(router, legacy, staff_identity, migrate, recovery):
    import report_amendment as amendment

    class AmendmentInput(BaseModel):
        report_id: str = Field(min_length=1,max_length=64)
        proposed_result: str = Field(min_length=1,max_length=64)
        reason: str = Field(min_length=1,max_length=2000)
        proposed_note: AmendmentNote = Field(default=None,max_length=4000)
        proposed_date: str | None = Field(default=None,max_length=10)
        evidence_reference: str = Field(default='',max_length=2000)
        base_version_id: str | None = Field(default=None,min_length=1,max_length=64)
        photos: list[str] = Field(default_factory=list,max_length=4)

    class AmendmentRejection(BaseModel):
        reason: str = Field(min_length=1,max_length=2000)

    @router.get('/tasks/{task_id}/amendment-options')
    def amendment_options(task_id: str, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN')
            sid=staff_identity(db,request)
            try: return amendment.options(db,task_id,sid)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
            except ValueError as exc: raise HTTPException(409,str(exc)) from exc

    @router.get('/amendments')
    def list_amendments(request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN')
            sid=staff_identity(db,request)
            return amendment.list_requests(db,request.state.user_id,sid is None)

    @router.get('/amendment-notifications')
    def amendment_notifications(request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN')
            sid=staff_identity(db,request)
            return amendment.amendment_notices(db,request.state.user_id,sid is None)
    @router.post('/amendment-notifications/{notice_id}/read')
    def read_amendment_notification(notice_id: str, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE'); migrate(db)
            sid=staff_identity(db,request)
            try: amendment.acknowledge_amendment_notice(db,request.state.user_id,sid is None,notice_id)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
        return {'ok':True}

    @router.post('/tasks/{task_id}/amendments')
    def submit_amendment(task_id: str, body: AmendmentInput, request: Request):
        from care_photos import new_local_photo_writes
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE'); migrate(db)
            sid=staff_identity(db,request)
            try:
                with new_local_photo_writes(db,commit_on_success=bool(body.photos)) as save_photo:
                    return amendment.submit(db,task_id,request.state.user_id,sid,save_photo=save_photo,**body.model_dump())
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
            except ValueError as exc: raise HTTPException(409,str(exc)) from exc

    @router.get('/amendments/{request_id}/photos/{photo_id}')
    def amendment_photo(request_id: str, photo_id: str, request: Request):
        from care_photos import read
        with legacy.lock, legacy.connect() as db:
            sid=staff_identity(db,request)
            try: key=amendment.photo_key(db,request_id,photo_id,request.state.user_id,sid is None)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
            except ValueError as exc: raise HTTPException(404,str(exc)) from exc
        return Response(read(key),media_type='image/jpeg',headers={'Cache-Control':'private, no-store'})

    @router.post('/amendments/{request_id}/reject')
    def reject_amendment(request_id: str, body: AmendmentRejection, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE'); migrate(db)
            sid=staff_identity(db,request)
            try: return amendment.reject(db,request_id,request.state.user_id,sid is None,body.reason)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
            except ValueError as exc: raise HTTPException(409,str(exc)) from exc

    @router.post('/amendments/{request_id}/preview')
    def preview_amendment(request_id: str, request: Request):
        from datetime import datetime
        from zoneinfo import ZoneInfo
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE'); migrate(db)
            sid=staff_identity(db,request)
            try: return amendment.preview(db,request_id,request.state.user_id,sid is None,
                datetime.now(ZoneInfo('Asia/Taipei')).date().isoformat())
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
            except ValueError as exc: raise HTTPException(409,str(exc)) from exc

    class AmendmentApply(BaseModel):
        impact_version: str = Field(min_length=64,max_length=64)
        decisions: dict[str,str]
        reason: str = Field(min_length=1,max_length=2000)
        idempotency_key: str = Field(min_length=1,max_length=128)
        confirm: bool

    @router.post('/amendments/{request_id}/apply')
    def apply_amendment(request_id: str, body: AmendmentApply, request: Request):
        from datetime import datetime
        from zoneinfo import ZoneInfo
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE'); migrate(db)
            sid=staff_identity(db,request)
            try: return amendment.apply(db,request_id,request.state.user_id,sid is None,
                datetime.now(ZoneInfo('Asia/Taipei')).date().isoformat(),**body.model_dump(),catalog=legacy.TASK_CATALOG)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
            except ValueError as exc: raise HTTPException(409,str(exc)) from exc

    class CorrectionInput(BaseModel):
        mode: str = 'correction'
        reason: str = Field(min_length=1,max_length=2000)

    class CorrectionDecision(BaseModel):
        decision: str
        reason: str = Field(default='',max_length=2000)

    @router.get('/legacy-recovery/verify')
    def verify_legacy_recovery(request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN')
            sid=staff_identity(db,request)
            try: return recovery.historical_recovery.verify(db,sid is None)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc

    @router.get('/corrections')
    def list_corrections(request: Request):
        with legacy.lock, legacy.connect() as db:
            sid=staff_identity(db,request)
            return recovery.requests(db,request.state.user_id,sid is None)

    @router.post('/tasks/{task_id}/corrections')
    def submit_correction(task_id: str, body: CorrectionInput, request: Request):
        with legacy.lock, legacy.connect() as db:
            staff_identity(db,request)
        raise HTTPException(409,'舊版更正申請已停用，請使用異常回報')

    @router.post('/corrections/{request_id}/decision')
    def decide_correction(request_id: str, body: CorrectionDecision, request: Request):
        # Historical requests may be rejected or withdrawn, never approved.
        if body.decision not in ('rejected','withdrawn'):
            raise HTTPException(422,'舊版申請不得核准，請使用異常回報')
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE'); migrate(db)
            sid=staff_identity(db,request)
            try: recovery.decide(db,request_id,request.state.user_id,sid is None,body.decision,body.reason)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
            except ValueError as exc: raise HTTPException(409,str(exc)) from exc
        return {'ok':True}

    @router.get('/reversal-notifications')
    def reversal_notifications(request: Request):
        with legacy.lock, legacy.connect() as db:
            sid=staff_identity(db,request)
            try: return recovery.notifications(db,sid)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc

    @router.post('/reversal-notifications/{notification_id}/read')
    def reversal_notification_read(notification_id: str, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE'); migrate(db)
            sid=staff_identity(db,request)
            try: recovery.acknowledge(db,sid,notification_id)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
        return {'ok':True}

    class FactReviewInput(BaseModel):
        decision: str
        reason: str = Field(min_length=1,max_length=2000)
        evidence_reference: str = Field(min_length=1,max_length=2000)
        fingerprint: str = Field(min_length=64,max_length=64)
        idempotency_key: str = Field(min_length=1,max_length=128)

    @router.get('/care-facts')
    def list_care_facts(request: Request):
        with legacy.lock, legacy.connect() as db:
            sid=staff_identity(db,request)
            try: return recovery.fact_reviews(db,sid is None)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc

    @router.get('/care-facts/{fact_id}/preview')
    def preview_care_fact(fact_id: str, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN')
            sid=staff_identity(db,request)
            try: return recovery.fact_review_preview(db,fact_id,sid is None)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
            except ValueError as exc: raise HTTPException(409,str(exc)) from exc

    @router.post('/care-facts/{fact_id}/review')
    def review_care_fact(fact_id: str, body: FactReviewInput, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE'); migrate(db)
            sid=staff_identity(db,request)
            try:
                return recovery.review_fact(db,fact_id,request.state.user_id,sid is None,body.decision,
                    body.reason,body.evidence_reference,body.fingerprint,body.idempotency_key)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
            except ValueError as exc: raise HTTPException(409,str(exc)) from exc

    class ClinicalDateInput(BaseModel):
        table: str
        key: dict
        new_date: str = Field(min_length=10,max_length=10)

    class ClinicalAmendInput(ClinicalDateInput):
        reason: str = Field(min_length=1,max_length=2000)
        evidence_reference: str = Field(min_length=1,max_length=2000)
        fingerprint: str = Field(min_length=64,max_length=64)
        idempotency_key: str = Field(min_length=1,max_length=128)

    @router.get('/care-facts/{fact_id}/clinical-records')
    def clinical_records(fact_id: str, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN')
            sid=staff_identity(db,request)
            try: return recovery.clinical_record_correction.records(db,fact_id,sid is None)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
            except ValueError as exc: raise HTTPException(409,str(exc)) from exc

    @router.post('/care-facts/{fact_id}/clinical-records/preview')
    def clinical_date_preview(fact_id: str, body: ClinicalDateInput, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN')
            sid=staff_identity(db,request)
            try: return recovery.clinical_record_correction.preview(db,fact_id,sid is None,body.table,body.key,body.new_date)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
            except ValueError as exc: raise HTTPException(409,str(exc)) from exc

    @router.post('/care-facts/{fact_id}/clinical-records/amend')
    def clinical_date_amend(fact_id: str, body: ClinicalAmendInput, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE'); migrate(db)
            sid=staff_identity(db,request)
            if sid is None and db.execute("""SELECT 1 FROM weekly_report_amendments a
                JOIN weekly_care_facts f ON f.report_id=a.report_id
                WHERE f.fact_id=? AND a.status IN ('pending','awaiting_impact')""",(fact_id,)).fetchone():
                raise HTTPException(409,'已有異常回報申請，請在同一審核交易完成醫療日期更正')
            try: return recovery.clinical_record_correction.amend(db,fact_id,sid is None,request.state.user_id,body.table,body.key,body.new_date,body.reason,body.evidence_reference,body.fingerprint,body.idempotency_key,recovery)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
            except ValueError as exc: raise HTTPException(409,str(exc)) from exc

    @router.get('/animals/{animal_id}/recovery-projection')
    def verify_recovery_projection(animal_id: int, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN')
            sid=staff_identity(db,request)
            try: return recovery.recovery_projection.verify(db,animal_id,sid is None)
            except PermissionError as exc: raise HTTPException(403,str(exc)) from exc
            except ValueError as exc: raise HTTPException(409,str(exc)) from exc

    class ClinicalVoidInput(BaseModel):
        reason: str = Field(min_length=1,max_length=2000)
        evidence_reference: str = Field(min_length=1,max_length=2000)
        fingerprint: str = Field(min_length=64,max_length=64)
        idempotency_key: str = Field(min_length=1,max_length=128)

    @router.get('/care-facts/{fact_id}/clinical-void/preview')
    def clinical_void_preview(fact_id: str, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN')
            sid=staff_identity(db,request)
            try:return recovery.clinical_void.preview(db,fact_id,sid is None,recovery)
            except PermissionError as exc:raise HTTPException(403,str(exc)) from exc
            except ValueError as exc:raise HTTPException(409,str(exc)) from exc

    @router.post('/care-facts/{fact_id}/clinical-void')
    def clinical_void_apply(fact_id: str, body: ClinicalVoidInput, request: Request):
        with legacy.lock, legacy.connect() as db:
            db.execute('BEGIN IMMEDIATE');migrate(db)
            sid=staff_identity(db,request)
            if sid is None and db.execute("""SELECT 1 FROM weekly_report_amendments a
                JOIN weekly_care_facts f ON f.report_id=a.report_id
                WHERE f.fact_id=? AND a.status IN ('pending','awaiting_impact')""",(fact_id,)).fetchone():
                raise HTTPException(409,'已有異常回報申請，請在同一審核交易完成醫療作廢')
            try:return recovery.clinical_void.apply(db,fact_id,sid is None,request.state.user_id,body.reason,body.evidence_reference,body.fingerprint,body.idempotency_key,recovery)
            except PermissionError as exc:raise HTTPException(403,str(exc)) from exc
            except ValueError as exc:raise HTTPException(409,str(exc)) from exc
