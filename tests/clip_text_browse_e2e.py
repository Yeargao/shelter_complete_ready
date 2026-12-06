"""Actual isolated native CLIP text-image search and filter acceptance.
Preserve original dataset, eligibility and legacy questionnaire API parity.
"""
from concurrent.futures import ThreadPoolExecutor
import itertools
import math
import time
import httpx
from playwright.sync_api import sync_playwright,expect
from clip_dual_model_e2e import API,DB,P,ORIGIN,WIDTHS,QUESTIONS,login,post,business_snapshot,source_snapshot,sql,AdoptionSpeedBrowser,check,exact_result,data

B="/api/adoption/browse"
FILTERS=(("dewormed","驅蟲已完成","yes"),("vaccinated","疫苗已接種","yes"),
         ("sterilized","已絕育","yes"),("health","健康（不需傷病照護）","healthy"))

def rows(c,h,q=""):
    result=post(c,h,B,{"query":q})
    assert result["changed"] is False
    assert result["search_mode"]==("clip_text" if q else "xgboost")
    result_rows=result["recommendations"]
    assert len({r["animal_id"] for r in result_rows})==len(result_rows)
    assert [r["rank"] for r in result_rows]==list(range(1,len(result_rows)+1))
    assert all(r["photo_preview"].startswith("data:image/jpeg;base64,") for r in result_rows)
    if q:
        assert result["text_model_version"].startswith("clip-text-int8:")
        assert all(math.isfinite(r["visual_score"]) and -1<=r["visual_score"]<=1 for r in result_rows)
        assert result_rows==sorted(result_rows,key=lambda r:(-r["visual_score"],-r["predicted_adoption_speed"],r["animal_id"]))
    else:
        assert all("visual_score" not in r for r in result_rows)
        assert result_rows==sorted(result_rows,key=lambda r:(-r["predicted_adoption_speed"],r["animal_id"]))
    return result

def scores(result):return {r["animal_id"]:r["visual_score"] for r in result["recommendations"]}

def diagnose_chinese_fixture(query):
    """On failure, inspect only the fixed CI fixture with real pinned assets.
    This host-side diagnostic is not a constrained container acceptance pass.
    Never log arbitrary application queries or change the original assertion.
    """
    import subprocess
    import sys
    from pathlib import Path
    backend=Path(__file__).resolve().parents[1]/"backend"
    script="""
import sys
sys.path.insert(0,sys.argv[1])
from clip_translate import translate
from clip_text import prompt,verify_assets,text_vector
from tokenizers import Tokenizer
root,query=sys.argv[2:]
translated=translate(root,query)
print("CI fixture native translation:",repr(translated),flush=True)
q=prompt(translated)
_,path=verify_assets(root)
tok=Tokenizer.from_file(str(path))
tok.no_padding();tok.no_truncation()
ids=tok.encode(q,add_special_tokens=True).ids
print("CI fixture CLIP token count:",len(ids),"boundary IDs:",ids[:1],ids[-1:],flush=True)
vector=text_vector(root,q)
print("CI fixture native text dimension:",len(vector),flush=True)
"""
    try:
        result=subprocess.run([sys.executable,"-c",script,str(backend),str(DB.parent/"prepared"),query],timeout=90,check=False)
        print("CI fixture diagnostic exit code:",result.returncode,flush=True)
    except (OSError,subprocess.TimeoutExpired) as exc:
        print("CI fixture diagnostic unavailable:",type(exc).__name__,flush=True)


