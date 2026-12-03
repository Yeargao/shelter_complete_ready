"""Fixed static Graphify locator/impact-lead benchmark, not an AI evaluation."""
import argparse
import ast
import json
import re
import statistics
import subprocess
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import graphify_retrieval as gr

CASES = json.loads("[[\"合法照護結果在哪驗證\",\"care_workflow.py allowed\",\"backend/care_workflow.py\",\"allowed\",[]],[\"衍生照護任務的規則\",\"care_workflow.py next_task\",\"backend/care_workflow.py\",\"next_task\",[]],[\"照護流程圖從何產生\",\"care_workflow.py workflow_graph\",\"backend/care_workflow.py\",\"workflow_graph\",[]],[\"異常回報可選結果\",\"report_amendment.py options\",\"backend/report_amendment.py\",\"options\",[]],[\"異常回報申請\",\"report_amendment.py submit\",\"backend/report_amendment.py\",\"submit\",[\"backend/care_workflow.py\"]],[\"管理者拒絕申請\",\"report_amendment.py reject\",\"backend/report_amendment.py\",\"reject\",[]],[\"更正影響分析\",\"report_amendment.py _impact\",\"backend/report_amendment.py\",\"_impact\",[\"backend/task_instance_graph.py\"]],[\"更正影響預覽\",\"report_amendment.py preview\",\"backend/report_amendment.py\",\"preview\",[]],[\"更正原子交易與回滾\",\"report_amendment.py apply\",\"backend/report_amendment.py\",\"apply\",[\"backend/report_history.py\"]],[\"衍生任務更正選擇\",\"report_amendment.py _apply_tasks\",\"backend/report_amendment.py\",\"_apply_tasks\",[]],[\"異常回報 API 權限\",\"recovery_routes.py apply_amendment\",\"backend/recovery_routes.py\",\"apply_amendment\",[\"backend/report_amendment.py\"]],[\"現行實例依賴圖\",\"task_instance_graph.py current_edges\",\"backend/task_instance_graph.py\",\"current_edges\",[\"backend/stay_scope.py\"]],[\"依賴圖上下游遍歷\",\"task_instance_graph.py reachable\",\"backend/task_instance_graph.py\",\"reachable\",[]],[\"依賴群組版本控制\",\"dependency_policy.py set_groups\",\"backend/dependency_policy.py\",\"set_groups\",[]],[\"依賴支援條件分析\",\"dependency_policy.py evaluate\",\"backend/dependency_policy.py\",\"evaluate\",[\"backend/stay_scope.py\"]],[\"確認目前入所範圍\",\"stay_scope.py current\",\"backend/stay_scope.py\",\"current\",[]],[\"回報歷史寫入\",\"report_history.py record_submission\",\"backend/report_history.py\",\"record_submission\",[\"backend/stay_scope.py\"]],[\"回報來源與衍生關係\",\"report_history.py record_dependency\",\"backend/report_history.py\",\"record_dependency\",[]],[\"資料庫增量 schema\",\"weekly_schema.py migrate_schema\",\"backend/weekly_schema.py\",\"migrate_schema\",[\"backend/report_amendment.py\"]],[\"週排程最佳化\",\"weekly_schedule.py solve\",\"backend/weekly_schedule.py\",\"solve\",[]],[\"排程角色對應員工\",\"weekly_schedule.py staff_identity\",\"backend/weekly_schedule.py\",\"staff_identity\",[]],[\"即時資源概況\",\"weekly_schedule.py overview\",\"backend/weekly_schedule.py\",\"overview\",[]],[\"排程計畫確認\",\"weekly_schedule.py apply\",\"backend/weekly_schedule.py\",\"apply\",[]],[\"Function Registry 選擇驗證\",\"chat_semantic.py resolve_function\",\"backend/chat_semantic.py\",\"resolve_function\",[]],[\"LLM 候選輸出驗證\",\"chat_semantic.py validate_selection\",\"backend/chat_semantic.py\",\"validate_selection\",[]],[\"查詢時間語意驗證\",\"chat_semantic.py validate_query_time\",\"backend/chat_semantic.py\",\"validate_query_time\",[]],[\"員工回報草案合法性\",\"chat_drafts.py validate_payload\",\"backend/chat_drafts.py\",\"validate_payload\",[\"backend/care_workflow.py\"]],[\"草案正式確認\",\"chat_drafts.py confirm\",\"backend/chat_drafts.py\",\"confirm\",[]],[\"對話狀態合法轉換\",\"dialogue_state.py transition\",\"backend/dialogue_state.py\",\"transition\",[]],[\"模型預算保留\",\"llm_service.py reserve\",\"backend/llm_service.py\",\"reserve\",[]],[\"異常回報驗收案例\",\"test_amendment_acceptance.py test_000_spec_coverage\",\"tests/test_amendment_acceptance.py\",\"test_000_spec_coverage\",[\"backend/care_workflow.py\"]],[\"週排程驗收回歸\",\"test_weekly_schedule.py WeeklyTests\",\"tests/test_weekly_schedule.py\",\"WeeklyTests\",[]]]")

def git(*args):
    return subprocess.check_output(["git", *args])

