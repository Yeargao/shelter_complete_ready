const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const ts=require('typescript');
const root=path.resolve(__dirname,'../src');
const file=f=>fs.readFileSync(path.join(root,f),'utf8');
const code=file('components/common/timelineLayout.ts');
const compiled=ts.transpileModule(code,{fileName:'timelineLayout.ts',reportDiagnostics:true,compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022}});
assert.equal(compiled.diagnostics.length,0,'columns calculation parses');
const testModule={exports:{}};
new Function('module','exports',compiled.outputText)(testModule,testModule.exports);
const columns=testModule.exports.timelineColumns;
const T=(id,s,e)=>({task_id:id,s,e});
const single=columns([T('A',540,555),T('B',555,570),T('C',570,600),T('D',600,660)]);
for(const c of single.values())assert.equal(c.count,1,'adjacent 15m tasks stay stacked, never adjacent columns');
const two=columns([T('A',540,570),T('B',540,570)]);
assert.deepEqual(two.get('A'),{index:0,count:2});assert.deepEqual(two.get('B'),{index:1,count:2});
const three=columns([T('A',540,570),T('B',540,555),T('C',540,560)]);
for(const c of three.values())assert.equal(c.count,3);
const chain=columns([T('A',540,600),T('B',540,570),T('C',570,600)]);
assert.equal(chain.get('C').count,2,'lane reuse must not become an unnecessary third column');
for(const p of ['components/common/DailyTimeline.tsx','pages/StaffHome.tsx','pages/AgentEvaluation.tsx','pages/ResourcePage.tsx','services/api.ts']){
 const compiled=ts.transpileModule(file(p),{fileName:p,reportDiagnostics:true,compilerOptions:{jsx:ts.JsxEmit.ReactJSX,target:ts.ScriptTarget.ES2022}});
 assert.equal(compiled.diagnostics.length,0,`${p} must parse`);
}
const timeline=file('components/common/DailyTimeline.tsx');
const staff=file('pages/StaffHome.tsx');
const resource=file('pages/ResourcePage.tsx');
const app=file('App.tsx');
const agentPage=file('pages/AgentEvaluation.tsx');
const api=file('services/api.ts');
const css=file('pages/ResourceBoard.css');
assert.match(staff,/api\.reportWeekly\(t.task_id/);
const reportActions=staff.match(/\{t\.report\?<div className="staff-report-actions">([\s\S]*?)<\/div>:/);
assert.ok(reportActions,'completed tasks must render the report-actions branch');
assert.match(reportActions[1],/onClick=\{openReport\}>查看回報<\/button>/);
assert.match(reportActions[1],/onClick=\{openAmendment\}>異常回報<\/button>/);
assert.match(staff,/api\.submitAmendment\(t\.task_id,/);
assert.match(resource,/api\.previewWeek/);
assert.match(resource,/api\.applyWeek/);
assert.doesNotMatch(resource,/needsForecast|api\.forecast/);
assert.doesNotMatch(api,/stage2Evaluation|\/api\/model\/evaluation/);
assert.match(app,/<Route path="\/evaluation" element=\{<Navigate to=\{manager\?"\/ai-tools":"\/"\} replace\/>\}/);
assert.match(agentPage,/<h1>AI 評估<\/h1>/);
assert.equal(fs.existsSync(path.join(root,'pages/EvaluationPage.tsx')),false);
assert.match(css,/\.weekly-board/);
console.log('Overlap-column behavior, TSX parsing, task ID reporting and retired model route and current AI evaluation wiring passed');

const manifest=JSON.parse(fs.readFileSync(path.join(root,'../package.json'),'utf8'));
const lock=JSON.parse(fs.readFileSync(path.join(root,'../package-lock.json'),'utf8'));
for(const name of ['recharts','clsx','tailwind-merge','@radix-ui/react-slot']){
 assert.ok(!(name in manifest.dependencies));
 assert.ok(!Object.keys(lock.packages).some(p=>p.endsWith('/node_modules/'+name)||p==='node_modules/'+name));
}
assert.deepEqual(manifest.dependencies,lock.packages[''].dependencies);
assert.ok(manifest.dependencies['lucide-react']);
assert.doesNotMatch(file('components/common/ResourceOverview.tsx'),/規則式資源估算|overview-resource-estimate/);