def token_budget_test():
    """Exercise the real pinned tokenizer, not character-count approximations."""
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"backend"))
    from clip_translate import validate_chinese_query,translation_source
    from clip_text import fit_translated_prompt,verified_tokenizer,token_ids,TextTokenBudgetError,MAX_PROMPT_CHARS,MAX_TRANSLATION_CHARS,prompt
    root=DB.parent/"prepared"
    assert validate_chinese_query("狗"*25)=="狗"*25
    assert validate_chinese_query("狗"+"a"*24)=="狗"+"a"*24
    for q in ("狗"*26,"狗"+"a"*25):
        try:validate_chinese_query(q)
        except ValueError:pass
        else:raise AssertionError("Chinese budget bypass")
    assert translation_source("棕色長毛，不要白色斑紋") == "棕色长毛,不要白色斑纹"
    assert translation_source("黑白相間的長毛和耳朵") == "黑白相间的长毛和耳朵"
    assert translation_source("一隻狗abc") == "一只狗abc"
    tok=verified_tokenizer(root)
    fixture="I'm looking for a dog with "+("black white "*45)+"and long hair without spots"
    assert len(fixture)>MAX_PROMPT_CHARS and len(token_ids(tok,fixture))>77
    try:prompt(fixture)
    except ValueError:pass
    else:raise AssertionError("Final English prompt budget bypass")
    q=fit_translated_prompt(root,fixture)
    assert len(q)<=MAX_PROMPT_CHARS and len(token_ids(tok,q))<=77
    assert all(w in q.lower() for w in ("dog","black","white","long hair","without spots")),q
    distinct="dog "+" ".join(str(i) for i in range(100))+" without spots"
    try:fit_translated_prompt(root,distinct)
    except TextTokenBudgetError:pass
    else:raise AssertionError("Distinct over-budget text must not be truncated")
    try:fit_translated_prompt(root,"dog "*MAX_TRANSLATION_CHARS)
    except ValueError:pass
    else:raise AssertionError("Intermediate translation budget bypass")
    print("Actual CLIP tokenizer: Chinese 25/26 boundary, redundant phrase removal, negation preserved, no lossy fallback",flush=True)

