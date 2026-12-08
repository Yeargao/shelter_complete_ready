"""Real isolated CLIP/XGBoost HTTP and browser acceptance; no production data."""
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime
import hashlib
from io import BytesIO
import os
from pathlib import Path
import sqlite3
import time
from zoneinfo import ZoneInfo
import httpx
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright,expect
from adoption_speed_browser import AdoptionSpeedBrowser,WIDTHS,QUESTIONS,ORIGIN

DB=Path(os.environ["SHELTER_DB_PATH"])
API="http://127.0.0.1:8001"
P="/api/animals/clip"
TODAY=datetime.now(ZoneInfo("Asia/Taipei")).date().isoformat()
assert DB.name=="adoption-only-demo-clip-e2e.sqlite3"

def sql(query,args=()):
    with closing(sqlite3.connect(DB)) as db:
        return db.execute(query,args).fetchall()

def mutate(query,args=()):
    with closing(sqlite3.connect(DB)) as db,db:
        db.execute(query,args)

def data(raw,kind="jpeg"):
    return "data:image/"+kind+";base64,"+base64.b64encode(raw).decode()

def generated(seed):
    im=Image.new("RGB",(224,224),(70,120,190))
    draw=ImageDraw.Draw(im)
    for i in range(8):
        x=(seed*19+i*31)%200;y=(seed*7+i*43)%200
        draw.rectangle((x,y,x+19,y+19),fill=(seed*17%255,i*31,20))
    out=BytesIO();im.save(out,format="PNG")
    return out.getvalue()

def login(c,pw="01"):
    r=c.post("/api/auth/login",json={"password":pw});r.raise_for_status()
    return {"Authorization":"Bearer "+r.json()["token"]}

def post(c,headers,path,body,status=200):
    r=c.post(path,headers=headers,json=body)
    assert r.status_code==status,(path,r.status_code,r.text[:400])
    return r.json()

def check(c,h,url):
    d=post(c,h,P+"/check-preview",{"photo_url":url})
    assert d["confirmation_required"] and not d["threshold_validated"]
    if d["mode"] == "sha256":
        assert d["candidates"] and all(x["exact_sha256_match"] and x["score"] is None for x in d["candidates"])
        return d
    assert d["mode"] == "clip_embedding"
    assert all(-1<=x["score"]<=1 for x in d["candidates"])
    assert d["candidates"]==sorted(d["candidates"],key=lambda x:(-x["score"],x["animal_id"]))
    return d

def animal(url,name="CLIP test new intake"):
    return dict(name=name,species="dog",breed=None,age_months=None,sex="unknown",health_status="unknown",vaccinated="unknown",sterilized="unknown",dewormed="unknown",intake_date=TODAY,photo_url=url)

def confirm(c,h,d,a,decision="new",existing=None,status=200):
    return post(c,h,P+"/confirm",dict(check_id=d["check_id"],animal=a,decision=decision,existing_id=existing,reason="Isolated CI manual review fixture"),status)

def source_snapshot():
    return sql("SELECT id,animal_id,sha256,content FROM bifor_showcase_photos ORDER BY id"),sql("SELECT * FROM bifor_showcase_source ORDER BY animal_id")

def business_snapshot():
    return sql("SELECT * FROM animals ORDER BY id"),sql("SELECT * FROM clip_photo_embeddings ORDER BY source,source_key"),source_snapshot()

def exact_result(d,aid):
    match=next(x for x in d["candidates"] if x["animal_id"]==aid)
    assert d["mode"]=="sha256" and match["score"] is None
    assert match["exact_sha256_match"] and match["photo_preview"].startswith("data:image/jpeg;base64,")
    return match

def adoption(c,h):
    start=time.monotonic()
    d=post(c,h,"/api/adoption/recommendations",{"questionnaire_version":"adoption-priority-v1","answers":dict.fromkeys(QUESTIONS,2)})
    rec=d["recommendations"];assert len(rec)==80
    assert rec==sorted(rec,key=lambda r:(-r["predicted_adoption_speed"],r["animal_id"]))
    return time.monotonic()-start