def inventory(sha):
    entries = []
    for raw in git("ls-tree", "-r", "-l", "-z", sha).split(b"\x00"):
        if not raw:
            continue
        metadata, name = raw.split(b"\t", 1)
        mode, kind, blob, size = metadata.decode("ascii").split()
        if kind == "blob":
            entries.append((name.decode("utf-8"), int(size)))
    selected = [(p,s) for p,s in entries if p.startswith(("backend/","frontend/src/","tests/","scripts/","stage2_training/"))
                and Path(p).suffix.lower() in {".py",".ts",".tsx",".js",".jsx",".css",".cjs"}]
    py = git("show", sha + ":backend/requirements.txt").decode("utf-8")
    package = json.loads(git("show", sha + ":frontend/package.json"))
    lock = json.loads(git("show", sha + ":frontend/package-lock.json"))
    return {"tracked_blobs":len(entries),"tracked_bytes":sum(s for _,s in entries),
            "source_files":len(selected),"source_bytes":sum(s for _,s in selected),
            "source_lines":sum(len(git("show",sha+":"+p).splitlines()) for p,_ in selected),
            "non_generated_markdown":sum(p.endswith(".md") and not p.startswith("graphify-out/") for p,_ in entries),
            "backend_requirement_entries":sum(bool(line.strip()) and not line.lstrip().startswith("#") for line in py.splitlines()),
            "frontend_direct_runtime":len(package["dependencies"]),
            "frontend_direct_dev":len(package["devDependencies"]),
            "npm_lock_records_including_root":len(lock["packages"])}

def evaluate(index, sha):
    fresh = gr.verify(index, sha, check_worktree=False, check_graph=True)
    if fresh["status"] != "fresh":
        raise RuntimeError("Cannot compare stale or corrupt graph: " + str(fresh))
    rows = []
    for number, (question, query, path, symbol, related) in enumerate(CASES, 1):
        source = git("show", sha + ":" + path).decode("utf-8-sig")
        assert any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                   and node.name == symbol for node in ast.walk(ast.parse(source))), (path, symbol)
        start = time.perf_counter()
        result = gr.query(index, query, depth=1, limit=24, edge_limit=36, byte_limit=12000)
        elapsed = (time.perf_counter() - start) * 1000
        assert len(result.encode()) <= 12000
        nodes = result.split("## Nodes", 1)[1].split("## Edges", 1)[0]
        matches = [re.match(r"^- (.*?) — (.*?):L\d+", line) for line in nodes.splitlines()]
        pairs = [(m[1], m[2]) for m in matches if m]
        files = sorted({p for _, p in pairs})
        located = any(p == path and label.removeprefix(".").removesuffix("()") == symbol for label,p in pairs)
        rows.append({"id":number, "question":question, "fixed_query":query,
                     "expected":path + ":" + symbol, "located":located,
                     "related_expected":related, "related_found":[p for p in related if p in files],
                     "returned_files":len(files), "output_bytes":len(result.encode("utf-8")),
                     "query_ms":round(elapsed,3)})
    return {"revision":sha,"graphify":fresh,"cases":rows,
            "symbol_hits":sum(row["located"] for row in rows),
            "related_hits":sum(len(row["related_found"]) for row in rows),
            "related_total":sum(len(row["related_expected"]) for row in rows),
            "median_query_ms":statistics.median(row["query_ms"] for row in rows),
            "total_output_bytes":sum(row["output_bytes"] for row in rows),
            "total_returned_files":sum(row["returned_files"] for row in rows)}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    head = git("rev-parse", "HEAD").decode().strip()
    before = evaluate(args.before, args.base)
    after = evaluate(args.after, head)
    regressions = [a["id"] for b,a in zip(before["cases"],after["cases"])
                   if (b["located"] and not a["located"]) or
                   not set(b["related_found"]).issubset(a["related_found"])]
    report = {"scope":"fixed symbol-assisted static locator and related-file lead coverage; not answer accuracy or impact correctness",
              "case_count":len(CASES),"query_calls_per_revision":len(CASES),
              "model_tokens":None,"ai_tool_calls":None,"ai_source_read_count":None,
              "before":before,"after":after,"regressions":regressions,
              "inventory_before":inventory(args.base),"inventory_after":inventory(head)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"cases":len(CASES),"before_hits":before["symbol_hits"],"after_hits":after["symbol_hits"],
                      "before_related":before["related_hits"],"after_related":after["related_hits"],
                      "related_total":after["related_total"],
                      "missed_ids":[row["id"] for row in after["cases"] if not row["located"]],
                      "before_bytes":before["total_output_bytes"],"after_bytes":after["total_output_bytes"],
                      "before_returned_files":before["total_returned_files"],"after_returned_files":after["total_returned_files"],
                      "before_median_ms":before["median_query_ms"],"after_median_ms":after["median_query_ms"],
                      "inventory_before":report["inventory_before"],"inventory_after":report["inventory_after"],
                      "regressions":regressions,"scope":report["scope"]},ensure_ascii=False))
    if regressions:
        raise SystemExit("Static retrieval regression: " + str(regressions))

if __name__ == "__main__":
    main()