def api_test():
    token_budget_test()
    before=business_snapshot()
    with httpx.Client(base_url=API,timeout=240) as c:
        h=login(c);staff=login(c,"02")
        assert c.get("/api/adoption/questionnaire",headers=h).json()["visual_browse"]
        post(c,staff,B,{"query":"a dog"},403)
        assert c.post(B,json={"query":"a dog"}).status_code==401
        post(c,h,B,{"query":"!!!"},422)
        post(c,h,B,{"query":"x"*181},422)
        post(c,h,B,{"query":"狗"*26},422)
        post(c,h,B,{"query":"狗"+"a"*25},422)
        post(c,h,B,{"query":"dog","unexpected":True},422)
        post(c,h,B,{"query":"","required_filters":{"sterilized":"unknown"}},422)
        post(c,h,B,{"query":"","required_filters":{"arbitrary_sql":"1=1"}},422)
        post(c,staff,B,{"query":"","required_filters":{"sterilized":"yes"}},403)
        initial=rows(c,h)
        assert len(initial["recommendations"])==80
        dog=rows(c,h,"a dog");car=rows(c,h,"a car")
        fixture="我想找一隻有黑白相間的長毛和垂下來的耳朵的狗"
        try:
            zh=rows(c,h,fixture)
        except AssertionError:
            diagnose_chinese_fixture(fixture)
            raise
        import re
        assert zh["translation_model_version"].startswith("opus-mt-zh-en-ct2-int8:")
        assert re.search(r"[A-Za-z]",zh["query"]) and not re.search(r"[\u3400-\u9fff]",zh["query"])
        assert all(word in zh["query"].lower() for word in ("black","white","dog")),zh["query"]
        en=rows(c,h,zh["query"])
        assert en["translation_model_version"] is None and scores(zh)==scores(en)
        print("Actual OPUS-MT translated English:",zh["query"],flush=True)
        second=rows(c,h,"一隻棕色的狗，鼻子周圍有白色斑紋")
        assert second["translation_model_version"] and "dog" in second["query"].lower()
        print("Actual OPUS-MT second translation:",second["query"],flush=True)
        # Missing translator fails closed; English still bypasses it.
        model=DB.parent/"prepared/translation/model.bin"
        hidden=model.with_suffix(".ci-hidden")
        model.rename(hidden)
        try:
            post(c,h,B,{"query":"一隻黑色的狗"},503)
            assert scores(rows(c,h,"a dog"))==scores(dog)
        finally:hidden.rename(model)
        assert model.is_file() and not hidden.exists()
        ds,cs=scores(dog),scores(car)
        assert set(ds)==set(cs)=={r["animal_id"] for r in initial["recommendations"]}
        mean_d=sum(ds.values())/len(ds);mean_c=sum(cs.values())/len(cs)
        # Source roster consists entirely of dogs. Only a coarse relevance
        # smoke, not a validated coat-color or natural-language accuracy dataset.
        assert mean_d>mean_c,(mean_d,mean_c)
        print("Actual CLIP dog vs car mean cosine",mean_d,mean_c,flush=True)
        # Compare all 16 combinations with the unchanged backend filtering policy.
        for choice in itertools.product((1,2),repeat=4):
            expected=post(c,h,"/api/adoption/recommendations",{"questionnaire_version":"adoption-priority-v1","answers":dict(zip(QUESTIONS,choice))})
            visible=[r["animal_id"] for r in initial["recommendations"] if all(v==2 or r[field]==target for v,(field,_,target) in zip(choice,FILTERS))]
            assert visible==[r["animal_id"] for r in expected["recommendations"]],choice
            required={field:target for v,(field,_,target) in zip(choice,FILTERS) if v==1}
            filtered=post(c,h,B,{"query":"","required_filters":required})
            assert filtered["required_filters"]==required and filtered["matched_count"]==len(visible)
            assert [r["animal_id"] for r in filtered["recommendations"]]==visible
        parsed=post(c,h,B,{"query":"","criteria_text":"我想找一隻已絕育且已接種疫苗的狗"})
        expected=[r["animal_id"] for r in initial["recommendations"] if r["species"]=="dog" and r["sterilized"]=="yes" and r["vaccinated"]=="yes"]
        assert parsed["required_filters"]=={"species":"dog","sterilized":"yes","vaccinated":"yes"}
        assert parsed["search_schema_version"]=="adoption-search-v1" and parsed["llm_fallback_count"]==0
        assert parsed["search_mode"]=="xgboost" and parsed["query"]==""
        assert parsed["translation_model_version"] is None and parsed["text_model_version"] is None
        mixed=post(c,h,B,{"query":"a dog","criteria_text":"已絕育"})
        assert mixed["search_mode"]=="clip_text" and mixed["llm_fallback_count"]==0
        assert [r["animal_id"] for r in mixed["recommendations"]]==[
            r["animal_id"] for r in dog["recommendations"] if r["sterilized"]=="yes"]
        assert all(r["visual_score"]==ds[r["animal_id"]] for r in mixed["recommendations"])
        assert [r["animal_id"] for r in parsed["recommendations"]]==expected
        for invalid in ("已絕育或健康","已絕育且未絕育","已絕育且活潑","不要未絕育的狗"):
            post(c,h,B,{"query":"","criteria_text":invalid},422)
        post(c,h,B,{"query":"","criteria_text":"未絕育","required_filters":{"sterilized":"yes"}},422)
        # Actual authenticated HTTP review and confirmed rewrite, with real catalog parity.
        review_url="/api/adoption/criteria-preview"
        assert c.post(review_url,json={"criteria_text":"打過針且狗"}).status_code==401
        post(c,staff,review_url,{"criteria_text":"打過針且狗"},403)
        assert c.get("/api/adoption/questionnaire",headers=h).json()["criteria_proposal_available"] is False
        manual=post(c,h,review_url,{"criteria_text":"打過針且狗","required_filters":{"sterilized":"yes"}})
        assert manual=={"status":"needs_manual","clauses":[
            {"text":"打過針","canonical":None,"locked":False},{"text":"狗","canonical":"狗","locked":True}],
            "required_filters":None,"llm_fallback_count":0,"changed":False}
        post(c,h,review_url,{"criteria_text":"打過針且狗","allow_external_proposal":True},503)
        post(c,h,review_url,{"criteria_text":"已絕育或健康"},422)
        post(c,h,B,{"query":"","criteria_text":"打過針且狗"},422)
        for rewrite in (["已接種疫苗"],["已接種疫苗","貓"],["不限","狗"],["已接種疫苗且健康","狗"]):
            post(c,h,B,{"query":"","criteria_text":"打過針且狗","criteria_rewrite":rewrite},422)
        reviewed=post(c,h,B,{"query":"","criteria_text":"打過針且狗","criteria_rewrite":["已接種疫苗","狗"],"required_filters":{"sterilized":"yes"}})
        assert reviewed["required_filters"]==parsed["required_filters"] and reviewed["llm_fallback_count"]==0
        assert [r["animal_id"] for r in reviewed["recommendations"]]==expected
        assert business_snapshot()==before
        negative=post(c,h,B,{"query":"","required_filters":{"sterilized":"no"}})
        assert all(r["sterilized"]=="no" for r in negative["recommendations"])
        assert negative["matched_count"]==sum(r["sterilized"]=="no" for r in initial["recommendations"])
        empty=post(c,h,B,{"query":"a dog","required_filters":{"species":"cat"}})
        assert empty["matched_count"]==0 and empty["recommendations"]==[]
        # Missing or stale indexed source vector fails search, not default ranking.
        source,key,blob=sql("SELECT source,source_key,vector FROM clip_photo_embeddings WHERE source='showcase' ORDER BY source_key LIMIT 1")[0]
        import sqlite3
        from contextlib import closing
        with closing(sqlite3.connect(DB)) as db,db:
            db.execute("UPDATE clip_photo_embeddings SET vector=? WHERE source=? AND source_key=?",(b"broken",source,key))
        try:post(c,h,B,{"query":"a dog"},503)
        finally:
            with closing(sqlite3.connect(DB)) as db,db:
                db.execute("UPDATE clip_photo_embeddings SET vector=? WHERE source=? AND source_key=?",(blob,source,key))
        assert business_snapshot()==before
    print("CLIP search: actual text inference, 16 filter combinations, RBAC, bad query, corrupted index, no data change",flush=True)
    return initial