def api_tests():
    original=source_snapshot()
    pid,aid,digest,raw=original[0][0];url=data(raw)
    with httpx.Client(base_url=API,timeout=240) as c:
        h=login(c);staff=login(c,"02")
        assert c.get(P+"/status",headers=h).json()["enabled"]
        assert c.get(P+"/status",headers=staff).status_code==403
        assert c.get(P+"/original/primary/"+str(aid)).status_code==401
        assert c.get(P+"/original/primary/"+str(aid),headers=staff).status_code==403
        r=c.get(P+"/original/primary/"+str(aid),headers=h);r.raise_for_status()
        assert hashlib.sha256(r.content).hexdigest()==digest
        assert c.get("/api/animals/bifor/status",headers=h).json()["enabled"] is False
        assert c.post("/api/animals/bifor/check-preview",headers=h,json={}).status_code==404
        before=business_snapshot()
        post(c,staff,P+"/check-preview",{"photo_url":url},403)
        post(c,h,P+"/check-preview",{"photo_url":"https://127.0.0.1/internal"},422)
        post(c,h,P+"/check-preview",{"photo_url":"data:image/jpeg;base64,AAAA"},422)
        post(c,h,"/api/animals",animal(url),409)
        d=check(c,h,url);assert d["gallery_photos"]==240
        exact_result(d,aid)
        other=login(c)
        confirm(c,other,d,animal(url),"existing",aid,409)
        confirm(c,h,d,animal(data(generated(1),"png")),"existing",aid,409)
        res=confirm(c,h,d,animal(url),"existing",aid);assert res["animal_id"]==aid and not res["changed"]
        assert not confirm(c,h,d,animal(url),"existing",aid)["changed"]
        assert business_snapshot()==before
        new_raw=generated(5);new_url=data(new_raw,"png");new=animal(new_url)
        first=check(c,h,new_url);stale=check(c,h,new_url)
        mutate("CREATE TRIGGER clip_ci_rollback BEFORE INSERT ON clip_photo_embeddings WHEN NEW.source='animal' BEGIN SELECT RAISE(ABORT,'CI rollback'); END")
        try:confirm(c,h,first,new,status=503)
        finally:mutate("DROP TRIGGER clip_ci_rollback")
        assert business_snapshot()==before
        result=confirm(c,h,first,new);nid=result["animal_id"];assert result["changed"]
        assert confirm(c,h,first,new)["animal_id"]==nid
        assert not confirm(c,h,first,new)["changed"]
        confirm(c,h,stale,new,status=409)
        assert len(sql("SELECT id FROM animals"))==81
        assert sql("SELECT photo_sha256 FROM clip_photo_embeddings WHERE source='animal' AND animal_id=?",(nid,))==[(hashlib.sha256(new_raw).hexdigest(),)]
        d=check(c,h,new_url);assert d["gallery_photos"]==241;exact_result(d,nid)
        replacement_raw=generated(8);replacement=data(replacement_raw,"png")
        r=c.patch("/api/animals/"+str(nid),headers=h,json=animal(replacement));assert r.status_code==200,r.text[:400]
        assert sql("SELECT photo_sha256 FROM clip_photo_embeddings WHERE source='animal' AND animal_id=?",(nid,))==[(hashlib.sha256(replacement_raw).hexdigest(),)]
        exact_result(check(c,h,replacement),nid)
        post(c,h,"/api/animals/"+str(nid)+"/exit",{"exit_date":TODAY,"exit_reason":"other_exit"})
        exited=check(c,h,replacement);assert not exact_result(exited,nid)["is_active"]
        assert confirm(c,h,exited,animal(replacement),"readmit",nid)["animal_id"]==nid
        assert sql("SELECT is_active FROM animals WHERE id=?",(nid,))==[(1,)]
        # Existing care-report route: persisted normalized photos must be indexed
        # in the same transaction, including later amendment evidence.
        # The clean source-only seed has no employees; explicitly seed a CI-only
        # account/staff mapping rather than assuming the legacy import did so.
        if not sql("SELECT staff_id FROM weekly_staff_accounts WHERE user_id=2"):
            person=post(c,h,"/api/resources/staff",{"profile_id":1,"name":"CLIP CI staff","skills":["admin:records"],"available_hours":8,"scheduled_hours":0})
            mutate("INSERT INTO weekly_staff_accounts(user_id,staff_id) VALUES (?,?)",(2,person["id"]))
        sid=sql("SELECT staff_id FROM weekly_staff_accounts WHERE user_id=2")[0][0]
        tid="clip-ci-care-photo"
        mutate("INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,earliest,due,day,staff_id,start) VALUES (?,?,?, ?,3,1,?,?,?,?,40)",
               (tid,nid,"確認疫苗紀錄","admin:records",TODAY,TODAY,TODAY,sid))
        path="/api/schedule/tasks/"+tid
        photo=base64.b64encode(generated(13)).decode()
        review=check(c,h,data(generated(12),"png"))
        model=DB.parent/"prepared/clip.onnx"
        saved=model.with_suffix(".ci-hidden")
        old=business_snapshot()
        files_before=set((DB.parent/"uploads").glob("*"))
        model.rename(saved)
        try:
            post(c,h,P+"/check-preview",{"photo_url":data(generated(11),"png")},503)
            confirm(c,h,review,animal(data(generated(12),"png")),"new",status=503)
            post(c,staff,path+"/report",{"result":"no","note":"CI task photo","photos":[photo]},503)
            assert not sql("SELECT task_id FROM task_photos WHERE task_id=?",(tid,))
            assert not sql("SELECT task_id FROM weekly_reports WHERE task_id=?",(tid,))
            assert set((DB.parent/"uploads").glob("*"))==files_before
            assert business_snapshot()==old
            model.write_bytes(b"corrupt CI fixture")
            post(c,h,P+"/check-preview",{"photo_url":data(generated(11),"png")},503)
            assert business_snapshot()==old
        finally:
            if model.exists():model.unlink()
            saved.rename(model)
        post(c,staff,path+"/report",{"result":"no","note":"CI task photo","photos":[photo]})
        pid,key=sql("SELECT photo_id,storage_key FROM task_photos WHERE task_id=?",(tid,))[0]
        stored=(DB.parent/"uploads"/key).read_bytes()
        assert sql("SELECT photo_sha256 FROM clip_photo_embeddings WHERE source='task' AND source_key=?",(pid,))==[(hashlib.sha256(stored).hexdigest(),)]
        exact_result(check(c,h,data(stored)),nid)
        opts=c.get(path+"/amendment-options",headers=staff);opts.raise_for_status();opts=opts.json()
        proposed=next(x["code"] for x in opts["choices"] if x["code"]!="no")
        req=post(c,staff,path+"/amendments",{"report_id":opts["report_id"],"base_version_id":opts["base_version_id"],"proposed_result":proposed,"proposed_note":"CI amendment","reason":"CI photo evidence","photos":[base64.b64encode(generated(17)).decode()]})
        apid,akey,ahash=sql("SELECT photo_id,storage_key,sha256 FROM weekly_amendment_photos WHERE request_id=?",(req["request_id"],))[0]
        stored=(DB.parent/"uploads"/akey).read_bytes()
        assert hashlib.sha256(stored).hexdigest()==ahash
        assert sql("SELECT photo_sha256 FROM clip_photo_embeddings WHERE source='task' AND source_key=?",("amendment:"+apid,))==[(ahash,)]
        exact_result(check(c,h,data(stored)),nid)
        assert source_snapshot()==original
        print("T06 missing/corrupt weights fail closed; task and amendment photos indexed atomically",flush=True)
        print("T05/T06 API: RBAC, invalid/remote photo, exact query, bypass, CAS, session binding, rollback, idempotency, update, exit/readmit passed",flush=True)
        print("XGBoost 80 native recommendations seconds",adoption(c,h),flush=True)
        return aid

