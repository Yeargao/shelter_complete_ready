"""Paired browser synthetic drag diagnostics; isolated database only, no drop/write."""
import argparse
import json
import os
import sqlite3
import statistics
from contextlib import closing
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright, expect

ORIGIN="http://127.0.0.1:8000"
METRICS=("LayoutCount","RecalcStyleCount","ScriptDuration","TaskDuration","LayoutDuration","RecalcStyleDuration")


def seed():
    path=Path(os.environ["SHELTER_DB_PATH"]).resolve()
    if path.name not in ("drag-before.sqlite3","drag-after.sqlite3") or not path.is_file():
        raise RuntimeError("Disposable drag benchmark database required")
    day=datetime.now(ZoneInfo("Asia/Taipei")).date().isoformat()
    with closing(sqlite3.connect(path,timeout=15)) as db,db:
        staff=db.execute("""INSERT INTO staff(profile_id,name,skills,available_hours,scheduled_hours,
            attending,weekly_hours,shift_start,shift_end,break_start,break_end)
            VALUES(1,'DragBenchmarkAssignee','["health:observation"]',8,0,1,40,'08:00','17:00','12:00','13:00')""").lastrowid
        db.execute("INSERT OR REPLACE INTO staff_daily_shifts VALUES (?, ?, 1,'08:00','17:00','12:00','13:00',0,8)",(staff,day))
        for i in range(13):
            name="DragBenchmarkPool" if i==12 else f"DragBenchmarkAssigned{i:02d}"
            aid=db.execute("""INSERT INTO animals(name,species,breed,age_months,sex,health_status,
                vaccinated,dewormed,sterilized,intake_date,is_active)
                VALUES(?,'dog','Mixed',12,'female','unknown','unknown','unknown','unknown',?,1)""",(name,day)).lastrowid
            db.execute("""INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,
                earliest,due,day,staff_id,start,state)
                VALUES (?,?,'健康狀態待確認','health:observation',1,1,?,?,?,?,?,'pending')""",
                (f"drag-benchmark-{i}",aid,day,day,day if i<12 else None,staff if i<12 else None,
                 32+i if i<12 else None))
    return path,day,staff


def collect(out):
    path,day,staff=seed()
    results=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for trial in range(4):
            context=browser.new_context(viewport={"width":1280,"height":900},timezone_id="Asia/Taipei",locale="zh-TW",reduced_motion="reduce")
            try:
                page=context.new_page()
                writes=[]
                page.on("request",lambda req:writes.append(req.url) if req.method in ("PATCH","POST","PUT","DELETE") and "/api/schedule/tasks/" in req.url else None)
                page.goto(ORIGIN)
                page.get_by_label("密碼").fill("01")
                page.get_by_role("button",name="登入",exact=True).click()
                expect(page.get_by_role("button",name="收容所助理")).to_be_visible(timeout=60000)
                page.goto(ORIGIN+"/resources")
                page.get_by_label("員工",exact=True).select_option(str(staff))
                page.get_by_label("日曆檢視").select_option("week")
                page.get_by_label("搜尋任務").fill("DragBenchmarkPool")
                source=page.locator(".weekly-pool button").filter(has_text="DragBenchmarkPool").filter(has_text="健康狀態待確認")
                expect(source).to_be_visible()
                column=page.locator('.weekly-column[data-date="'+day+'"]')
                card=column.locator(".weekly-event").filter(has_text="DragBenchmarkAssigned00")
                expect(card).to_be_attached()
                geometry=card.evaluate("el=>{const r=el.getBoundingClientRect();return {width:r.width,height:r.height,font:getComputedStyle(el).fontSize}}")
                session=context.new_cdp_session(page)
                session.send("Performance.enable")
                transfer=page.evaluate_handle("new DataTransfer()")
                source.dispatch_event("dragstart",{"dataTransfer":transfer})
                expect(column.locator('.weekly-slots>div[data-drop="allowed"]').first).to_be_attached()
                metrics=lambda: {x["name"]:x["value"] for x in session.send("Performance.getMetrics")["metrics"]}
                before=metrics()
                sample=column.evaluate("""async (col,dt)=>{
                    const slots=[...col.querySelectorAll('.weekly-slots>div[data-drop]')];
                    const allowed=slots.filter(x=>x.dataset.drop==='allowed');
                    const blocked=slots.filter(x=>x.dataset.drop==='blocked');
                    if(!allowed.length||!blocked.length)throw Error('Need both allowed and blocked slots');
                    const frames=[],handlers=[],longTasks=[];
                    let observer;
                    if(PerformanceObserver.supportedEntryTypes.includes('longtask')){
                        observer=new PerformanceObserver(list=>longTasks.push(...list.getEntries().map(e=>e.duration)));
                        observer.observe({type:'longtask'});
                    }
                    let prior=null;
                    const frame=()=>new Promise(resolve=>requestAnimationFrame(resolve));
                    for(let i=0;i<60;i++){
                        const group=i%2?allowed:blocked;
                        const slot=group[Math.floor(i/2)%group.length];
                        const r=slot.getBoundingClientRect();
                        const board=col.closest('.weekly-scroll').getBoundingClientRect();
                        const x=Math.max(board.left+40,Math.min(board.right-40,r.left+r.width/2));
                        const y=Math.max(board.top+40,Math.min(board.bottom-40,r.top+r.height/2));
                        const started=performance.now();
                        if(prior&&prior!==slot)prior.dispatchEvent(new DragEvent('dragleave',{bubbles:true,relatedTarget:slot,dataTransfer:dt}));
                        slot.dispatchEvent(new DragEvent('dragover',{bubbles:true,cancelable:true,dataTransfer:dt,clientX:x,clientY:y}));
                        handlers.push(performance.now()-started);
                        await frame();await frame();
                        frames.push(performance.now()-started);
                        prior=slot;
                    }
                    if(prior)prior.dispatchEvent(new DragEvent('dragleave',{bubbles:true,dataTransfer:dt}));
                    if(observer){longTasks.push(...observer.takeRecords().map(e=>e.duration));observer.disconnect();}
                    return {frames,handlers,longTasks,allowed:allowed.length,blocked:blocked.length};
                }""",transfer)
                after=metrics()
                source.dispatch_event("dragend",{"dataTransfer":transfer})
                expect(column.locator(".weekly-slots>div[data-drop]")).to_have_count(0)
                assert not writes,writes
                with closing(sqlite3.connect(path,timeout=15)) as db:
                    assert db.execute("SELECT staff_id FROM weekly_tasks WHERE task_id='drag-benchmark-12'").fetchone()==(None,)
                results.append({"trial":trial,"warmup":trial==0,"geometry":geometry,
                    "sample":sample,"metrics":{k:after.get(k,0)-before.get(k,0) for k in METRICS},"placement_writes":len(writes)})
            finally:
                context.close()
        browser.close()
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(results,indent=2),encoding="utf-8")