def browser_test(initial):
    tester=AdoptionSpeedBrowser()
    strict=[r for r in initial["recommendations"] if all(r[field]==target for field,_,target in FILTERS)]
    with sync_playwright() as pw:
        tester.browser=pw.chromium.launch()
        try:
            for width in WIDTHS:
                page=tester.login(width)
                with page.expect_response(lambda r:r.url.endswith(B) and r.request.method=="POST",timeout=180000) as response:
                    page.goto(ORIGIN+"/adoption")
                assert response.value.status==200
                expect(page.get_by_role("heading",name="搜尋領養動物")).to_be_visible()
                expect(page.locator("#main-content article")).to_have_count(80,timeout=60000)
                expect(page.get_by_role("heading",name="領養媒合問卷")).to_have_count(0)
                requests=[]
                page.on("request",lambda req:requests.append(req.url) if req.url.endswith(B) else None)
                for _,label,_ in FILTERS:page.get_by_label(label,exact=True).check()
                expect(page.locator("#main-content article")).to_have_count(len(strict))
                assert not requests,"Filter must not trigger another model request"
                page.get_by_role("button",name="清除篩選").click()
                expect(page.locator("#main-content article")).to_have_count(80)
                if width==390:
                    page.get_by_label("描述想找的動物").fill("狗"*26)
                    expect(page.get_by_role("button",name="搜尋",exact=True)).to_be_disabled()
                    expect(page.locator("#adoption-query-limit")).to_contain_text("26/25")
                    page.get_by_label("描述想找的動物").fill("黑白長毛狗")
                    with page.expect_response(lambda r:r.url.endswith(B) and r.request.method=="POST",timeout=180000) as result:
                        page.get_by_role("button",name="搜尋",exact=True).click()
                    assert result.value.status==200,result.value.text()[:300]
                    body=result.value.json()
                    assert body["search_mode"]=="clip_text"
                    expect(page.get_by_text("CLIP 相似度：",exact=False).first).to_be_visible()
                    expect(page.locator("#main-content article").first.get_by_role("link")).to_have_attribute("href","/animals/"+str(body["recommendations"][0]["animal_id"]))
                    page.get_by_label("驅蟲已完成",exact=True).check()
                    expect(page.locator("#main-content article")).to_have_count(sum(r["dewormed"]=="yes" for r in body["recommendations"]))
                    with page.expect_response(lambda r:r.url.endswith(B) and r.request.method=="POST",timeout=180000):
                        page.get_by_role("button",name="清除搜尋").click()
                    expect(page.locator("#main-content article")).to_have_count(sum(r["dewormed"]=="yes" for r in initial["recommendations"]))
                    page.get_by_role("button",name="清除篩選").click()
                    page.get_by_label("必要照護條件（可留空）").fill("打過針且狗")
                    with page.expect_response(lambda r:r.url.endswith(B),timeout=180000) as invalid:
                        page.get_by_role("button",name="搜尋",exact=True).click()
                    assert invalid.value.status==422
                    expect(page.get_by_role("button",name="檢查並修正照護條件")).to_be_visible()
                    with page.expect_response(lambda r:r.url.endswith("/api/adoption/criteria-preview")) as preview:
                        page.get_by_role("button",name="檢查並修正照護條件").click()
                    assert preview.value.status==200 and preview.value.json()["llm_fallback_count"]==0
                    expect(page.get_by_label("確認條件 2")).to_have_value("狗")
                    expect(page.get_by_role("button",name="確認條件並搜尋")).to_be_disabled()
                    page.get_by_label("確認條件 1").fill("已接種疫苗")
                    with page.expect_response(lambda r:r.url.endswith(B),timeout=180000) as confirmed:
                        page.get_by_role("button",name="確認條件並搜尋").click()
                    assert confirmed.value.status==200
                    reviewed=confirmed.value.json()
                    assert reviewed["required_filters"]=={"vaccinated":"yes","species":"dog"}
                    expect(page.locator("#main-content article")).to_have_count(sum(r["vaccinated"]=="yes" and r["species"]=="dog" for r in initial["recommendations"]))
                    expect(page.get_by_text("必要條件：已接種疫苗且狗")).to_be_visible()
                tester.fit(page)
                page.context.close()
                print("Adoption search/filter viewport",width,flush=True)
        finally:
            tester.doCleanups();tester.browser.close()

def constrained():
    before=business_snapshot()
    _,aid,_,raw=source_snapshot()[0][0]
    with httpx.Client(base_url=API,timeout=240) as c:
        h=login(c)
        start=time.monotonic();rows(c,h,"我想找一隻棕色的狗，耳朵垂下來")
        print("0.1 CPU OPUS-MT + XGBoost + CLIP text search seconds",time.monotonic()-start,flush=True)
        with ThreadPoolExecutor(max_workers=2) as pool:
            a=pool.submit(rows,c,h,"a dog");b=pool.submit(check,c,h,data(raw))
            a.result();exact_result(b.result(),aid)
        assert business_snapshot()==before
    print("Concurrent actual CLIP text, CLIP vision, XGBoost under container limit; no business writes",flush=True)

if __name__=="__main__":
    import sys
    if sys.argv[1:]==["--constrained"]:constrained()
    else:browser_test(api_test())