def browser_tests(aid):
    _,_,digest,raw=next(x for x in source_snapshot()[0] if x[1]==aid)
    assert hashlib.sha256(raw).hexdigest()==digest
    tester=AdoptionSpeedBrowser()
    with sync_playwright() as pw:
        tester.browser=pw.chromium.launch()
        try:
            for width in WIDTHS:
                page=tester.login(width);page.goto(ORIGIN+"/animals/new")
                expect(page.get_by_text("上傳照片後自動檢查相同圖片及疑似重複動物",exact=False)).to_be_visible(timeout=60000)
                page.get_by_label("名稱（必填）").fill("CLIP browser fixture")
                with page.expect_response(lambda r:r.url.endswith(P+"/check-preview") and r.request.method=="POST",timeout=180000) as response:
                    page.locator('input[type=file]').last.set_input_files({"name":"original.jpg","mimeType":"image/jpeg","buffer":raw})
                assert response.value.status==200,response.value.text()[:400]
                exact_result(response.value.json(),aid)
                dialog=page.get_by_role("dialog",name="疑似重複建檔提醒");expect(dialog).to_be_visible(timeout=60000)
                assert dialog.evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
                tester.fit(page)
                expect(dialog.get_by_text("原始照片完全相同")).to_be_visible()
                dialog.get_by_role("radio",name="沿用此編號").first.check()
                dialog.get_by_label("人工確認理由").fill("Same original photo in isolated CI")
                dialog.get_by_role("button",name="確認此選擇").click()
                if width==390:
                    with page.expect_response(lambda r:r.url.endswith(P+"/confirm") and r.request.method=="POST",timeout=180000) as result:
                        page.get_by_role("button",name="儲存動物",exact=True).click()
                    assert result.value.status==200,result.value.text()[:400]
                    assert result.value.json()["animal_id"]==aid
                    expect(page).to_have_url(ORIGIN+"/animals/"+str(aid))
                    with page.expect_download() as dl:
                        page.get_by_role("button",name="下載原始照片",exact=True).click()
                    assert hashlib.sha256(Path(dl.value.path()).read_bytes()).hexdigest()==digest
                page.context.close()
                print("CLIP automatic upload dialog viewport",width,flush=True)
        finally:
            tester.doCleanups();tester.browser.close()