def compare(root):
    rows={name:json.loads((root/name/"drag-metrics.json").read_text()) for name in ("before","after")}
    result={}
    for name,runs in rows.items():
        measured=[r for r in runs if not r["warmup"]]
        assert len(measured)==3 and all(r["placement_writes"]==0 and len(r["sample"]["frames"])==60 for r in measured)
        def samples(key):return [x for r in measured for x in r["sample"][key]]
        def p95(v):return sorted(v)[int((len(v)-1)*.95)]
        frames=samples("frames")
        handlers=samples("handlers")
        result[name]={"trials":3,"events":len(frames),"frame_interval_proxy_ms_median":statistics.median(frames),
            "frame_interval_proxy_ms_p95":p95(frames),"event_handler_ms_median":statistics.median(handlers),
            "event_handler_ms_p95":p95(handlers),"long_task_count":len(samples("longTasks")),
            "metrics_median":{k:statistics.median(r["metrics"][k] for r in measured) for k in METRICS},
            "geometry":measured[0]["geometry"],"placement_writes":0,
            "target_counts":[[r["sample"]["allowed"],r["sample"]["blocked"]] for r in measured]}
    print(json.dumps(result,indent=2))
    (root/"summary.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    # V3 owner-approved weekly columns are at least 250px. The existing
    # 2px inset on each side yields a >=246px single-lane fixture card
    # (1px measurement tolerance). Keep the previous height/font invariants,
    # require no width shrinkage, and check every measured trial, not just one.
    baseline=[r for r in rows["before"] if not r["warmup"]]
    candidate=[r for r in rows["after"] if not r["warmup"]]
    for before,after in zip(baseline,candidate):
        old,new=before["geometry"],after["geometry"]
        assert abs(old["height"]-new["height"])<=1, ("height",result)
        assert old["font"]==new["font"], ("font",result)
        assert new["width"]>=max(245,old["width"]-1), ("width",result)
        assert (before["sample"]["allowed"],before["sample"]["blocked"]) == (after["sample"]["allowed"],after["sample"]["blocked"]), ("target_counts",result)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out",type=Path)
    group.add_argument("--compare",type=Path)
    args=parser.parse_args()
    collect(args.out) if args.out else compare(args.compare)
