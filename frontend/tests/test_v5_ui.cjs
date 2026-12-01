// Run after `cd frontend; npm install; node tests/test_v5_ui.cjs`.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const d=fs.readFileSync(path.join(__dirname,'../src/pages/Dashboard.tsx'),'utf8');
assert.match(d,/ResourceOverview/);assert.doesNotMatch(d,/displayStart|expected_occupancy|api\.forecast/);
const h=fs.readFileSync(path.join(__dirname,'../src/pages/HealthPage.tsx'),'utf8');
assert.doesNotMatch(h,/api\.setTask|change\.mutate|aria-label="任務狀態"/);
const timeline=fs.readFileSync(path.join(__dirname,'../src/components/common/DailyTimeline.tsx'),'utf8');
assert.match(timeline,/HALF_CELL=88/);assert.doesNotMatch(timeline,/收合回報/);
console.log('PASS: current dashboard, health and timeline checks');