def constrained():
    original=business_snapshot()
    _,aid,_,raw=source_snapshot()[0][0];url=data(raw)
    with httpx.Client(base_url=API,timeout=240) as c:
        h=login(c)
        start=time.monotonic();exact_result(check(c,h,url),aid)
        print("0.1 CPU exact photo check seconds",time.monotonic()-start,flush=True)
        print("0.1 CPU cached XGBoost ranking seconds",adoption(c,h),flush=True)
        # Exercise both *actual* uncached workers, then restore the isolated fixture.
        age = sql("SELECT age_months FROM animals WHERE id=?", (aid,))[0][0]
        mutate("UPDATE animals SET age_months=299 WHERE id=?", (aid,))
        try:
            with ThreadPoolExecutor(max_workers=2) as pool:
                vision = pool.submit(check,c,h,data(generated(29),"png"))
                scores = pool.submit(adoption,c,h)
                assert vision.result()["mode"] == "clip_embedding"
                print("0.1 CPU concurrent incremental XGBoost seconds", scores.result(),flush=True)
        finally:
            mutate("UPDATE animals SET age_months=? WHERE id=?", (age,aid))
        assert business_snapshot()==original
    print("Alternating/concurrent actual models; business records unchanged",flush=True)

def pressure():
    before=business_snapshot()
    _,aid,_,raw=source_snapshot()[0][0]
    with httpx.Client(base_url=API,timeout=60) as c:
        h=login(c)
        for path,body in ((P+"/check-preview",{"photo_url":data(raw)}),
            # Cache hits need only base reserve; use a fresh text vector to test native miss rejection.
            ("/api/adoption/browse",{"query":"a purple striped dog with tiny orange ears"}),
            ("/api/adoption/recommendations",{"questionnaire_version":"adoption-priority-v1","answers":dict.fromkeys(QUESTIONS,2)})):
            r=c.post(path,headers=h,json=body)
            assert r.status_code==503 and r.headers.get("Retry-After")=="5",(path,r.status_code,r.text[:300])
        assert business_snapshot()==before
    print("Actual memory pressure: both native models rejected safely, business snapshot unchanged",flush=True)

if __name__=="__main__":
    import sys
    if sys.argv[1:]==["--constrained"]:constrained()
    elif sys.argv[1:]==["--pressure"]:pressure()
    else:browser_tests(api_tests())
