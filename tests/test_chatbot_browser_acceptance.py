"""Browser acceptance on a disposable, freshly initialized runner database.

Run only with the isolated FastAPI/Vite servers started by the CI workflow.
No Gemini or production endpoints are needed.
"""
import json
import os
import re
import sqlite3
import unittest
import unicodedata
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path
from io import BytesIO
from PIL import Image
from uuid import uuid4
from urllib.parse import unquote
from zoneinfo import ZoneInfo

from playwright.sync_api import sync_playwright, expect

ORIGIN = "http://127.0.0.1:8000"


class ChatbotBrowserAcceptance(unittest.TestCase):
    def setUp(self):
        path = Path(os.environ["SHELTER_DB_PATH"]).resolve()
        if not path.is_file() or path.name != "chatbot-e2e.sqlite3":
            self.fail("An isolated chatbot-e2e.sqlite3 is required")
        day = datetime.now(ZoneInfo("Asia/Taipei")).date().isoformat()
        name = "BrowserFixture" + uuid4().hex[:8]
        task_id = uuid4().hex
        with closing(sqlite3.connect(path, timeout=15)) as db, db:
            animal = db.execute(
                """INSERT INTO animals(name,species,breed,age_months,sex,health_status,
                vaccinated,dewormed,sterilized,intake_date,is_active)
                VALUES (?,'dog','Mixed',12,'female','unknown','unknown','unknown','unknown',?,1)""",
                (name, day),
            ).lastrowid
            prior_account = db.execute('SELECT staff_id FROM weekly_staff_accounts WHERE user_id=2').fetchone()
            staff = db.execute("""INSERT INTO staff(profile_id,name,skills,available_hours,scheduled_hours,
                attending,weekly_hours,shift_start,shift_end,break_start,break_end)
                VALUES (1,?,?,8,0,1,40,'08:00','17:00','12:00','13:00')""",
                (name + 'Assignee', json.dumps(['health:observation', 'health:veterinary']))).lastrowid
            db.execute("DELETE FROM weekly_staff_accounts WHERE user_id=2")
            db.execute("INSERT INTO weekly_staff_accounts VALUES (?,?)", (2, staff))
            db.execute(
                """INSERT INTO weekly_tasks(task_id,animal_id,label,skill,priority,quarters,
                earliest,due,day,staff_id,start,state)
                VALUES (?,?,'健康狀態待確認','health:observation',1,1,?,?,?,?,36,'pending')""",
                (task_id, animal, day, day, day, staff),
            )

        def reports():
            with closing(sqlite3.connect(path, timeout=15)) as db:
                return db.execute("SELECT COUNT(*) FROM weekly_reports WHERE task_id=?", (task_id,)).fetchone()[0]

        def login(page, password, *, initial_dispatch=False):
            page.goto(ORIGIN)
            # Other scenarios isolate their explicit schedule and care transitions.
            # The dedicated startup case below does not seed this session marker.
            if not initial_dispatch:
                page.evaluate("sessionStorage.setItem('shelter-smart-v1:initial-dispatch','done')")
            page.get_by_label("密碼").fill(password)
            page.get_by_role("button", name="登入", exact=True).click()
            expect(page.get_by_role("button", name="收容所助理")).to_be_visible(timeout=60000)
            page.get_by_role("button", name="收容所助理").click()
            expect(page.get_by_role("dialog")).to_be_visible()

        def send(page, question):
            previous_count = page.locator(".chat-turn").count()
            page.get_by_label("輸入問題").fill(question)
            with page.expect_response(lambda r: r.url.endswith("/api/agent/chat") and r.request.method == "POST", timeout=30000) as response:
                page.get_by_role("button", name="送出", exact=True).click()
            self.assertEqual(response.value.status, 200)
            turn = response.value.json()["turns"][-1]
            expect(page.locator(".chat-turn")).to_have_count(previous_count + len(response.value.json()["turns"]), timeout=30000)
            self.assertEqual(unicodedata.normalize("NFKC", turn["question"]), unicodedata.normalize("NFKC", question))
            expect(page.locator(".chat-turn").last.locator(".chat-question")).to_have_text(turn["question"], timeout=30000)
            return turn, page.locator(".chat-turn").last

        def decide(page, card, draft_id, button):
            with page.expect_response(lambda r: r.url.endswith("/api/agent/report-drafts/" + draft_id) and r.request.method == "POST", timeout=30000) as response:
                card.get_by_role("button", name=button, exact=True).click()
            self.assertEqual(response.value.status, 200)
            return response.value.json()

        self.db_path, self.day, self.animal, self.name, self.task_id, self.staff = path, day, animal, name, task_id, staff
        self.prior_account = prior_account
        self.reports, self.login, self.send, self.decide = reports, login, send, decide
        self.addCleanup(self.clean_business_fixture)
        playwright = sync_playwright().start()
        self.addCleanup(playwright.stop)
        self.browser = playwright.chromium.launch()
        self.addCleanup(self.browser.close)

    def clean_business_fixture(self):
        with closing(sqlite3.connect(self.db_path, timeout=15)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('DELETE FROM weekly_reports WHERE task_id IN (SELECT task_id FROM weekly_tasks WHERE animal_id=?)',
                       (self.animal,))
            for table in ('weekly_issues', 'weekly_tasks', 'vaccination_records', 'deworming_events', 'animals'):
                key = 'id' if table == 'animals' else 'animal_id'
                db.execute(f'DELETE FROM {table} WHERE {key}=?', (self.animal,))

            db.execute('DELETE FROM staff_leave_history WHERE staff_id=?', (self.staff,))
            db.execute('DELETE FROM staff_daily_leave WHERE staff_id=?', (self.staff,))
            db.execute('DELETE FROM staff_daily_shifts WHERE staff_id=?', (self.staff,))
            db.execute('DELETE FROM weekly_staff_accounts WHERE user_id=2 AND staff_id=?', (self.staff,))
            if self.prior_account:
                db.execute('INSERT OR IGNORE INTO weekly_staff_accounts VALUES (2,?)', self.prior_account)
            db.execute('DELETE FROM staff WHERE id=?', (self.staff,))

    def page(self, password, *, mobile=False, initial_dispatch=False):
        context = self.browser.new_context(
            viewport={'width': 390 if mobile else 1280, 'height': 844 if mobile else 900},
            timezone_id='Asia/Taipei', is_mobile=mobile, has_touch=mobile)
        self.addCleanup(context.close)
        page = context.new_page()
        self.login(page, password, initial_dispatch=initial_dispatch)
        output = os.environ.get('CHATBOT_E2E_ARTIFACT_DIR')
        if output:
            filename = f'{self._testMethodName}-{password}-{len(self.browser.contexts)}.png'
            self.addCleanup(lambda: page.screenshot(path=str(Path(output) / filename), animations='disabled'))
        return page

    def query_db(self, sql, *args):
        with closing(sqlite3.connect(self.db_path, timeout=15)) as db:
            return db.execute(sql, args).fetchall()

    def api(self, page, method, path, data=None, expected=200):
        token = page.evaluate("sessionStorage.getItem('shelter_token')")
        response = page.request.fetch(ORIGIN + path, method=method, data=data,
                                      headers={'Authorization': 'Bearer ' + token})
        self.assertEqual(response.status, expected, response.text())
        return response.json()

    def make_draft(self, page):
        text = '回報 ' + self.task_id + ' 結果：受傷 備註：瀏覽器驗收'
        turn, card = self.send(page, text)
        draft = turn['command']
        self.assertEqual(draft['type'], 'staff_report')
        self.assertEqual(draft['task_id'], self.task_id)
        return draft, card

    def apply_draft(self, page):
        draft, card = self.make_draft(page)
        if self._testMethodName in ('test_e2e_06_confirm_exactly_one_report',
                                    'test_e2e_17_mobile_chat_layout_and_confirmation'):
            output = os.environ.get('CHATBOT_E2E_ARTIFACT_DIR')
            if output:
                card.screenshot(path=str(Path(output) / (self._testMethodName + '-pending.png')),
                                animations='disabled')
        self.assertEqual(self.reports(), 0)
        applied = self.decide(page, card, draft['draft_id'], '確認執行')
        self.assertEqual(applied['status'], 'applied')
        self.assertEqual(self.reports(), 1)
        return applied

    def assert_p17_reflow(self,page,region,control,label):
        # Exercise the actual open preview/summary, including transient
        # breakpoint geometry. Never wait for a layout transition to hide overflow.
        original=page.viewport_size
        widths=(320,360,390,768,1024,1280,1440)
        sequence=widths+((390,1024) if label=='persistent_conflicts' else ())
        passed=[]
        try:
            control.focus()
            for step,width in enumerate(sequence):
                with self.subTest(region=label,width=width,step=step):
                    page.set_viewport_size({'width':width,'height':900})
                    frames=region.evaluate("""async el=>{
                      const measure=()=>{
                        const r=el.getBoundingClientRect(), controls=[...el.querySelectorAll('a,button,input,select,summary')].filter(x=>x.getClientRects().length);
                        const sidebar=document.querySelector('.app-shell .sidebar');
                        return {viewport:innerWidth,left:r.left,right:r.right,scroll:el.scrollWidth,client:el.clientWidth,
                          document:document.documentElement.scrollWidth,
                          outside:controls.map(x=>x.getBoundingClientRect()).filter(b=>b.left<r.left-1||b.right>r.right+1).length,
                          chatOverflow:el.closest('.chat-stream')?el.closest('.chat-stream').scrollWidth-el.closest('.chat-stream').clientWidth:0,
                          sidebarWidth:sidebar?sidebar.getBoundingClientRect().width:0};
                      };
                      const frames=[measure()];
                      for(let i=0;i<3;i++){
                        await new Promise(resolve=>requestAnimationFrame(resolve));
                        frames.push(measure());
                      }
                      return frames;
                    }""")
                    expect(region).to_be_visible()
                    expect(control).to_be_focused()
                    for i,geometry in enumerate(frames):
                        self.assertLessEqual(geometry['viewport'],width+1,geometry)
                        self.assertGreaterEqual(geometry['left'],-1,geometry)
                        self.assertLessEqual(geometry['right'],width+1,geometry)
                        self.assertLessEqual(geometry['scroll'],geometry['client']+1,geometry)
                        self.assertLessEqual(geometry['document'],width+1,geometry)
                        self.assertEqual(geometry['outside'],0,geometry)
                        self.assertLessEqual(geometry['chatOverflow'],1,geometry)
                        if width>=681:
                            self.assertLessEqual(geometry['sidebarWidth'],(76 if width<=800 else 240)+1,geometry)
                    passed.append(width)
            print('P17_REFLOW_DEV '+json.dumps({'region':label,'widths':widths,'passed_widths':list(dict.fromkeys(passed)),'all_passed':len(passed)==len(sequence),'samples_per_width':4,'transition_steps':len(sequence)},sort_keys=True))
        finally:
            page.set_viewport_size(original)

    def test_extension_knowledge_sources_and_schedule_handoff(self):
        employee=self.page('02',mobile=True)
        knowledge,card=self.send(employee,'知識庫：傷病治療尚未康復的下一步')
        expect(card).to_contain_text('健康問題追蹤')
        expect(card).to_contain_text('不代表已完成')
        card.get_by_text('資料來源',exact=True).click()
        expect(card.get_by_text('backend/care_workflow.py::describe_next / 優先確認健康狀況 / not_recovered',exact=True)).to_be_visible()
        self.assertEqual(knowledge['knowledge_receipt']['status'],'found')
        self.assertEqual(self.reports(),0)
        plain=card.locator('.chat-answer-text')
        self.assertIn(knowledge['answer']['answer'],plain.text_content())
        self.assertEqual(plain.evaluate("el=>getComputedStyle(el).whiteSpace"),'pre-wrap')
        long_turn,long_card=self.send(employee,'知識庫：'+'X'*220)
        expect(long_card.locator('.chat-question')).to_have_text(long_turn['question'])
        self.assertEqual(long_card.locator('.chat-answer-text').evaluate("el=>getComputedStyle(el).overflowWrap"),'anywhere')
        self.assert_p17_reflow(employee,long_card.locator('.chat-answer'),long_card.get_by_text('資料來源',exact=True),'plain_long_answer')
        manager=self.page('01')
        before=self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id)
        paused,paused_card=self.send(manager,'預覽重新排程 今天 局部')
        self.assertNotIn('schedule_preview',paused)
        expect(paused_card).to_contain_text('局部重新排程暫停使用')
        self.assertEqual(self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id),before)
        plan,card=self.send(manager,'預覽重新排程 今天 全域')
        if not plan['schedule_preview']['plan']['plan_id']:
            self.assertIn(plan['schedule_preview']['plan']['solver_status'],('UNKNOWN','NO_CHANGE'))
            expect(card.get_by_role('link',name='到資源配置核對此預覽（取代同日預覽）')).to_have_count(0)
            self.assertEqual(self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id),before)
            plan,card=self.send(manager,'預覽重新排程 今天 全域')
        self.assertIn('尚未套用',plan['answer']['answer'])
        self.assertTrue(plan['schedule_preview']['plan']['plan_id'])
        schedule=plan['schedule_preview']['plan']
        self.assertEqual(schedule['strategy'],'global')
        self.assertEqual(len(schedule['days']),7)
        expect(card.get_by_role('region',name='排程預覽摘要')).to_be_visible()
        expect(card).to_contain_text('最後已知：等待確認套用')
        expect(card).to_contain_text('已指派但逾期')
        expect(card).to_contain_text('局部重新排程' if schedule['strategy']=='local' else '全域重新排程')
        if schedule['solver_status']=='FEASIBLE':
            expect(card).to_contain_text('可行解（尚未證明最佳）')
        elif schedule['solver_status']=='OPTIMAL':
            expect(card).to_contain_text('最佳解')
        if schedule['rescheduling']['scope']=='global_fallback':
            expect(card).to_contain_text('回退全域')
        self.assert_p17_reflow(manager,card.get_by_role('region',name='排程預覽摘要'),
                               card.get_by_role('link',name='到資源配置核對此預覽（取代同日預覽）'),'schedule_card')
        self.assertEqual(self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id),before)
        card.get_by_role('link',name='到資源配置核對此預覽（取代同日預覽）').click()
        expect(manager).to_have_url(re.compile(r'/resources$'))
        section=manager.locator('.weekly-plan')
        expect(section.get_by_role('button',name='確認儲存')).to_be_visible(timeout=30000)
        section.get_by_role('button',name='取消',exact=True).click()
        expect(section).to_have_count(0)
        self.assertEqual(self.query_db('SELECT plan_id FROM weekly_plans WHERE plan_id=?',plan['schedule_preview']['plan']['plan_id']),[])
        manager.get_by_role('button',name='收容所助理').click()
        expect(card).to_contain_text('本次排程預覽已取消；已儲存的員工設定不受影響。')
        expect(card.get_by_role('link',name='到資源配置核對此預覽（取代同日預覽）')).to_have_count(0)
        self.assertEqual(self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id),before)
        self.assertEqual(self.reports(),0)

    def test_aa_p17_gui_missing_baseline_fallback_and_denied_requests(self):
        # This sorts before any other browser test. The workflow creates a
        # new synthetic database. Never delete a baseline to force fallback.
        from datetime import date, timedelta
        self.assertEqual(self.query_db('SELECT event_id FROM weekly_applied WHERE week=?',
                                       self.day), [])
        manager = self.page('01')
        manager.goto(ORIGIN + '/resources')
        expect(manager.get_by_role('heading', name='資源配置')).to_be_visible()
        expect(manager.get_by_label('排程日期')).to_have_value(self.day)
        expect(manager.get_by_role('group',name='最佳化政策')).to_be_visible()
        expect(manager.get_by_label('排程日期')).to_have_value(self.day)
        button = manager.get_by_role('button', name='緊急任務優先', exact=True)
        expect(button).to_be_enabled(timeout=30000)
        expect(manager.get_by_label('排程方式', exact=True)).to_have_count(0)
        sql = 'SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?'
        before = self.query_db(sql, self.task_id)
        writes = []
        manager.on('request', lambda r: writes.append(r.url) if
                   r.method == 'POST' and '/api/schedule/apply/' in r.url else None)
        plans_before=self.query_db('SELECT plan_id FROM weekly_plans ORDER BY plan_id')
        self.api(manager,'POST','/api/schedule/preview?week='+self.day+'&rolling=true&strategy=local',expected=409)
        section=manager.locator('.weekly-plan')
        expect(section).to_have_count(0)
        self.assertEqual(self.query_db(sql,self.task_id),before)
        self.assertEqual(self.query_db('SELECT event_id FROM weekly_applied WHERE week=?',self.day),[])
        self.assertEqual(writes,[])
        self.assertEqual(self.query_db('SELECT plan_id FROM weekly_plans ORDER BY plan_id'),plans_before)
        # A separate explicit global preview retains real plan/cancellation and RBAC checks.
        with manager.expect_response(lambda r: '/api/schedule/preview?' in r.url
                                     and r.request.method=='POST', timeout=120000) as global_response:
            button.click()
        self.assertEqual(global_response.value.status,200,global_response.value.text())
        payload=global_response.value.json()
        self.assertEqual(payload['rescheduling']['scope'],'global')
        self.assertTrue(payload['plan_id'])
        section.get_by_role('button',name='取消',exact=True).click()
        expect(section).to_have_count(0)
        # Use actual authenticated HTTP rejection paths, not mocked responses.
        plan = '/api/schedule/apply/' + payload['plan_id']
        query = '/api/schedule/preview?week=' + self.day + '&rolling=true&strategy=local'
        employee = self.page('02')
        self.api(employee, 'POST', query, expected=403)
        self.api(employee, 'POST', plan, expected=403)
        self.assertEqual(manager.request.post(ORIGIN + query).status, 401)
        self.api(manager, 'POST', '/api/schedule/preview?week=not-a-date', expected=422)
        past = (date.fromisoformat(self.day) - timedelta(days=14)).isoformat()
        self.api(manager, 'POST', '/api/schedule/preview?week=' + past + '&rolling=true',
                 expected=409)
        self.assertEqual(self.query_db(sql, self.task_id), before)
        self.assertEqual(self.query_db('SELECT event_id FROM weekly_applied WHERE week=?',
                                       self.day), [])
        print('P17_GUI_GLOBAL_ONLY_DEV local_paused_no_plan=1 explicit_global=1 '
              'cancel_unchanged=1 unauthorized_denied=1 invalid_date_denied=1')

    def test_gui_schedule_preview_options_without_chat(self):
        # Real HTTP preview, no synthetic solver result and no business apply.
        manager=self.page('01')
        manager.goto(ORIGIN+'/resources')
        expect(manager.get_by_role('heading',name='資源配置')).to_be_visible()
        expect(manager.get_by_role('group',name='最佳化政策')).to_be_visible()
        strategy=manager.get_by_label('排程方式',exact=True)
        policy=manager.get_by_role('group',name='最佳化政策',exact=True)
        expect(strategy).to_have_count(0)
        expect(policy.get_by_role('button')).to_have_count(2)
        expect(policy.get_by_role('button',name='人力均衡')).to_have_count(0)
        button=policy.get_by_role('button',name='緊急任務優先',exact=True)
        expect(button).to_be_enabled(timeout=30000)
        before=self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id)
        calls=[]
        manager.on('request',lambda r:calls.append(r.url) if '/api/agent/chat' in r.url or '/api/schedule/apply/' in r.url else None)
        with manager.expect_response(lambda r:'/api/schedule/preview?' in r.url and r.request.method=='POST',timeout=120000) as response:
            button.click()
        self.assertEqual(response.value.status,200,response.value.text())
        from urllib.parse import urlparse, parse_qs
        params=parse_qs(urlparse(response.value.url).query)
        self.assertEqual(params,{'week':[self.day],'rolling':['true'],'strategy':['global'],'priority_policy':['urgent_first']})
        payload=response.value.json()
        section=manager.locator('.weekly-plan')
        self.assertEqual(payload['rescheduling']['scope'],'global')
        expect(section.get_by_role('heading',name='任務變動')).to_be_visible()
        for removed in ('預覽來源：','實際求解範圍：','請求模式：','以下依本次變更清單計算'):
            expect(section).not_to_contain_text(removed)
        self.assertIn(payload['solver_status'],('FEASIBLE','OPTIMAL'))
        self.assertTrue(payload['plan_id'])
        expect(section).to_contain_text('受影響任務')
        self.assertEqual(self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id),before)
        # A second click discards the unapplied GUI proposal without a write.
        button.click()
        expect(section).to_have_count(0)
        self.assertEqual(self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id),before)
        self.assertEqual(calls,[])

    def test_e2e_01_manager_login_and_authorization(self):
        manager = self.page('01')
        self.api(manager, 'GET', '/api/schedule/overview')
        self.assertEqual(manager.request.get(ORIGIN + '/api/schedule/overview').status, 401)

    def test_e2e_02_caregiver_login_and_authorization(self):
        employee = self.page('02')
        expect(employee.get_by_role('heading', name='照護人員工作台')).to_be_visible()
        self.api(employee, 'GET', '/api/schedule/overview', expected=403)

    def test_e2e_03_open_chat_with_page_context(self):
        manager = self.page('01')
        with manager.expect_request(lambda x: x.url.endswith('/api/agent/chat')) as request:
            turn, _ = self.send(manager, self.name + ' 資料')
        self.assertIn(self.name, turn['answer']['answer'])
        payload = request.value.post_data_json
        self.assertIn('page_context', payload)
        self.assertEqual(self.reports(), 0)

    def test_e2e_04_query_animal_and_task_without_writing_report(self):
        manager = self.page('01')
        animal, _ = self.send(manager, self.name + ' 資料')
        self.assertIn('#' + str(self.animal), animal['answer']['answer'])
        task, _ = self.send(manager, '任務完成狀態 ' + self.task_id)
        self.assertIn('待辦', task['answer']['answer'])
        self.assertEqual(self.query_db('SELECT state FROM weekly_tasks WHERE task_id=?', self.task_id), [('pending',)])
        self.assertEqual(self.reports(), 0)

    def test_e2e_05_multi_turn_selection(self):
        employee = self.page('02')
        first, _ = self.send(employee, '回報 ' + self.task_id)
        self.assertTrue(first.get('suggestions'))
        self.send(employee, '今天已完成哪些任務？')
        draft, _ = self.send(employee, '健康')
        self.assertEqual(draft['command']['task_id'], self.task_id)
        self.assertEqual(draft['command']['result'], 'healthy')
        self.assertEqual(self.reports(), 0)

    def test_e2e_06_confirm_exactly_one_report(self):
        self.apply_draft(self.page('02'))
        self.assertEqual(self.query_db('SELECT state FROM weekly_tasks WHERE task_id=?', self.task_id), [('done',)])

    def test_e2e_07_cancel_draft_without_report(self):
        employee = self.page('02')
        draft, card = self.make_draft(employee)
        cancelled = self.decide(employee, card, draft['draft_id'], '取消')
        self.assertEqual(cancelled['status'], 'cancelled')
        self.assertEqual(self.reports(), 0)
        self.assertEqual(self.query_db('SELECT status FROM ai_report_drafts WHERE draft_id=?', draft['draft_id']),
                         [('cancelled',)])

    def test_e2e_08_query_real_followup(self):
        child = self.apply_draft(self.page('02'))['followups'][0]['task_id']
        manager = self.page('01')
        turn, _ = self.send(manager, '任務依賴 ' + self.task_id)
        self.assertIn(child, turn['answer']['answer'])
        self.assertEqual(self.query_db('SELECT child_id FROM weekly_report_dependencies WHERE parent_id=?', self.task_id),
                         [(child,)])

    def place_from_pool(self, manager, task_id, *, derived):
        day = self.query_db('SELECT earliest FROM weekly_tasks WHERE task_id=?', task_id)[0][0]
        day = max(self.day, day)
        with closing(sqlite3.connect(self.db_path, timeout=15)) as db, db:
            db.execute("""INSERT OR REPLACE INTO staff_daily_shifts VALUES
                (?, ?, 1, '08:00','17:00','12:00','13:00',0,8)""", (self.staff, day))
        manager.goto(ORIGIN + '/resources')
        manager.get_by_label('搜尋任務').fill(self.name)
        if derived:
            manager.get_by_role('button', name=re.compile(r'^衍生任務')).click()
        label = '傷病治療' if derived else '健康狀態待確認'
        manager.locator('.weekly-pool button').filter(has_text=self.name).filter(has_text=label).click()
        manager.get_by_label('指派員工').select_option(str(self.staff))
        manager.get_by_label('指派日期').fill(day)
        manager.get_by_label('開始時間').fill('09:30')
        with manager.expect_response(lambda r: unquote(r.url).endswith('/' + task_id + '/placement')) as moved:
            manager.get_by_role('button', name='儲存指派').click()
        self.assertEqual(moved.value.status, 200, moved.value.text())
        placement = self.query_db('SELECT staff_id,day,start,quarters FROM weekly_tasks WHERE task_id=?', task_id)
        self.assertEqual(placement[0][:3], (self.staff, day, 38))
        self.assertGreater(placement[0][3], 0)
        return day

    def test_e2e_09_manager_assigns_from_pool(self):
        manager = self.page('01')
        self.api(manager, 'PATCH', '/api/schedule/tasks/' + self.task_id + '/placement',
                 {'staff_id': None})
        self.place_from_pool(manager, self.task_id, derived=False)

    def test_n3_chat_error_preserves_input_and_clear_requires_confirmation(self):
        for password in ('01','02'):
            with self.subTest(role=password):
                page=self.page(password,mobile=True)
                question='第一次使用'
                field=page.get_by_label('輸入問題')
                page.route('**/api/agent/chat',lambda route:route.fulfill(status=503,content_type='application/json',body='{"detail":"測試連線失敗"}'))
                field.fill(question)
                page.get_by_role('button',name='送出',exact=True).click()
                expect(page.get_by_role('alert').filter(has_text='測試連線失敗')).to_be_visible()
                expect(field).to_have_value(question)
                page.unroute('**/api/agent/chat')
                self.send(page,question)
                page.get_by_role('button',name='清除對話',exact=True).click()
                expect(page.get_by_role('group',name='確認清除對話')).to_be_visible()
                expect(page.get_by_role('button',name='保留對話')).to_be_focused()
                page.keyboard.press('Escape')
                expect(page.get_by_role('group',name='確認清除對話')).to_have_count(0)
                expect(page.get_by_role('dialog',name='收容所助理')).to_be_visible()
                expect(page.get_by_role('button',name='清除對話',exact=True)).to_be_focused()
                page.keyboard.press('Enter')
                expect(page.get_by_role('button',name='保留對話')).to_be_focused()
                page.get_by_role('button',name='保留對話').click()
                expect(page.get_by_role('button',name='清除對話',exact=True)).to_be_focused()
                expect(page.locator('.chat-turn')).not_to_have_count(0)
                page.get_by_role('button',name='清除對話',exact=True).click()
                page.get_by_role('button',name='確認清除').click()
                expect(page.locator('.chat-turn')).to_have_count(0)
                expect(field).to_be_focused()
                page.keyboard.press('Escape')
                expect(page.get_by_role('button',name='收容所助理')).to_be_focused()
                self.assertEqual(self.reports(),0)

    def test_n3_named_control_groups_and_pressed_states(self):
        for mobile in (False,True):
            with self.subTest(mobile=mobile):
                manager=self.page('01',mobile=mobile)
                manager.keyboard.press('Escape')
                manager.goto(ORIGIN+'/resources')
                pool=manager.get_by_role('group',name='任務類別')
                expect(pool).to_be_visible()
                pending=pool.get_by_role('button',name=re.compile('未指派'))
                derived=pool.get_by_role('button',name=re.compile('衍生任務'))
                expect(pending).to_have_attribute('aria-pressed','true')
                derived.focus()
                manager.keyboard.press('Enter')
                expect(derived).to_have_attribute('aria-pressed','true')
                expect(pending).to_have_attribute('aria-pressed','false')
                expect(manager.get_by_role('group',name='全員資源概況')).to_be_visible()
                employee=self.page('02',mobile=mobile)
                employee.keyboard.press('Escape')
                filters=employee.get_by_role('group',name='篩選照護任務')
                expect(filters).to_be_visible()
                all_tasks=filters.get_by_role('button',name='全部',exact=True)
                done=filters.get_by_role('button',name='已完成',exact=True)
                expect(all_tasks).to_have_attribute('aria-pressed','true')
                done.focus()
                employee.keyboard.press('Enter')
                expect(done).to_have_attribute('aria-pressed','true')
                expect(all_tasks).to_have_attribute('aria-pressed','false')
                self.assertEqual(self.reports(),0)

    def test_n3_mobile_assistant_dock_preserves_bottom_content_and_focus(self):
        for password in ('01', '02'):
            page=self.page(password,mobile=True)
            page.keyboard.press('Escape')
            launcher=page.get_by_role('button',name='收容所助理')
            expect(launcher).to_be_focused()
            for width in (320,360,390,412,430):
                with self.subTest(password=password,width=width):
                    page.set_viewport_size({'width':width,'height':844})
                    page.goto(ORIGIN+'/animals')
                    expect(launcher).to_be_visible()
                    expect(launcher).to_have_attribute('aria-expanded','false')
                    expect(launcher).to_have_attribute('aria-controls','shelter-chat-dialog')
                    pager=page.get_by_role('navigation',name='動物列表分頁')
                    expect(pager).to_be_visible(timeout=60000)
                    label=pager.get_by_role('status')
                    pages=int(label.inner_text().split('/')[1].strip().split()[0])
                    if pages>1:
                        page.goto(ORIGIN+'/animals?offset='+str((pages-1)*12))
                        expect(label).to_have_text(f'第 {pages} / {pages} 頁',timeout=60000)
                    last=page.locator('.ux-animal-cards .ux-animal-card > a').last
                    expect(last).to_be_visible(timeout=60000)
                    last.scroll_into_view_if_needed()
                    last.focus()
                    expect(last).to_be_focused()
                    layout=page.evaluate("""() => {
                        const b=document.querySelector('.chat-launcher'),m=document.querySelector('.main-column');
                        const r=b.getBoundingClientRect(),s=m.getBoundingClientRect();
                        return {mainBottom:s.bottom,launcherTop:r.top,height:r.height,
                            position:getComputedStyle(b).position,width:r.width,right:r.right,viewport:innerWidth,
                            hit:b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))};
                    }""")
                    self.assertLessEqual(layout['mainBottom'],layout['launcherTop']+0.5,layout)
                    self.assertGreaterEqual(layout['height'],44)
                    self.assertNotEqual(layout['position'],'fixed')
                    self.assertLess(layout['width'],layout['viewport']*0.8,layout)
                    self.assertLessEqual(layout['right'],layout['viewport']+1,layout)
                    self.assertTrue(layout['hit'],layout)
                    self.assertTrue(last.evaluate("""e=>{const r=e.getBoundingClientRect();
                        return e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));}"""))
                    href=last.get_attribute('href')
                    self.assertTrue(href.startswith('/animals/'))
                    last.click()
                    expect(page).to_have_url(ORIGIN+href)
                    launcher.click()
                    expect(page.get_by_role('dialog',name='收容所助理')).to_be_visible()
                    expect(page.locator('.chat-launcher')).to_have_attribute('aria-expanded','true')
                    page.keyboard.press('Escape')
                    expect(launcher).to_have_attribute('aria-expanded','false')
                    expect(launcher).to_be_focused()
            self.assertEqual(self.reports(),0)

    def test_n3_chat_queued_close_preserves_new_keyboard_focus(self):
        for mobile in (False, True):
            with self.subTest(mobile=mobile):
                page = self.page('02', mobile=mobile)
                # Login can open the modal before the care view renders.
                # Require its exact DOM prerequisites before reproducing the race.
                expect(page.locator('#shelter-chat-dialog[open]')).to_have_count(1)
                filter_button = page.locator('[aria-label="篩選照護任務"] button').filter(
                    has_text=re.compile(r'^\s*已完成\s*$'))
                expect(filter_button).to_have_count(1, timeout=30000)
                # Native close queues the close event. Move focus in the same
                # browser task, before that event, to reproduce the race.
                page.evaluate("""() => new Promise((resolve, reject) => {
                    const dialog = document.querySelector('#shelter-chat-dialog');
                    const filter = [...document.querySelectorAll('[aria-label="篩選照護任務"] button')]
                        .find(button => button.textContent.trim() === '已完成');
                    if (!dialog?.open || !filter) { reject(new Error('Missing open dialog or care filter')); return; }
                    dialog.addEventListener('close', () => resolve(), {once: true});
                    dialog.close();
                    filter.focus();
                })""")
                filters = page.get_by_role('group', name='篩選照護任務')
                done = filters.get_by_role('button', name='已完成', exact=True)
                expect(done).to_be_focused()
                page.keyboard.press('Enter')
                expect(done).to_have_attribute('aria-pressed', 'true')
                expect(filters.get_by_role('button', name='全部', exact=True)).to_have_attribute('aria-pressed', 'false')
                self.assertEqual(self.reports(), 0)

    def test_n3_animal_form_localized_and_camera_cancel(self):
        page=self.page('01',mobile=True)
        page.goto(ORIGIN+'/animals/new')
        expect(page.get_by_role('combobox',name='種類',exact=True)).to_have_value('dog')
        expect(page.get_by_role('combobox',name='種類',exact=True).locator('option:checked')).to_have_text('犬')
        expect(page.get_by_role('combobox',name='疫苗施打',exact=True)).to_have_value('unknown')
        trigger=page.get_by_role('button',name='手機拍照',exact=True)
        trigger.click()
        modal=page.get_by_role('dialog',name='手機相機')
        expect(modal).to_be_focused()
        page.keyboard.press('Escape')
        expect(modal).to_have_count(0)
        expect(trigger).to_be_focused()
        self.assertEqual(self.reports(),0)

    def test_n3_navigation_landmarks_and_role(self):
        for password, mobile in [('01', True), ('02', False)]:
            with self.subTest(password=password):
                page = self.page(password, mobile=mobile)
                page.goto(ORIGIN)
                nav = page.get_by_role('navigation', name='主要導覽')
                expect(nav).to_be_visible()
                main = page.locator('#main-content')
                skip = page.get_by_role('link', name='跳至主要內容')
                skip.focus()
                page.keyboard.press('Enter')
                expect(main).to_be_focused()
                animals = nav.get_by_role('link', name='動物列表')
                animals.click()
                expect(animals).to_have_attribute('aria-current', 'page')
                expect(main).to_be_focused()
                expect(page).to_have_title(re.compile('動物列表'))
                resources = nav.get_by_role('link', name='資源配置')
                expect(resources).to_have_count(1 if password=='01' else 0)
                if password=='01':
                    expect(resources).to_have_text('資源配置')
                else:
                    expect(page.get_by_role('button', name='登出 · 照護人員 02')).to_be_visible()
                    self.api(page, 'GET', '/api/schedule/overview', expected=403)

    def test_preview_dashboard_and_mobile_navigation_drawer(self):
        manager = self.page('01', mobile=True)
        manager.keyboard.press('Escape')
        overview = self.api(manager, 'GET', '/api/schedule/overview')
        week = self.api(manager, 'GET', '/api/schedule/week?week=' + overview['date'] + '&rolling=true')
        amendments = self.api(manager, 'GET', '/api/schedule/amendments')
        today = [t for t in week['tasks'] if t['day'] == overview['date'] and t['state'] != 'cancelled']
        done = sum(t['state'] == 'done' for t in today)
        pending = sum(a['status'] in ('pending', 'awaiting_impact') for a in amendments)
        expect(manager.get_by_role('heading', name='營運總覽', exact=True)).to_be_visible()
        cards = manager.locator('.shelter-stat-card')
        expect(cards).to_have_count(4)
        for card, value in zip(cards.all(), (overview['current_count'], len(today), pending, overview['open_issues'])):
            expect(card.locator(':scope > strong')).to_have_text(str(value))
        expect(manager.get_by_role('progressbar', name='今日照護任務完成進度')).to_have_attribute('value', str(done))
        expect(cards.locator('.shelter-stat-arrow')).to_have_count(4)
        expect(manager.get_by_role('heading', name='即時資源概況', exact=True)).to_have_count(0)
        expect(manager.get_by_role('heading', name='待處理事項', exact=True)).to_have_count(0)
        expect(manager.get_by_role('heading', name='最近建檔', exact=True)).to_be_visible()
        if overview['capacity'] > 0:
            occupancy = manager.get_by_role('progressbar', name='收容容量使用率')
            expect(occupancy).to_have_attribute('max', str(overview['capacity']))
            expect(occupancy).to_have_attribute('value', str(min(overview['current_count'], overview['capacity'])))
            self.assertTrue(manager.evaluate("""() => {
                const banners = [...document.querySelectorAll('.shelter-progress-banner')];
                const stats = document.querySelector('.shelter-stat-grid');
                return banners.length === 2 &&
                    Boolean(banners[0].compareDocumentPosition(stats) & Node.DOCUMENT_POSITION_FOLLOWING) &&
                    Boolean(stats.compareDocumentPosition(banners[1]) & Node.DOCUMENT_POSITION_FOLLOWING);
            }"""))
        expect(manager.get_by_role('heading', name='本週照護任務', exact=True)).to_have_count(0)
        expect(manager.get_by_role('heading', name='最近建檔', exact=True)).to_be_visible()
        expect(manager.get_by_role('group', name='七天照護任務數')).to_have_count(0)
        manager.get_by_text('今日任務清單',exact=True).click()
        expect(manager.get_by_role('region',name='今日任務清單').get_by_role('link')).to_have_count(len(today))
        recent = self.api(manager, 'GET', '/api/animals/page?sort=intake&page_size=3')
        expect(manager.locator('.shelter-recent-row')).to_have_count(len(recent['items']))
        for row, animal in zip(manager.locator('.shelter-recent-row').all(), recent['items']):
            expect(row).to_have_attribute('href', '/animals/'+str(animal['id']))
        for width in (320, 360, 390):
            with self.subTest(width=width):
                manager.set_viewport_size({'width':width,'height':844})
                nav = manager.get_by_role('navigation', name='主要導覽')
                expect(nav).to_be_visible()
                expect(nav.get_by_role('link')).to_have_count(4)
                more = nav.get_by_role('button', name='更多')
                more.click()
                drawer = manager.get_by_role('dialog', name='工作空間')
                expect(drawer).to_be_visible()
                expect(drawer.get_by_role('navigation', name='完整導覽').get_by_role('link')).to_have_count(7)
                expect(drawer.get_by_role('link', name='員工設定')).to_be_visible()
                manager.keyboard.press('Escape')
                expect(drawer).not_to_be_visible()
                expect(more).to_be_focused()
                self.assertTrue(manager.evaluate("""() => {
                    const nav = document.querySelector('.shelter-bottom-nav').getBoundingClientRect();
                    const main = document.querySelector('.main-column').getBoundingClientRect();
                    const chat = document.querySelector('.chat-launcher').getBoundingClientRect();
                    const tabs = [...document.querySelectorAll('.shelter-bottom-nav .shelter-bottom-item')];
                    return main.bottom <= chat.top + 1 && chat.bottom <= nav.top + 1 &&
                        nav.left <= 1 && nav.right >= innerWidth - 1 &&
                        tabs.length === 5 && tabs.every(t => {const r=t.getBoundingClientRect();return r.width >= 44 && r.height >= 44;}) &&
                        nav.bottom <= innerHeight + 1 && document.documentElement.scrollWidth <= innerWidth + 1;
                }"""))
        manager.get_by_role('navigation', name='主要導覽').get_by_role('button', name='更多').click()
        manager.get_by_role('dialog', name='工作空間').get_by_role('link', name='員工設定').click()
        expect(manager.get_by_role('heading', name='員工設定', exact=True)).to_be_visible()
        expect(manager.get_by_role('dialog', name='工作空間')).not_to_be_visible()
        expect(manager.locator('#main-content')).to_be_focused()
        manager.get_by_role('navigation', name='主要導覽').get_by_role('link', name='資源配置').click()
        expect(manager.get_by_role('heading', name='資源配置', exact=True)).to_be_visible()
        expect(manager.locator('.weekly-calendar')).to_be_visible(timeout=60000)
        expect(manager.locator('.shelter-resource-metric')).to_have_count(4)
        requests = self.api(manager, 'GET', '/api/schedule/amendments')
        pending_metric = manager.locator('.shelter-resource-metric').filter(has=manager.get_by_text('待審核', exact=True))
        expect(pending_metric.locator('strong')).to_have_text(str(sum(a['status'] in ('pending', 'awaiting_impact') for a in requests)))
        manager.get_by_role('navigation', name='主要導覽').get_by_role('link', name='動物列表', exact=True).click()
        expect(manager.get_by_role('heading', name='動物列表', exact=True)).to_be_visible()
        for width in (320, 360, 390, 768, 1024, 1280, 1440):
            with self.subTest(filter_width=width):
                manager.set_viewport_size({'width': width, 'height': 844})
                self.assertTrue(manager.evaluate("""() => {
                    const labels = [...document.querySelectorAll('.shelter-animal-filters > label:not(.shelter-animal-search)')];
                    if (labels.length !== 4) return false;
                    const boxes = labels.map(e => e.getBoundingClientRect());
                    const near = (a,b) => Math.abs(a-b) <= 2;
                    const equalWidths = boxes.every(b => near(b.width,boxes[0].width));
                    const equalHeights = boxes.every(b => near(b.height,boxes[0].height));
                    const search = document.querySelector('.shelter-animal-searchbar input').getBoundingClientRect();
                    const clear = document.querySelector('.shelter-animal-searchbar button').getBoundingClientRect();
                    return near(search.bottom, clear.bottom) && clear.left >= search.right - 1 && equalWidths && equalHeights &&
                        (innerWidth <= 680 ? near(boxes[0].top,boxes[1].top) && near(boxes[2].top,boxes[3].top) &&
                            boxes[2].top > boxes[0].top && near(boxes[0].left,boxes[2].left) && near(boxes[1].left,boxes[3].left) :
                            boxes.every(b => near(b.top,boxes[0].top))) &&
                        document.documentElement.scrollWidth <= innerWidth + 1;
                }"""))
        staff = self.page('02', mobile=True)
        staff.keyboard.press('Escape')
        staff.get_by_role('navigation', name='主要導覽').get_by_role('button', name='更多').click()
        drawer = staff.get_by_role('dialog', name='工作空間')
        expect(drawer.get_by_role('navigation', name='完整導覽').get_by_role('link')).to_have_count(2)
        expect(drawer.get_by_role('link', name='員工設定')).to_have_count(0)
        expect(drawer.get_by_role('link', name='領養', exact=True)).to_have_count(0)
        staff.keyboard.press('Escape')
        self.api(staff, 'GET', '/api/schedule/overview', expected=403)
        self.assertEqual(self.reports(), 0)

    def test_adoption_readiness_role_and_reflow(self):
        manager = self.page('01')
        before = self.query_db('SELECT id, is_active, health_status, sterilized FROM animals ORDER BY id')
        # Login opens the modal chat; close via its real accessible control before navigating.
        if manager.locator('#shelter-chat-dialog').is_visible():
            manager.get_by_role('button', name='關閉聊天').click()
        nav = manager.get_by_role('navigation', name='主要導覽')
        nav.get_by_role('link', name='領養', exact=True).click()
        expect(manager.get_by_role('heading', name='領養', exact=True)).to_be_visible()
        expect(manager.get_by_role('alert').filter(has_text='領養速度問卷')).to_be_visible()
        for width in (320, 360, 390, 768, 1024, 1280, 1440):
            with self.subTest(width=width):
                manager.set_viewport_size({'width':width,'height':900})
                expect(manager.get_by_role('button', name='重新檢查')).to_be_visible()
                self.assertTrue(manager.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'))
                self.assertTrue(manager.locator('#main-content').evaluate('(e) => e.scrollWidth <= e.clientWidth + 1'))
        self.api(manager, 'GET', '/api/adoption/questionnaire', expected=503)
        payload = {'questionnaire_version':'unverified','answers':{'item':3}}
        self.api(manager, 'POST', '/api/adoption/recommendations', payload, expected=503)
        employee = self.page('02')
        expect(employee.get_by_role('navigation', name='主要導覽').get_by_role('link', name='領養', exact=True)).to_have_count(0)
        employee.goto(ORIGIN + '/adoption')
        expect(employee.get_by_role('heading', name='領養', exact=True)).to_have_count(0)
        self.api(employee, 'GET', '/api/adoption/questionnaire', expected=403)
        self.api(employee, 'POST', '/api/adoption/recommendations', payload, expected=403)
        response = employee.request.get(ORIGIN + '/api/adoption/questionnaire')
        self.assertEqual(response.status,401)
        self.assertEqual(self.query_db('SELECT id, is_active, health_status, sterilized FROM animals ORDER BY id'), before)

    def test_n3_animal_filters_and_exit_cancel(self):
        manager = self.page('01', mobile=True)
        manager.goto(ORIGIN + '/animals')
        pager=manager.get_by_role('navigation',name='動物列表分頁')
        expect(pager).to_be_visible(timeout=60000)
        pages=int(pager.get_by_role('status').inner_text().split('/')[1].strip().split()[0])
        expect(manager.locator('.ux-animal-card')).to_have_count(12)
        self.assertGreater(pages,1)
        first=manager.locator('.ux-animal-card a').first.get_attribute('href')
        pager.get_by_role('button',name='下一頁').click()
        expect(pager.get_by_role('status')).to_have_text(f'第 2 / {pages} 頁',timeout=60000)
        self.assertNotEqual(manager.locator('.ux-animal-card a').first.get_attribute('href'),first)
        manager.get_by_label('搜尋名稱或編號').fill(self.name)
        expect(pager.get_by_role('status')).to_have_text('第 1 / 1 頁',timeout=60000)
        card = manager.locator('.ux-animal-card').filter(has_text=self.name)
        expect(card).to_be_visible()
        expect(manager.get_by_role('status').filter(has_text='目前符合 1 隻')).to_be_visible()
        card.get_by_role('link').click()
        expect(manager.get_by_role('navigation', name='主要導覽').get_by_role('link', name='動物列表')).to_have_attribute('aria-current','page')
        expect(manager).to_have_title(re.compile('動物詳細資料'))
        manager.get_by_role('link', name='← 返回動物列表').click()
        expect(manager.get_by_label('搜尋名稱或編號')).to_have_value(self.name)
        expect(card.locator('summary')).to_have_count(0)
        trigger = card.get_by_role('button', name=re.compile('登記離所'))
        trigger.click()
        dialog = manager.get_by_role('dialog', name='登記離所')
        expect(dialog).to_be_visible()
        expect(dialog.get_by_role('button', name='確認離所')).to_be_disabled()
        manager.keyboard.press('Escape')
        expect(dialog).to_have_count(0)
        expect(trigger).to_be_focused()
        self.assertEqual(self.query_db('SELECT is_active FROM animals WHERE id=?',self.animal),[(1,)])
        manager.get_by_role('button', name=re.compile('^清除篩選')).click()
        expect(manager.get_by_label('搜尋名稱或編號')).to_have_value('')

    def test_n3_mobile_assignment_selection_and_focus(self):
        manager = self.page('01', mobile=True)
        self.api(manager, 'PATCH', '/api/schedule/tasks/' + self.task_id + '/placement',
                 {'staff_id': None})
        with closing(sqlite3.connect(self.db_path, timeout=15)) as db, db:
            db.execute("""INSERT OR REPLACE INTO staff_daily_shifts VALUES
                (?, ?, 1, '08:00','17:00','12:00','13:00',0,8)""", (self.staff, self.day))
        manager.goto(ORIGIN + '/resources')
        manager.get_by_label('搜尋任務').fill(self.name)
        task = manager.locator('.weekly-pool button').filter(has_text=self.name).filter(has_text='健康狀態待確認')
        task.click()
        sheet = manager.get_by_role('region', name='任務詳細資料')
        expect(sheet).to_be_visible()
        expect(task).to_have_attribute('aria-pressed', 'true')
        expect(sheet.get_by_role('button', name='儲存指派')).to_be_disabled()
        sheet.get_by_role('button', name='取消選取').click()
        expect(sheet).to_have_count(0)
        expect(task).to_be_focused()
        expect(task).to_have_attribute('aria-pressed', 'false')
        self.assertEqual(self.query_db('SELECT staff_id FROM weekly_tasks WHERE task_id=?', self.task_id), [(None,)])
        task.click()
        sheet.get_by_label('指派員工').select_option(str(self.staff))
        sheet.get_by_label('指派日期').select_option(self.day)
        sheet.get_by_label('可用時段').select_option('09:30')
        expect(sheet.get_by_role('button', name='儲存指派')).to_be_enabled()
        output = os.environ.get('CHATBOT_E2E_ARTIFACT_DIR')
        if output:
            sheet.screenshot(path=str(Path(output) / 'n3-mobile-assignment.png'), animations='disabled')
        with manager.expect_response(lambda r: unquote(r.url).endswith('/' + self.task_id + '/placement')) as moved:
            sheet.get_by_role('button', name='儲存指派').click()
        self.assertEqual(moved.value.status, 200, moved.value.text())
        self.assertEqual(self.query_db('SELECT staff_id,day,start FROM weekly_tasks WHERE task_id=?', self.task_id),
                         [(self.staff, self.day, 38)])
        expect(sheet).to_have_count(0)

    def test_v7_assignment_preview_rejection_and_lost_response(self):
        """Real app regression; route interruption only on disposable fixture requests."""
        manager=self.page('01',mobile=True)
        endpoint='/api/schedule/tasks/'+self.task_id+'/placement'
        with closing(sqlite3.connect(self.db_path,timeout=15)) as db,db:
            db.execute("""INSERT OR REPLACE INTO staff_daily_shifts VALUES
                (?, ?, 1, '08:00','17:00','12:00','13:00',0,8)""",(self.staff,self.day))
        for mode in ('preview_block','drop_before','drop_after'):
            with self.subTest(mode=mode):
                self.api(manager,'PATCH',endpoint,{'staff_id':None})
                manager.goto(ORIGIN+'/resources')
                manager.get_by_label('搜尋任務').fill(self.name)
                task=manager.locator('.weekly-pool button').filter(has_text=self.name).filter(has_text='健康狀態待確認')
                expect(task).to_be_visible()
                task.click()
                sheet=manager.get_by_role('region',name='任務詳細資料')
                sheet.get_by_label('指派員工').select_option(str(self.staff))
                sheet.get_by_label('指派日期').select_option(self.day)
                sheet.get_by_label('可用時段').select_option('09:30')
                button=sheet.get_by_role('button',name='儲存指派')
                expect(button).to_be_enabled()
                counts={'preview':0,'write':0}
                def preview_route(route):
                    counts['preview']+=1
                    if mode=='preview_block':
                        route.fulfill(status=200,json={'application_available':False,'blockers':[{'reason':'測試預覽阻擋'}],'preview_version':'unused'})
                    else:route.continue_()
                def write_route(route):
                    counts['write']+=1
                    if mode=='drop_after':
                        response=route.fetch()
                        self.assertEqual(response.status,200,response.text())
                    route.abort('failed')
                manager.route('**'+endpoint+'-preview',preview_route)
                manager.route('**'+endpoint,write_route)
                try:
                    button.click()
                    expected='指派未儲存' if mode=='preview_block' else '指派結果尚未確認'
                    expect(manager.get_by_role('status').filter(has_text=expected)).to_be_visible(timeout=30000)
                    # Wait for the refresh and mutation lock to finish before checking the pool.
                    expect(manager.get_by_label('排程日期',exact=True)).to_be_enabled(timeout=30000)
                    expected_placement=[(self.staff,self.day,38)] if mode=='drop_after' else [(None,None,None)]
                    self.assertEqual(self.query_db('SELECT staff_id,day,start FROM weekly_tasks WHERE task_id=?',self.task_id),expected_placement)
                    expect(task).to_have_count(0 if mode=='drop_after' else 1)
                    self.assertEqual(counts,{'preview':1,'write':0 if mode=='preview_block' else 1})
                finally:
                    manager.unroute('**'+endpoint+'-preview',preview_route)
                    manager.unroute('**'+endpoint,write_route)

    def test_n3_caregiver_report_keyboard_cancel(self):
        employee = self.page('02', mobile=True)
        employee.goto(ORIGIN)
        mode=employee.get_by_role('group',name='當日顯示方式')
        listing=employee.get_by_role('region',name='當日快速回報')
        calendar=employee.get_by_role('region',name='排程時間表')
        expect(listing).to_be_visible(timeout=60000)
        expect(mode.get_by_role('button',name='任務清單')).to_have_attribute('aria-pressed','true')
        expect(calendar).to_have_count(0)
        for width in (320,360,390,412,430):
            with self.subTest(width=width):
                employee.set_viewport_size({'width':width,'height':844})
                mode.get_by_role('button',name='時間軸').click()
                expect(calendar).to_be_visible()
                expect(mode.get_by_role('button',name='時間軸')).to_have_attribute('aria-pressed','true')
                expect(listing).to_have_count(0)
                event=calendar.locator('.weekly-event--three-lines').filter(has_text=self.name)
                expect(event).to_be_visible()
                self.assertTrue(calendar.evaluate("""el=>{const r=el.getBoundingClientRect();
                    return r.left>=-1&&r.right<=innerWidth+1&&el.scrollWidth<=el.clientWidth+1;}"""))
                self.assertAlmostEqual(event.evaluate('el=>el.getBoundingClientRect().height'),62,delta=1)
                event.click()
                details=employee.get_by_role('region',name='照護任務詳細資料')
                expect(details).to_be_visible()
                expect(details.get_by_role('button',name='填寫回報',exact=True)).to_be_visible()
                details.get_by_role('button',name='關閉',exact=True).click()
                mode.get_by_role('button',name='任務清單').click()
                expect(listing).to_be_visible()
                expect(calendar).to_have_count(0)
        employee.set_viewport_size({'width':390,'height':844})
        card = employee.locator('.mobile-task-list .staff-care-card').filter(has_text=self.name)
        trigger = card.get_by_role('button', name='填寫回報', exact=True)
        trigger.click()
        dialog = employee.get_by_role('dialog', name='任務回報')
        expect(dialog).to_be_focused()
        dialog.press('Shift+Tab')
        expect(dialog.get_by_role('button', name='取消回報')).to_be_focused()
        employee.keyboard.press('Tab')
        self.assertTrue(dialog.evaluate('(el) => el.contains(document.activeElement)'))
        employee.keyboard.press('Escape')
        expect(dialog).to_have_count(0)
        expect(trigger).to_be_focused()
        self.assertEqual(self.reports(), 0)

    def test_n3_accessibility_tree_modal_isolation(self):
        """Inspect Chromium's actual accessibility tree, not screen reader speech."""
        def snapshot(page):
            session=page.context.new_cdp_session(page)
            try:
                session.send('Accessibility.enable')
                return [(n.get('role',{}).get('value'),n.get('name',{}).get('value'),
                         {p['name']:p['value'].get('value') for p in n.get('properties',[])})
                        for n in session.send('Accessibility.getFullAXTree')['nodes']
                        if not n.get('ignored')]
            finally:
                session.detach()

        def find(nodes,role,name):
            return [properties for r,n,properties in nodes if r==role and n==name]

        employee=self.page('02',mobile=True)
        chat=employee.get_by_role('dialog',name='收容所助理')
        field=chat.get_by_role('textbox',name='輸入問題')
        field.focus()
        expect(field).to_be_focused()
        tree=snapshot(employee)
        self.assertTrue(find(tree,'dialog','收容所助理')[0]['modal'])
        self.assertTrue(find(tree,'textbox','輸入問題')[0]['focused'])
        self.assertTrue(find(tree,'button','送出')[0]['disabled'])
        self.assertEqual(find(tree,'log','對話訊息')[0]['live'],'polite')
        self.assertFalse(find(tree,'navigation','主要導覽'))
        employee.keyboard.press('Escape')
        expect(employee.get_by_role('button',name='收容所助理')).to_be_focused()
        self.assertTrue(find(snapshot(employee),'navigation','主要導覽'))

        card=employee.locator('.mobile-task-list .staff-care-card').filter(has_text=self.name)
        trigger=card.get_by_role('button',name='填寫回報',exact=True)
        trigger.click()
        report=employee.get_by_role('dialog',name='任務回報')
        expect(report).to_be_focused()
        tree=snapshot(employee)
        self.assertTrue(find(tree,'dialog','任務回報')[0]['modal'])
        self.assertFalse(find(tree,'navigation','主要導覽'))
        self.assertTrue(employee.locator('#root').evaluate('(el)=>el.inert'))
        self.assertTrue(find(tree,'button','送出回報')[0]['disabled'])

        camera_trigger=report.get_by_role('button',name='手機拍照',exact=True)
        camera_trigger.click()
        camera=employee.get_by_role('dialog',name='手機相機')
        expect(camera).to_be_focused()
        tree=snapshot(employee)
        self.assertTrue(find(tree,'dialog','手機相機')[0]['modal'])
        self.assertFalse(find(tree,'dialog','任務回報'))
        self.assertFalse(find(tree,'navigation','主要導覽'))
        employee.keyboard.press('Escape')
        expect(camera).to_have_count(0)
        expect(camera_trigger).to_be_focused()
        tree=snapshot(employee)
        self.assertTrue(find(tree,'dialog','任務回報'))
        self.assertFalse(find(tree,'navigation','主要導覽'))
        employee.keyboard.press('Escape')
        expect(trigger).to_be_focused()
        self.assertFalse(employee.locator('#root').evaluate('(el)=>el.inert'))
        self.assertTrue(find(snapshot(employee),'navigation','主要導覽'))
        self.assertEqual(self.reports(),0)

    def test_e2e_10_assigned_followup_visible_to_caregiver(self):
        employee, manager = self.page('02'), self.page('01')
        child = self.apply_draft(employee)['followups'][0]['task_id']
        day = self.place_from_pool(manager, child, derived=True)
        employee.reload()
        employee.get_by_label('排程日期').fill(day)
        expect(employee.get_by_text(self.name, exact=False).first).to_be_visible()
        unrelated = self.page('03')
        self.api(unrelated, 'POST', '/api/schedule/tasks/' + child + '/report',
                 {'result': 'recovered'}, expected=403)

    def test_e2e_11_report_persists_clinical_state_and_provenance(self):
        employee = self.page('02', mobile=True)
        employee.get_by_role('button', name='關閉聊天').click()
        card = employee.locator('article.staff-care-card').filter(has_text=self.name)
        card.get_by_role('button', name='填寫回報', exact=True).click()
        form = employee.get_by_role('dialog', name='任務回報')
        form.get_by_role('button', name='受傷', exact=True).click()
        form.get_by_label('情況說明（選填）').fill('Native browser report')
        self.assertEqual(self.reports(), 0)
        endpoint = '/api/schedule/tasks/' + self.task_id + '/report'
        with employee.expect_response(lambda r: r.url.endswith(endpoint) and r.request.method == 'POST') as report:
            form.get_by_role('button', name='送出回報', exact=True).click()
        self.assertEqual(report.value.status, 200, report.value.text())
        self.assertEqual(self.reports(), 1)
        self.assertEqual(self.query_db('SELECT health_status FROM animals WHERE id=?', self.animal), [('injured',)])
        self.assertEqual(len(self.query_db('SELECT child_id FROM weekly_report_dependencies WHERE parent_id=?', self.task_id)), 1)

    def amendment_form(self, employee):
        self.apply_draft(employee)
        employee.reload()
        card = employee.locator('article.staff-care-card').filter(has_text=self.name)
        expect(card).to_be_visible()
        expect(card.get_by_role('button', name='收回回報', exact=True)).to_have_count(0)
        with employee.expect_response(lambda r: '/amendment-options' in r.url) as response:
            card.get_by_role('button', name='異常回報', exact=True).click()
        self.assertEqual(response.value.status, 200)
        form = employee.get_by_role('dialog', name='異常回報')
        expect(form.get_by_text('目前有效回報：', exact=False)).to_be_visible()
        expect(form.get_by_role('button', name='受傷', exact=True)).to_have_attribute('aria-pressed','true')
        expect(form.get_by_label('情況說明（選填）')).to_have_value('瀏覽器驗收')
        return form

    def submit_amendment_ui(self, employee, form):
        form.get_by_label('情況說明（選填）').fill('browser amendment')
        form.get_by_label('異常原因').fill('browser reason')
        output = os.environ.get('CHATBOT_E2E_ARTIFACT_DIR')
        if output:
            form.screenshot(path=str(Path(output) / (self._testMethodName + '-employee-amendment.png')), animations='disabled')
        with employee.expect_response(lambda r: r.url.endswith('/amendments') and r.request.method=='POST') as response:
            form.get_by_role('button', name='送出審核申請').click()
        self.assertEqual(response.value.status, 200, response.value.text())
        self.assertEqual(self.reports(), 1)
        self.assertEqual(self.query_db('SELECT state FROM weekly_tasks WHERE task_id=?', self.task_id), [('done',)])
        return response.value.json()

    def manager_amendment(self, manager):
        manager.goto(ORIGIN + '/resources')
        manager.get_by_text('異常回報審核（', exact=False).click()
        review = manager.locator('[data-amendment-request]').filter(has_text=self.name)
        with manager.expect_response(lambda r:'/api/schedule/amendments/' in r.url and r.url.endswith('/preview') and r.request.method=='POST') as response:
            review.get_by_role('button', name='審核異常回報').click()
        self.assertEqual(response.value.status,200,response.value.text())
        detail = manager.get_by_role('dialog', name='異常回報審核詳細資料')
        expect(detail.get_by_role('button',name='分析衍生任務')).to_have_count(0)
        expect(detail.get_by_text('規則變更：', exact=False)).to_be_visible()
        return detail

    def test_mobile_amendment_composer_tracks_bound_slot(self):
        employee=self.page('02',mobile=True)
        self.apply_draft(employee)
        field=employee.get_by_label('輸入問題')
        first,_=self.send(employee,'異常回報 '+self.task_id)
        self.assertEqual(first['clarification']['slot'],'amendment_result')
        expect(field).to_have_attribute('placeholder','請輸入或選擇更正後的結果')
        ambiguous,_=self.send(employee,'牠其實是健康或受傷')
        self.assertEqual(ambiguous['clarification']['slot'],'amendment_result')
        chosen,_=self.send(employee,'牠其實是身體一切正常的')
        self.assertEqual(chosen['clarification']['slot'],'amendment_reason')
        expect(field).to_have_attribute('placeholder','請輸入更正原因，例如：原先誤按')
        draft,_=self.send(employee,'原先誤按')
        self.assertIn('尚未送出',draft['answer']['answer'])
        self.assertFalse(any(a['task_id']==self.task_id for a in self.api(employee,'GET','/api/schedule/amendments')))
        self.assertEqual(self.reports(),1)
        self.assertEqual(self.query_db('SELECT health_status FROM animals WHERE id=?',self.animal),[('injured',)])

    def test_e2e_12_amendment_cancel_has_no_business_effect(self):
        employee = self.page('02')
        form = self.amendment_form(employee)
        form.get_by_role('button', name='取消申請').click()
        self.assertFalse(any(a['task_id']==self.task_id for a in self.api(employee,'GET','/api/schedule/amendments')))
        self.assertEqual(self.reports(), 1)
        self.assertEqual(self.query_db('SELECT state FROM weekly_tasks WHERE task_id=?', self.task_id), [('done',)])

    def test_e2e_13_amendment_approval_through_ui(self):
        employee = self.page('02')
        request = self.submit_amendment_ui(employee,self.amendment_form(employee))
        manager = self.page('01')
        detail = self.manager_amendment(manager)
        for choice in detail.get_by_role('checkbox').all():
            choice.check()
        detail.get_by_label('審核備註').fill('browser approval')
        output = os.environ.get('CHATBOT_E2E_ARTIFACT_DIR')
        if output:
            detail.screenshot(path=str(Path(output) / (self._testMethodName + '-manager-amendment.png')), animations='disabled')
        with manager.expect_response(lambda r: r.url.endswith('/'+request['request_id']+'/apply')) as response:
            detail.get_by_role('button', name='批准並套用').click()
        self.assertEqual(response.value.status, 200, response.value.text())
        self.assertEqual(self.query_db('SELECT note FROM weekly_reports WHERE task_id=?', self.task_id), [('browser amendment',)])
        self.assertEqual(self.query_db('SELECT state FROM weekly_tasks WHERE task_id=?', self.task_id), [('done',)])
        self.assertEqual(self.reports(), 1)
        employee.reload()
        employee.get_by_text('我的異常回報（', exact=False).click()
        expect(employee.get_by_text('已批准', exact=False).first).to_be_visible()
        employee.get_by_role('button',name=re.compile('異常回報通知，')).click()
        notice=employee.locator('.notice-item').filter(has_text=self.name).filter(has_text='已批准')
        expect(notice).to_be_visible()
        with employee.expect_response(lambda r:'/amendment-notifications/' in r.url and r.url.endswith('/read')) as read:
            notice.get_by_role('button',name='標記已讀').click()
        self.assertEqual(read.value.status,200,read.value.text())
        expect(notice.get_by_role('button',name='標記已讀')).to_have_count(0)
        notice.get_by_role('button',name='關閉此異常回報通知').click()
        expect(notice).to_have_count(0)
        employee.reload()
        employee.get_by_role('button',name=re.compile('異常回報通知，')).click()
        expect(notice).to_have_count(0)
        self.assertEqual(self.reports(),1)

    def test_e2e_14_refuse_stale_amendment_preview_through_ui(self):
        employee = self.page('02')
        request = self.submit_amendment_ui(employee,self.amendment_form(employee))
        manager = self.page('01')
        detail = self.manager_amendment(manager)
        for choice in detail.get_by_role('checkbox').all():
            choice.check()
        detail.get_by_label('審核備註').fill('browser stale review')
        with closing(sqlite3.connect(self.db_path, timeout=15)) as db, db:
            db.execute('UPDATE weekly_tasks SET priority=priority+1 WHERE task_id=?', (self.task_id,))
        with manager.expect_response(lambda r: r.url.endswith('/'+request['request_id']+'/apply')) as response:
            detail.get_by_role('button', name='批准並套用').click()
        self.assertEqual(response.value.status, 409, response.value.text())
        self.assertEqual(self.query_db('SELECT note FROM weekly_reports WHERE task_id=?', self.task_id), [('瀏覽器驗收',)])
        detail.get_by_label('審核備註').fill('browser rejection')
        with manager.expect_response(lambda r: r.url.endswith('/'+request['request_id']+'/reject')) as response:
            detail.get_by_role('button', name='拒絕申請').click()
        self.assertEqual(response.value.status, 200, response.value.text())
        self.assertEqual(self.reports(), 1)
        self.assertEqual(self.query_db('SELECT state FROM weekly_tasks WHERE task_id=?', self.task_id), [('done',)])

    def test_e2e_amendment_health_result_cancels_only_pending_child(self):
        employee=self.page('02')
        form=self.amendment_form(employee)
        form.get_by_role('button',name='健康',exact=True).click()
        request=self.submit_amendment_ui(employee,form)
        child=self.query_db('SELECT child_id FROM weekly_report_dependencies WHERE parent_id=?',self.task_id)[0][0]
        self.assertEqual(self.query_db('SELECT state FROM weekly_tasks WHERE task_id=?',child),[('pending',)])
        manager=self.page('01')
        detail=self.manager_amendment(manager)
        for choice in detail.get_by_role('checkbox').all():choice.check()
        detail.get_by_role('combobox',name=re.compile('處理')).select_option('cancel')
        detail.get_by_label('審核備註').fill('核對原本誤按')
        output=os.environ.get('CHATBOT_E2E_ARTIFACT_DIR')
        if output:detail.screenshot(path=str(Path(output)/'amendment-result-cancel-preview.png'),animations='disabled')
        with manager.expect_response(lambda r:r.url.endswith('/'+request['request_id']+'/apply')) as response:
            detail.get_by_role('button',name='批准並套用').click()
        self.assertEqual(response.value.status,200,response.value.text())
        self.assertEqual(self.query_db('SELECT result FROM weekly_reports WHERE task_id=?',self.task_id),[('healthy',)])
        self.assertEqual(self.query_db('SELECT state FROM weekly_tasks WHERE task_id=?',self.task_id),[('done',)])
        self.assertEqual(self.query_db('SELECT state,staff_id,day,start FROM weekly_tasks WHERE task_id=?',child),[('cancelled',None,None,None)])
        self.assertEqual(self.reports(),1)

    def test_e2e_verified_vaccine_amendment_with_photo(self):
        with closing(sqlite3.connect(self.db_path, timeout=15)) as db, db:
            db.execute("UPDATE weekly_tasks SET label='疫苗施打',skill='health:veterinary' WHERE task_id=?",(self.task_id,))
            db.execute("UPDATE animals SET vaccinated='no' WHERE id=?",(self.animal,))
        employee=self.page('02')
        endpoint='/api/schedule/tasks/'+self.task_id
        self.api(employee,'POST',endpoint+'/report',{'result':'failed'})
        employee.reload()
        card=employee.locator('article.staff-care-card').filter(has_text=self.name)
        card.get_by_role('button',name='異常回報',exact=True).click()
        form=employee.get_by_role('dialog',name='異常回報')
        expect(form.get_by_role('button',name='失敗',exact=True)).to_have_attribute('aria-pressed','true')
        form.get_by_role('button',name='成功',exact=True).click()
        form.get_by_label('希望更正的日期（選填）').fill(self.day)
        form.get_by_label('證據參照（既有照片或紀錄編號，選填）').fill('isolated verified medical evidence')
        photo=BytesIO()
        Image.new('RGB',(48,48),'white').save(photo,format='JPEG')
        form.locator('input[type=file][multiple]').set_input_files({'name':'proof.jpg','mimeType':'image/jpeg','buffer':photo.getvalue()})
        expect(form.get_by_role('button',name='清除照片')).to_be_visible()
        opts=self.api(employee,'GET',endpoint+'/amendment-options')
        request=self.submit_amendment_ui(employee,form)
        self.assertEqual(len(request['photo_ids']),1)
        self.assertEqual(self.query_db('SELECT administered_date FROM vaccination_records WHERE animal_id=?',self.animal),[])
        manager=self.page('01')
        fact=next(f for f in self.api(manager,'GET','/api/schedule/care-facts') if f['task_id']==self.task_id)
        url='/api/schedule/care-facts/'+fact['fact_id']
        p=self.api(manager,'GET',url+'/preview')
        self.api(manager,'POST',url+'/review',{'decision':'verified_performed','reason':'核實原始證據',
            'evidence_reference':'isolated browser fixture','fingerprint':p['fingerprint'],'idempotency_key':uuid4().hex})
        detail=self.manager_amendment(manager)
        expect(detail.get_by_text('已核實醫療紀錄補登',exact=False)).to_be_visible()
        expect(detail.get_by_alt_text('異常回報佐證照片')).to_be_visible()
        for choice in detail.get_by_role('checkbox').all():choice.check()
        for choice in detail.get_by_role('combobox',name=re.compile('處理')).all():choice.select_option('cancel')
        detail.get_by_role('combobox',name=re.compile('新衍生任務')).select_option(index=1)
        detail.get_by_label('審核備註').fill('核實疫苗施作與日期')
        output=os.environ.get('CHATBOT_E2E_ARTIFACT_DIR')
        if output:detail.screenshot(path=str(Path(output)/'verified-vaccine-amendment-review.png'),animations='disabled')
        with manager.expect_response(lambda r:r.url.endswith('/'+request['request_id']+'/apply')) as response:
            detail.get_by_role('button',name='批准並套用').click()
        self.assertEqual(response.value.status,200,response.value.text())
        self.assertEqual(self.query_db('SELECT administered_date FROM vaccination_records WHERE animal_id=?',self.animal),[(self.day,)])
        self.assertEqual(self.query_db('SELECT result FROM weekly_report_instances WHERE report_id=?',opts['report_id']),[('failed',)])
        self.assertEqual(self.query_db('SELECT result FROM weekly_reports WHERE task_id=?',self.task_id),[('done',)])
        self.assertEqual(self.query_db('SELECT state FROM weekly_tasks WHERE task_id=?',self.task_id),[('done',)])

    def test_e2e_15_second_tab_cannot_apply_old_draft(self):
        first = self.page('02')
        session = first.evaluate("Object.fromEntries(['shelter_token','shelter_session'].map(k => [k,sessionStorage.getItem(k)]))")
        second = first.context.new_page()
        second.add_init_script(f'for (const [key,value] of Object.entries({json.dumps(session)})) sessionStorage.setItem(key,value);')
        second.goto(ORIGIN)
        second.get_by_role('button', name='收容所助理').click()
        expect(second.get_by_role('dialog')).to_be_visible()
        obsolete, _ = self.make_draft(first)
        with first.expect_request(lambda request: request.url.endswith('/api/agent/chat')) as sent:
            self.make_draft(first)
        sid = sent.value.post_data_json['session_id']
        self.apply_draft(second)
        self.api(first, 'POST', '/api/agent/report-drafts/' + obsolete['draft_id'],
                 {'session_id': sid, 'decision': 'confirm'}, expected=409)
        self.assertEqual(self.reports(), 1)

    def test_e2e_16_cross_role_handover_with_real_provenance(self):
        employee, manager = self.page('02'), self.page('01')
        child = self.apply_draft(employee)['followups'][0]['task_id']
        before, _ = self.send(manager, '哪些衍生任務尚未指派？')
        self.assertIn(child, before['answer']['answer'])
        day = self.place_from_pool(manager, child, derived=True)
        fresh = self.page('02')
        fresh.get_by_label('排程日期').fill(day)
        expect(fresh.get_by_text(self.name, exact=False).first).to_be_visible()
        after, _ = self.send(fresh, '任務來源 ' + child)
        self.assertIn('1 筆', after['answer']['answer'])

    def test_legacy_correction_api_cannot_change_completed_report(self):
        employee = self.page('02')
        self.apply_draft(employee)
        endpoint = '/api/schedule/tasks/' + self.task_id
        for role in (employee,self.page('01'),self.page('03')):
            self.api(role,'GET',endpoint+'/withdraw-preview?mode=correction',expected=409)
            self.api(role,'POST',endpoint+'/withdraw-report',{'mode':'correction','reason':'old client'},expected=409)
            self.api(role,'POST',endpoint+'/corrections',{'mode':'correction','reason':'old client'},expected=409)
        self.assertEqual(self.reports(),1)
        self.assertEqual(self.query_db('SELECT health_status FROM animals WHERE id=?',self.animal), [('injured',)])
        self.assertEqual(self.query_db('SELECT state FROM weekly_tasks WHERE task_id=?',self.task_id), [('done',)])

    def test_readmission_preserves_id_and_creates_new_stay(self):
        manager = self.page('01')
        self.api(manager, 'POST', f'/api/animals/{self.animal}/exit',
                 {'exit_date': self.day, 'exit_reason': 'adoption'})
        manager.goto(ORIGIN + '/animals/new')
        manager.get_by_label('離所動物編號').select_option(str(self.animal))
        manager.get_by_label('重新入所日期').fill(self.day)
        manager.get_by_role('button', name=f'以原編號重新入所 #{self.animal}').click()
        manager.wait_for_url(ORIGIN + f'/animals/{self.animal}')
        self.assertEqual(self.query_db('SELECT is_active,intake_date FROM animals WHERE id=?', self.animal),
                         [(1, self.day)])
        self.assertEqual(self.query_db('SELECT COUNT(*) FROM animal_stay_history WHERE animal_id=?', self.animal), [(1,)])

    def test_e2e_17_mobile_chat_layout_and_confirmation(self):
        employee = self.page('02', mobile=True)
        box = employee.get_by_role('dialog').bounding_box()
        viewport = employee.evaluate('innerWidth')
        self.assertGreater(box['width'], 0)
        self.assertGreaterEqual(box['x'], 0)
        self.assertLessEqual(box['x'] + box['width'], viewport + 1)
        self.apply_draft(employee)

    def test_cdx_incident_mobile_draft_requires_confirmation(self):
        employee = self.page('02', mobile=True)
        observation = self.name + '今天一直拉肚子'
        turn, card = self.send(employee, observation)
        self.assertEqual(turn['function_stage'], 'suggested')
        self.assertEqual(turn['clarification']['category'], 'health')
        card.get_by_role('button', name=re.compile('健康狀態待確認')).click()
        field = employee.get_by_label('輸入問題')
        expect(field).to_have_value('回報 ' + self.task_id)
        choices, card = self.send(employee, field.input_value())
        self.assertEqual(choices['clarification']['slot'], 'result')
        card.get_by_role('button', name=re.compile('生病')).click()
        turn, card = self.send(employee, field.input_value())
        self.assertEqual(turn['function_stage'], 'draft_prepared')
        expect(card.get_by_text('備註：' + observation)).to_be_visible()
        self.assertEqual(self.reports(), 0)
        draft = turn['command']
        self.assertEqual(self.decide(employee, card, draft['draft_id'], '確認執行')['status'], 'applied')
        self.assertEqual(self.query_db('SELECT note FROM weekly_reports WHERE task_id=?', self.task_id), [(observation,)])

    def test_e2e_18_offline_zero_provider_attempts(self):
        employee = self.page('02')
        before = self.query_db('SELECT COUNT(*) FROM llm_attempts')
        self.apply_draft(employee)
        self.assertEqual(self.query_db('SELECT COUNT(*) FROM llm_attempts'), before)

    def test_two_roles_cancel_and_confirm_report(self):
        manager, employee = self.page('01'), self.page('02', mobile=True)
        turn, _ = self.send(manager, self.name + ' 資料')
        self.assertIn(self.name, turn['answer']['answer'])
        draft, card = self.make_draft(employee)
        self.assertEqual(self.reports(), 0)
        self.assertEqual(self.decide(employee, card, draft['draft_id'], '取消')['status'], 'cancelled')
        self.assertEqual(self.reports(), 0)
        self.apply_draft(employee)
        self.assertEqual(self.query_db('SELECT health_status FROM animals WHERE id=?', self.animal), [('injured',)])
        self.assertEqual(len(self.query_db('SELECT child_id FROM weekly_report_dependencies WHERE parent_id=?', self.task_id)), 1)
        turn, _ = self.send(manager, '待指派照護任務')
        self.assertIn('answer', turn)

    def test_premerge_drag_preview_and_calendar_geometry(self):
        manager=self.page('01')
        self.api(manager,'PATCH','/api/schedule/tasks/'+self.task_id+'/placement',{'staff_id':None})
        with closing(sqlite3.connect(self.db_path,timeout=15)) as db,db:
            db.execute("""INSERT OR REPLACE INTO staff_daily_shifts VALUES
                (?, ?, 1, '08:00','17:00','12:00','13:00',0,8)""",(self.staff,self.day))
        manager.goto(ORIGIN+'/resources')
        manager.get_by_label('員工',exact=True).select_option(str(self.staff))
        manager.get_by_label('日曆檢視').select_option('week')
        manager.get_by_label('搜尋任務').fill('不存在的任務 '+uuid4().hex)
        expect(manager.get_by_text('沒有相符的待指派任務')).to_be_visible()
        expect(manager.get_by_role('region', name='待派工任務列表')).to_have_count(0)
        manager.get_by_label('搜尋任務').fill(self.name)
        task=manager.locator('.weekly-pool button').filter(has_text=self.name).filter(has_text='健康狀態待確認')
        expect(task).to_be_visible()
        self.assertTrue(manager.evaluate("""() => {
            const pool=document.querySelector('.weekly-pool'), panel=pool.closest('.weekly-pool-panel');
            const calendar=document.querySelector('.weekly-board-panel:not(.weekly-pool-panel)');
            const style=getComputedStyle(pool);
            return panel.getBoundingClientRect().bottom<=calendar.getBoundingClientRect().top+1
              && style.overflowY==='scroll' && [...pool.querySelectorAll('.weekly-pool-group')].every(g=>
                g.children.length<=4 && getComputedStyle(g).gridTemplateColumns.split(' ').length===2)
              && calendar.querySelector('[aria-label="最佳化政策"]')!==null;
        }"""))
        self.assertTrue(manager.locator('.weekly-scroll--seven').evaluate("""el=>el.scrollWidth>el.clientWidth&&
            [...el.querySelectorAll('.weekly-column')].every(c=>c.getBoundingClientRect().width>=249)"""))
        transfer=manager.evaluate_handle('new DataTransfer()')
        task.dispatch_event('dragstart',{'dataTransfer':transfer})
        column=manager.locator('.weekly-column[data-date="'+self.day+'"]')
        slot=column.locator('.weekly-slots>div[data-drop="allowed"]').first
        expect(slot).to_be_attached()
        slot.dispatch_event('dragover',{'dataTransfer':transfer})
        expect(manager.locator('.schedule-target-preview')).to_contain_text('可放置')
        expect(slot).to_have_attribute('data-hover','true')
        self.assertEqual(self.query_db('SELECT staff_id FROM weekly_tasks WHERE task_id=?',self.task_id),[(None,)])
        # Exercise actual drop handler and its authoritative backend validation.
        with manager.expect_response(lambda r: unquote(r.url).endswith('/'+self.task_id+'/placement')) as moved:
            slot.dispatch_event('drop',{'dataTransfer':transfer})
        self.assertEqual(moved.value.status,200,moved.value.text())
        card=column.locator('.weekly-event[data-manager-minutes="15"]').filter(has_text=self.name)
        expect(card).to_be_attached()
        self.assertAlmostEqual(card.evaluate('el=>el.getBoundingClientRect().height'),64,delta=1)
        employee=self.page('02')
        employee.goto(ORIGIN)
        employee.get_by_label('日曆檢視').select_option('week')
        personal=employee.locator('.weekly-scroll--personal-week .weekly-event[data-personal-minutes="15"]').filter(has_text=self.name)
        expect(personal).to_be_attached()
        self.assertTrue(employee.locator('.weekly-scroll--personal-week').evaluate("""el=>el.scrollWidth>el.clientWidth&&
            [...el.querySelectorAll('.weekly-column')].every(c=>c.getBoundingClientRect().width>=249)"""))
        dimensions=personal.evaluate("""el=>({height:el.getBoundingClientRect().height,
            client:el.clientHeight,scroll:el.scrollHeight,overflow:getComputedStyle(el).overflowY})""")
        self.assertGreaterEqual(dimensions['height'],80)
        self.assertLessEqual(dimensions['scroll'],dimensions['client']+1)
        self.assertNotIn(dimensions['overflow'],('auto','scroll'))
        self.assertEqual(self.reports(),0)

    def test_premerge_rule_graph_and_safe_prompt_fill(self):
        manager=self.page('01')
        manager.goto(ORIGIN+'/ai-tools')
        expect(manager.get_by_role('heading',name='四大照護流程',exact=True)).to_be_visible()
        trigger=manager.get_by_role('button',name='健康照護',exact=True)
        trigger.click()
        dialog=manager.get_by_role('dialog',name='健康照護',exact=True)
        expect(dialog).to_be_visible()
        branch=manager.locator('[data-flow-source="健康狀態待確認"][data-flow-result="injured"]')
        expect(branch).to_have_attribute('data-flow-target','優先確認健康狀況')
        expect(branch.get_by_text('傷病治療',exact=True)).to_be_visible()
        manager.keyboard.press('Escape')
        expect(dialog).not_to_be_visible()
        expect(trigger).to_be_focused()
        employee=self.page('02')
        turn,card=self.send(employee,self.name+' 扭傷')
        expect(card.get_by_role('group',name='候選指令（選擇後填入輸入框）')).to_be_visible()
        before=employee.locator('.chat-turn').count()
        candidate=turn['suggestions'][0]
        card.get_by_role('button',name=candidate['label'],exact=True).click()
        expect(employee.get_by_label('輸入問題')).to_have_value(candidate['question'])
        self.assertEqual(employee.locator('.chat-turn').count(),before)
        self.assertEqual(self.reports(),0)
        draft,_=self.send(employee,candidate['question'])
        self.assertEqual(draft['command']['type'],'staff_report')
        self.assertEqual(draft['command']['task_id'],self.task_id)
        self.assertEqual(self.reports(),0)

    def test_premerge_desktop_read_only_controls(self):
        manager = self.page('01')
        manager.goto(ORIGIN, wait_until='networkidle')
        overview = self.api(manager, 'GET', '/api/schedule/overview')
        cards = manager.locator('.shelter-stat-grid .shelter-stat-card')
        occupancy = manager.get_by_role('progressbar', name='收容容量使用率')
        expect(cards).to_have_count(4)
        expect(cards.first.locator(':scope > strong')).to_have_text(str(overview['current_count']))
        if overview['capacity'] > 0:
            expect(occupancy).to_have_attribute('max', str(overview['capacity']))
            expect(occupancy).to_have_attribute('value', str(min(overview['current_count'], overview['capacity'])))
        expect(manager.locator('.shelter-resource-overview')).to_have_count(0)
        expect(manager.get_by_text('規則式資源估算', exact=True)).to_have_count(0)
        self.assertEqual(manager.locator('.shelter-stat-grid').evaluate(
            "el => getComputedStyle(el).gridTemplateColumns.split(' ').length"), 4)
        desktop = manager.viewport_size
        manager.set_viewport_size({'width':390,'height':844})
        expect(cards).to_have_count(4)
        self.assertEqual(manager.locator('.shelter-stat-grid').evaluate(
            "el => getComputedStyle(el).gridTemplateColumns.split(' ').length"), 2)
        if overview['capacity'] > 0:
            expect(occupancy).to_be_visible()
            expect(occupancy).to_have_attribute('max', str(overview['capacity']))
        expect(manager.get_by_text('規則式資源估算', exact=True)).to_have_count(0)
        manager.set_viewport_size(desktop)
        manager.goto(ORIGIN + '/animals')
        heading = manager.locator('.ux-animal-list-heading')
        expect(heading.get_by_role('heading', name='收容動物')).to_be_visible()
        sort = heading.get_by_label('排序')
        sort.select_option('stay')
        expect(sort).to_have_value('stay')
        manager.locator('.shelter-animal-filters').get_by_role('button', name=re.compile('清除篩選')).click()
        expect(sort).to_have_value('')
        nav = manager.get_by_role('navigation', name='主要導覽')
        if nav.get_by_role('button', name='更多').is_visible():
            nav.get_by_role('button', name='更多').click()
            nav = manager.get_by_role('navigation', name='完整導覽')
        nav.get_by_role('link', name='健康行政核對').click()
        labels = manager.locator('.health-admin-board__scroll > details > summary')
        expect(labels.first).to_contain_text('傷病治療')
        expect(labels.nth(1)).to_contain_text('健康狀態待確認')
        expect(labels.nth(2)).to_contain_text('健康問題追蹤')
        manager.goto(ORIGIN + '/resources')
        employee = manager.get_by_label('員工', exact=True)
        expect(employee.locator('option').first).to_be_attached(timeout=60000)
        employee.select_option(str(self.staff))
        expect(manager.get_by_label('全員資源概況')).to_be_visible()
        view = manager.get_by_label('日曆檢視')
        view.select_option('day')
        expect(employee).to_have_value('all')
        expect(employee).to_be_disabled()
        expect(employee.locator('option')).to_have_text('全部')
        view.select_option('week')
        expect(employee).to_be_enabled()
        expect(employee).to_have_value(str(self.staff))
        self.assertEqual(self.reports(), 0)
        manager.goto(ORIGIN + '/ai-tools')
        for width in (320,360,390,768,1024,1280,1440):
            manager.set_viewport_size({'width':width,'height':844})
            expect(manager.get_by_role('heading',name='使用說明',exact=True)).to_be_visible()
            nav = manager.get_by_role('navigation', name='主要導覽')
            more = nav.get_by_role('button', name='更多')
            if more.is_visible():
                more.click()
                expect(manager.get_by_role('navigation', name='完整導覽').get_by_role('link', name='使用說明')).to_have_attribute('aria-current','page')
                manager.keyboard.press('Escape')
            else:
                expect(nav.get_by_role('link', name='使用說明')).to_have_attribute('aria-current','page')
            expect(manager.get_by_text('Chatbot 回歸測試',exact=True)).to_have_count(0)
            expect(manager.get_by_text('四大照護流程',exact=True)).to_be_visible()
            expect(manager.get_by_role('button',name='新手使用指南',exact=True)).to_be_visible()
            expect(manager.get_by_role('button',name='執行測試',exact=True)).to_have_count(0)
            expect(manager.get_by_role('button',name='重新測試',exact=True)).to_have_count(0)
        manager.goto(ORIGIN+'/evaluation')
        expect(manager).to_have_url(ORIGIN+'/ai-tools')
        expect(manager.get_by_role('heading',name='使用說明',exact=True)).to_be_visible()

    def test_p17_chat_cancel_unknown_result_never_confirms_or_retries(self):
        manager = self.page('01', mobile=True)
        turn, card = self.send(manager, '預覽重新排程 今天 全域')
        self.assertEqual(turn['schedule_preview']['plan']['rescheduling']['scope'], 'global')
        plan_id = turn['schedule_preview']['plan']['plan_id']
        self.assertTrue(plan_id, turn['answer']['answer'])
        cancel = card.get_by_role('button', name='取消本次預覽')
        calls = []
        def disconnect(route):
            calls.append(route.request.method)
            route.abort()
        manager.route('**/api/schedule/cancel-preview/' + plan_id, disconnect)
        cancel.click()
        expect(card).to_contain_text('尚未確認操作結果')
        expect(cancel).to_have_count(0)
        self.assertEqual(calls, ['POST'])
        self.assertEqual(self.query_db('SELECT plan_id FROM weekly_plans WHERE plan_id=?', plan_id), [(plan_id,)])

    def assert_centered_editor(self,page,dialog):
        original=page.viewport_size
        for width in (320,360,390,768,1024,1280,1440):
            with self.subTest(dialog=dialog.get_attribute('aria-label'),width=width):
                page.set_viewport_size({'width':width,'height':844})
                expect(dialog).to_be_visible()
                rect=dialog.evaluate('(el)=>{const r=el.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,vw:innerWidth,vh:innerHeight,scroll:el.scrollWidth,client:el.clientWidth}}')
                self.assertLessEqual(abs(rect['x']+rect['w']/2-rect['vw']/2),2,rect)
                self.assertLessEqual(abs(rect['y']+rect['h']/2-rect['vh']/2),2,rect)
                self.assertGreaterEqual(rect['y'],0,rect)
                self.assertLessEqual(rect['scroll'],rect['client']+1,rect)
        page.set_viewport_size(original)

    def test_employee_leave_management_keeps_dialog_and_releases_affected_assignment(self):
        manager = self.page('01', mobile=True)
        manager.goto(ORIGIN + '/employees')
        expect(manager.get_by_role('heading', name='員工設定', exact=True)).to_be_visible()
        tabs = manager.get_by_role('group', name='員工設定分頁')
        for width in (320, 360, 390, 768, 1024, 1280, 1440):
            with self.subTest(width=width):
                manager.set_viewport_size({'width': width, 'height': 900})
                expect(tabs.get_by_role('button')).to_have_count(2)
                for label in ('員工資料', '請假管理'):
                    expect(tabs.get_by_role('button', name=label, exact=True)).to_be_visible()
                expect(manager.get_by_role('group',name='最佳化政策')).to_have_count(0)
        manager.set_viewport_size({'width': 390, 'height': 844})
        leave_tab = tabs.get_by_role('button', name='請假管理', exact=True)
        leave_tab.click()
        row = manager.locator('.employee-item').filter(
            has=manager.get_by_text(self.name + 'Assignee', exact=True))
        edit = row.get_by_role('button', name='設定請假', exact=True)
        dialog = manager.get_by_role('dialog', name='設定請假', exact=True)
        endpoint = '/api/schedule/leave/' + str(self.staff) + '/' + self.day
        assignments_sql = 'SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?'
        before = self.query_db(assignments_sql, self.task_id)
        plans_before = self.query_db('SELECT plan_id FROM weekly_plans ORDER BY plan_id')
        defaults_before = self.query_db('SELECT * FROM staff WHERE id=?', self.staff)
        shifts_before = self.query_db('SELECT * FROM staff_daily_shifts WHERE staff_id=?', self.staff)
        schedule_writes = []
        manager.on('request', lambda r: schedule_writes.append(r.url)
                   if r.method == 'POST' and ('/api/schedule/preview' in r.url
                   or '/api/schedule/apply/' in r.url) else None)

        def save(expected_leave, *, affected=False):
            dialog.evaluate("(element)=>element.dataset.initialLeaveDialog='true'")
            if affected:
                dialog.get_by_role('button', name='儲存請假', exact=True).click()
                pool = dialog.get_by_role('button', name='放回待指派任務池', exact=True)
                expect(pool).to_be_enabled()
                expect(dialog).to_have_attribute('data-initial-leave-dialog','true')
                self.assert_centered_editor(manager,dialog)
                manager.keyboard.press('Escape')
                expect(dialog).to_be_visible()
                self.assertEqual(self.query_db(assignments_sql,self.task_id),before)
            else:
                pool = dialog.get_by_role('button', name='儲存請假', exact=True)
            with manager.expect_response(lambda r: r.url.endswith(endpoint)
                                         and r.request.method == 'PUT', timeout=30000) as response:
                pool.click()
            self.assertEqual(response.value.status, 200, response.value.text())
            self.assertTrue(response.value.json()['changed'])
            sent = response.value.request.post_data_json
            self.assertIsNotNone(re.fullmatch(r'[a-f0-9]{64}', sent['expected_preview']))
            self.assertEqual(sent['full_day'], expected_leave['full_day'])
            self.assertEqual(sent['intervals'], expected_leave['intervals'])
            expect(dialog).to_have_count(0, timeout=30000)
            stored = self.query_db('SELECT payload FROM staff_daily_leave WHERE staff_id=? AND day=?',
                                   self.staff, self.day)
            self.assertEqual(json.loads(stored[0][0]), expected_leave)
            self.assertEqual(self.query_db(assignments_sql, self.task_id), [(None,None,None,'pending')])
            self.assertEqual(self.query_db('SELECT plan_id FROM weekly_plans ORDER BY plan_id'), plans_before)
            self.assertEqual(self.query_db('SELECT * FROM staff WHERE id=?', self.staff), defaults_before)
            self.assertEqual(self.query_db('SELECT * FROM staff_daily_shifts WHERE staff_id=?', self.staff), shifts_before)

        expect(edit).to_be_enabled(timeout=30000)
        edit.click()
        expect(dialog).to_be_visible()
        self.assert_centered_editor(manager,dialog)
        for i, (start, end) in enumerate((('09:00', '09:15'), ('10:00', '10:15')), 1):
            dialog.get_by_role('button', name='＋ 新增請假時段', exact=True).click()
            dialog.get_by_label(f'第 {i} 段開始', exact=True).fill(start)
            dialog.get_by_label(f'第 {i} 段結束', exact=True).fill(end)
        save({'full_day': False, 'intervals': [['09:00','09:15'],['10:00','10:15']]}, affected=True)
        manager.reload()
        leave_tab.click()
        expect(row).to_contain_text('09:00–09:15', timeout=30000)
        expect(row).to_contain_text('10:00–10:15')
        expect(edit).to_be_enabled(timeout=30000)
        edit.click()
        dialog.get_by_label('全日請假').check()
        save({'full_day': True, 'intervals': []})
        expect(row).to_contain_text('全日請假', timeout=30000)
        expect(edit).to_be_enabled(timeout=30000)
        edit.click()
        dialog.get_by_label('全日請假').uncheck()
        save({'full_day': False, 'intervals': []})
        self.assertEqual(len(self.query_db('SELECT id FROM staff_leave_history WHERE staff_id=? AND day=?',
                                           self.staff, self.day)), 3)
        self.assertEqual(schedule_writes, [])
        staff = self.page('02', mobile=True)
        staff.goto(ORIGIN + '/employees')
        expect(staff).to_have_url(ORIGIN + '/')
        expect(staff.locator('nav a[href="/employees"]')).to_have_count(0)
        self.api(staff, 'PUT', endpoint, {'full_day': True, 'intervals': []}, expected=403)

    def test_p17_new_employee_gui_preview_then_confirm(self):
        manager = self.page('01', mobile=True)
        manager.goto(ORIGIN + '/resources')
        nav = manager.get_by_role('navigation', name='主要導覽')
        if nav.get_by_role('button', name='更多').is_visible():
            nav.get_by_role('button', name='更多').click()
            nav = manager.get_by_role('navigation', name='完整導覽')
        nav.get_by_role('link', name='員工設定').click()
        settings = manager.locator('.employee-settings')
        settings.get_by_role('button', name='新增員工', exact=True).click()
        dialog=manager.get_by_role('dialog',name='新增員工',exact=True)
        expect(dialog).to_be_visible()
        self.assert_centered_editor(manager,dialog)
        name = self.name + 'New'
        dialog.get_by_label('員工姓名').fill(name)
        settings.get_by_label('健康觀察', exact=True).check()
        self.assertEqual(self.query_db('SELECT id FROM staff WHERE name=?', name), [])
        sql = 'SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?'
        before = self.query_db(sql, self.task_id)
        with manager.expect_response(lambda r: '/api/resources/staff?' in r.url and r.request.method == 'POST') as created:
            dialog.get_by_role('button', name='儲存設定',exact=True).click()
        self.assertTrue(created.value.ok, created.value.status)
        new_id = created.value.json()['id']
        def cleanup():
            with closing(sqlite3.connect(self.db_path, timeout=15)) as db, db:
                db.execute('DELETE FROM staff WHERE id=? AND name=?', (new_id, name))
        self.addCleanup(cleanup)
        expect(settings.get_by_role('region', name='設定變更影響預覽')).to_have_count(0)
        expect(settings.get_by_role('status').filter(has_text='員工已新增')).to_be_visible()
        self.assertEqual(self.query_db('SELECT id FROM staff WHERE name=?', name), [(new_id,)])
        self.assertEqual(self.query_db(sql, self.task_id), before)

    def test_p17_resource_impact_preview_cancel_save_and_reload(self):
        manager=self.page('01',mobile=True)
        manager.goto(ORIGIN+'/resources')
        expect(manager.get_by_role('heading',name='資源配置')).to_be_visible()
        nav = manager.get_by_role('navigation', name='主要導覽')
        if nav.get_by_role('button', name='更多').is_visible():
            nav.get_by_role('button', name='更多').click()
            nav = manager.get_by_role('navigation', name='完整導覽')
        nav.get_by_role('link', name='員工設定').click()
        settings=manager.locator('.employee-settings')
        editor=settings.get_by_role('button',name='編輯 '+self.name+'Assignee',exact=True)
        expect(editor).to_be_visible(timeout=30000)
        requests=[]
        manager.on('request',lambda r:requests.append(r.url) if r.method=='POST' and ('/api/schedule/preview?' in r.url or '/api/schedule/apply/' in r.url or '/api/agent/chat' in r.url) else None)
        def assignment():
            return self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id)
        def skills():
            return self.query_db('SELECT skills FROM staff WHERE id=?',self.staff)
        before=assignment(),skills()
        editor.click()
        settings.get_by_label('健康觀察',exact=True).uncheck()
        settings.get_by_role('button',name='儲存設定',exact=True).click()
        preview=settings.get_by_role('region',name='設定變更影響預覽')
        expect(preview).to_be_visible(timeout=30000)
        expect(preview).to_contain_text('技能不符')
        expect(preview).to_contain_text(self.name)
        self.assert_p17_reflow(manager,preview,preview.get_by_role('button',name='取消本次設定預覽'),'staff_impact_preview')
        self.assertEqual((assignment(),skills()),before)
        preview.get_by_role('button',name='取消本次設定預覽').click()
        expect(preview).to_have_count(0)
        self.assertEqual((assignment(),skills()),before)
        editor.click()
        settings.get_by_label('健康觀察',exact=True).uncheck()
        settings.get_by_role('button',name='儲存設定',exact=True).click()
        expect(preview).to_be_visible(timeout=30000)
        with manager.expect_response(lambda r:'/api/resources/staff/'+str(self.staff)+'?' in r.url and r.request.method=='PUT',timeout=30000) as response:
            preview.get_by_role('button',name='儲存員工設定').click()
        self.assertEqual(response.value.status,200,response.value.text())
        saved=settings.get_by_role('region',name='已儲存設定影響')
        expect(saved).to_contain_text('員工設定已儲存')
        expect(saved).to_contain_text('技能不符',timeout=30000)
        self.assertEqual(assignment(),before[0])
        self.assertNotIn('health:observation',json.loads(skills()[0][0]))
        global_reminder=manager.get_by_role('region',name='全站資源衝突提醒')
        expect(global_reminder).to_have_count(0)
        current=self.api(manager,'GET','/api/schedule/resource-impact?staff_id='+str(self.staff))
        self.assertIn(self.task_id,{item['task_id'] for item in current['affected_tasks']})
        saved.get_by_role('button',name='稍後處理').click()
        manager.reload()
        expect(manager.get_by_role('group',name='最佳化政策')).to_have_count(0)
        manager.goto(ORIGIN+'/resources')
        expect(manager.get_by_role('button',name='任務覆蓋率優先')).to_be_visible()
        expect(manager.get_by_role('group',name='最佳化政策').get_by_role('button')).to_have_count(2)
        expect(manager.locator('#resource-impact')).to_have_count(0)
        expect(manager.get_by_text('未解決資源衝突',exact=False)).to_have_count(0)
        manager.goto(ORIGIN+'/resources')
        expect(manager.locator('#resource-impact,.legacy-correction-panel')).to_have_count(0)
        expect(global_reminder).to_have_count(0)
        manager.get_by_role('button',name='收容所助理').click()
        expect(manager.get_by_role('region',name='目前資源衝突')).to_have_count(0)
        manager.get_by_role('button',name='關閉聊天').click()
        nav = manager.get_by_role('navigation', name='主要導覽')
        if nav.get_by_role('button', name='更多').is_visible():
            nav.get_by_role('button', name='更多').click()
            nav = manager.get_by_role('navigation', name='完整導覽')
        nav.get_by_role('link', name='員工設定').click()
        editor.click()
        settings.get_by_label('健康觀察',exact=True).check()
        with manager.expect_response(lambda r:'/api/resources/staff/'+str(self.staff)+'?' in r.url and r.request.method=='PUT',timeout=30000) as response:
            settings.get_by_role('button',name='儲存設定',exact=True).click()
        self.assertEqual(response.value.status,200,response.value.text())
        expect(settings.get_by_role('status').filter(has_text='員工設定已儲存')).to_be_visible(timeout=30000)
        expect(preview).to_have_count(0)
        manager.goto(ORIGIN+'/resources')
        expect(manager.locator('#resource-impact,.legacy-correction-panel')).to_have_count(0)
        current=self.api(manager,'GET','/api/schedule/resource-impact?staff_id='+str(self.staff))
        self.assertNotIn(self.task_id,{item['task_id'] for item in current['affected_tasks']})
        expect(global_reminder).to_have_count(0)
        self.assertEqual(assignment(),before[0])
        self.assertIn('health:observation',json.loads(skills()[0][0]))
        self.assertEqual(requests,[])

    def test_z_p17_gui_apply_rejects_stale_and_consumes_one_valid_plan(self):
        # Last GUI-only scenario: this runner DB is disposable. A real global
        # baseline and local apply can affect other fixture tasks in the week.
        from urllib.parse import urlparse, parse_qs
        # Use tomorrow for this long solver/CAS scenario, not a date that can
        # become historical during the preview/apply pair at Taipei midnight.
        self.day=(datetime.now(ZoneInfo('Asia/Taipei')).date()+timedelta(days=1)).isoformat()
        with closing(sqlite3.connect(self.db_path,timeout=15)) as db, db:
            changed=db.execute("UPDATE weekly_tasks SET day=?,earliest=?,due=? WHERE task_id=? AND state='pending'",
                               (self.day,self.day,self.day,self.task_id)).rowcount
            self.assertEqual(changed,1)
        manager=self.page('01', mobile=True)
        manager.goto(ORIGIN+'/resources')
        expect(manager.get_by_role('heading',name='資源配置')).to_be_visible()
        expect(manager.get_by_role('group',name='最佳化政策')).to_be_visible()
        date_input=manager.get_by_label('排程日期',exact=True)
        date_input.fill(self.day)
        expect(date_input).to_have_value(self.day)
        strategy=manager.get_by_label('排程方式',exact=True)
        policy=manager.get_by_role('group',name='最佳化政策',exact=True)
        expect(strategy).to_have_count(0)
        expect(policy.get_by_role('button')).to_have_count(2)
        button=policy.get_by_role('button',name='任務覆蓋率優先',exact=True)
        section=manager.locator('.weekly-plan')
        requests=[]
        manager.on('request',lambda r:requests.append(r.url) if r.method=='POST' and ('/api/schedule/preview?' in r.url or '/api/schedule/apply/' in r.url or '/api/agent/chat' in r.url) else None)
        def preview(expected_strategy):
            expect(button).to_be_enabled(timeout=30000)
            with manager.expect_response(lambda r:'/api/schedule/preview?' in r.url and r.request.method=='POST',timeout=120000) as response:
                button.click()
            self.assertEqual(response.value.status,200,response.value.text())
            params=parse_qs(urlparse(response.value.url).query)
            self.assertEqual(params,{'week':[self.day],'rolling':['true'],'strategy':[expected_strategy],'priority_policy':['coverage_first']})
            payload=response.value.json()
            if expected_strategy=='local' and payload['solver_status'] in ('UNKNOWN','NO_CHANGE'):
                self.assertIsNone(payload['plan_id'])
                expect(section.get_by_role('button',name='確認儲存')).to_be_disabled()
            else:
                self.assertTrue(payload['plan_id'],payload)
                expect(section.get_by_role('button',name='確認儲存')).to_be_enabled()
            return payload
        def confirm(plan_id,status):
            with manager.expect_response(lambda r:r.url.endswith('/api/schedule/apply/'+plan_id) and r.request.method=='POST',timeout=60000) as response:
                section.get_by_role('button',name='確認儲存').evaluate('(el)=>{el.click();el.click()}')
            self.assertEqual(response.value.status,status,response.value.text())
        first=preview('global')
        expect(section.get_by_role('heading',name='任務變動')).to_be_visible()
        for removed in ('請求模式：','政策：','實際求解範圍：'):
            expect(section).not_to_contain_text(removed)
        before=self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id)
        shift={'attending':False,'shift_start':'08:00','shift_end':'17:00','break_start':'12:00','break_end':'13:00','scheduled_hours':0,'available_hours':8}
        shift_url='/api/schedule/shifts/'+str(self.staff)+'/'+self.day
        self.api(manager,'PUT',shift_url,shift)
        confirm(first['plan_id'],409)
        expect(section.get_by_role('button',name='確認儲存')).to_have_attribute('title','請重新預覽後再確認儲存')
        expect(section.get_by_role('button',name='確認儲存')).to_be_disabled()
        self.assertEqual(self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id),before)
        self.api(manager,'PUT',shift_url,{**shift,'attending':True})
        baseline=preview('global')
        confirm(baseline['plan_id'],200)
        expect(section.get_by_role('button',name='確認儲存')).to_have_count(0)
        expect(section.get_by_role('button',name='已儲存')).to_be_disabled()
        self.assertEqual(self.query_db('SELECT plan_id FROM weekly_plans WHERE plan_id=?',baseline['plan_id']),[])
        before_local=self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id)
        self.api(manager,'POST','/api/schedule/preview?week='+self.day+'&rolling=true&strategy=local',expected=409)
        self.assertEqual(self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id),before_local)
        self.assertEqual(sum('/api/schedule/apply/' in url for url in requests),2,requests)
        selected=preview('global')
        expected_previews=3
        confirm(selected['plan_id'],200)
        expect(section.get_by_role('button',name='已儲存')).to_be_disabled()
        self.assertEqual(self.query_db('SELECT plan_id FROM weekly_plans WHERE plan_id=?',selected['plan_id']),[])
        for change in selected['changes']:
            self.assertEqual(self.query_db('SELECT staff_id,day,start FROM weekly_tasks WHERE task_id=?',change['task_id']),[tuple(change['after'])])
        self.assertEqual(sum('/api/schedule/preview?' in url for url in requests),expected_previews,requests)
        self.assertEqual(sum('/api/schedule/apply/' in url for url in requests),3,requests)
        self.assertFalse(any('/api/agent/chat' in url for url in requests),requests)
        self.api(manager,'POST','/api/schedule/apply/'+selected['plan_id'],expected=409)
        self.api(manager,'POST','/api/schedule/preview?week='+self.day+'&strategy=invalid',expected=422)
        self.api(manager,'POST','/api/schedule/preview?week='+self.day+'&priority_policy=invalid',expected=422)

    def test_zz_p17_chat_schedule_confirmed_status_and_stale(self):
        # Separate actual Chatbot path after GUI-only regression; real writes
        # are confined to this disposable fixture/runner, never production.
        manager=self.page('01',mobile=True)
        initial=self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id)
        model_attempts=self.query_db('SELECT COUNT(*) FROM llm_attempts')
        def plan():
            turn,card=self.send(manager,'預覽重新排程 今天 全域')
            proposal=turn['schedule_preview']['plan']
            self.assertEqual(proposal['strategy'],'global')
            self.assertTrue(proposal['plan_id'])
            expect(card).to_contain_text('最後已知：等待確認套用')
            return proposal,card
        def open_resource(card):
            card.get_by_role('link',name='到資源配置核對此預覽（取代同日預覽）').click()
            expect(manager).to_have_url(ORIGIN+'/resources')
            section=manager.locator('.weekly-plan')
            expect(section.get_by_role('button',name='確認儲存')).to_be_enabled(timeout=30000)
            return section
        def reopen():
            manager.get_by_role('button',name='收容所助理').click()
            expect(manager.get_by_role('dialog')).to_be_visible()
        p,card=plan()
        with manager.expect_response(lambda r:r.url.endswith('/api/schedule/cancel-preview/'+p['plan_id']) and r.request.method=='POST',timeout=30000) as response:
            card.get_by_role('button',name='取消本次預覽').click()
        self.assertEqual(response.value.status,200)
        self.assertEqual(response.value.json()['status'],'cancelled')
        expect(card).to_contain_text('本次排程預覽已取消')
        self.assertEqual(self.query_db('SELECT plan_id FROM weekly_plans WHERE plan_id=?',p['plan_id']),[])
        self.assertEqual(self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id),initial)
        p,card=plan()
        section=open_resource(card)
        shift_url='/api/schedule/shifts/'+str(self.staff)+'/'+self.day
        shift={'attending':False,'shift_start':'08:00','shift_end':'17:00','break_start':'12:00','break_end':'13:00','scheduled_hours':0,'available_hours':8}
        self.api(manager,'PUT',shift_url,shift)
        with manager.expect_response(lambda r:r.url.endswith('/api/schedule/apply/'+p['plan_id']) and r.request.method=='POST',timeout=60000) as response:
            section.get_by_role('button',name='確認儲存').click()
        self.assertEqual(response.value.status,409)
        expect(section.get_by_role('button',name='確認儲存')).to_be_disabled()
        self.assertEqual(self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id),initial)
        reopen()
        expect(card).to_contain_text('已失效')
        expect(card.get_by_role('link',name='到資源配置核對此預覽（取代同日預覽）')).to_have_count(0)
        self.api(manager,'PUT',shift_url,{**shift,'attending':True})
        p,card=plan()
        section=open_resource(card)
        self.assertEqual(self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id),initial)
        with manager.expect_response(lambda r:r.url.endswith('/api/schedule/apply/'+p['plan_id']) and r.request.method=='POST',timeout=60000) as response:
            section.get_by_role('button',name='確認儲存').click()
        self.assertEqual(response.value.status,200,response.value.text())
        expect(section.get_by_role('button',name='已儲存')).to_be_disabled()
        self.assertEqual(self.query_db('SELECT plan_id FROM weekly_plans WHERE plan_id=?',p['plan_id']),[])
        for change in p['changes']:
            self.assertEqual(self.query_db('SELECT staff_id,day,start FROM weekly_tasks WHERE task_id=?',change['task_id']),[tuple(change['after'])])
        reopen()
        expect(card).to_contain_text('已套用')
        expect(card).to_contain_text('新排程已生效')
        expect(card.get_by_role('link',name='到資源配置核對此預覽（取代同日預覽）')).to_have_count(0)
        self.assertEqual(self.query_db('SELECT COUNT(*) FROM llm_attempts'),model_attempts)
        print('P17_CHAT_STATUS_DEV cancelled=1 stale_rejected=1 applied_verified=1 no_model_attempts=1')


    def test_zzz_initial_dispatch_and_repeat_cancel(self):
        # Real HTTP/isolated DB. This test runs after the no-baseline scenarios.
        context=self.browser.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Taipei')
        self.addCleanup(context.close)
        manager=context.new_page()
        requests=[]
        manager.on('request',lambda r:requests.append(r.url) if r.method=='POST' and any(p in r.url for p in ('/api/schedule/preview?','/api/schedule/apply/','/api/schedule/initial-preview','/api/schedule/initial-apply/')) else None)
        manager.goto(ORIGIN)
        manager.get_by_label('密碼').fill('01')
        with manager.expect_response(lambda r:r.url.endswith('/api/schedule/initial-preview') and r.request.method=='POST',timeout=120000) as response:
            manager.get_by_role('button',name='登入',exact=True).click()
        self.assertEqual(response.value.status,200,response.value.text())
        result=response.value.json()
        manager.wait_for_function("sessionStorage.getItem('shelter-smart-v1:initial-dispatch') !== 'started'",timeout=120000)
        self.assertEqual(manager.evaluate("sessionStorage.getItem('shelter-smart-v1:initial-dispatch')"),'done')
        self.assertIn(result['initial_status'],('ready','completed'))
        self.assertEqual(sum('/api/schedule/initial-preview' in u for u in requests),1)
        self.assertEqual(sum('/api/schedule/initial-apply/' in u for u in requests),int(result['initial_status']=='ready'))
        self.assertEqual(sum('/api/schedule/preview?' in u for u in requests),0)
        self.assertEqual(sum('/api/schedule/apply/' in u for u in requests),0)
        manager.reload()
        manager.goto(ORIGIN+'/resources')
        expect(manager.get_by_role('group',name='最佳化政策')).to_be_visible()
        policy=manager.get_by_role('button',name='任務覆蓋率優先',exact=True)
        expect(policy).to_be_enabled(timeout=30000)
        self.assertEqual(sum('/api/schedule/initial-preview' in u for u in requests),1)
        self.assertEqual(sum('/api/schedule/preview?' in u for u in requests),0)
        before=self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id)
        writes=sum('/api/schedule/apply/' in u for u in requests)
        with manager.expect_response(lambda r:'/api/schedule/preview?' in r.url and r.request.method=='POST',timeout=120000) as cancelled:
            policy.evaluate('(el)=>{el.click();el.click()}')
        self.assertEqual(cancelled.value.status,200)
        expect(manager.locator('.weekly-plan')).to_have_count(0)
        expect(policy).to_be_enabled(timeout=30000)
        self.assertEqual(sum('/api/schedule/preview?' in u for u in requests),1)
        self.assertEqual(sum('/api/schedule/initial-preview' in u for u in requests),1)
        self.assertEqual(sum('/api/schedule/apply/' in u for u in requests),writes)
        self.assertEqual(self.query_db('SELECT staff_id,day,start,state FROM weekly_tasks WHERE task_id=?',self.task_id),before)
        employee=self.page('02',initial_dispatch=True)
        self.assertIsNone(employee.evaluate("sessionStorage.getItem('shelter-smart-v1:initial-dispatch')"))
        self.api(employee,'POST','/api/schedule/initial-preview',expected=403)
        self.api(employee,'POST','/api/schedule/initial-apply/invalid',expected=403)
        self.assertEqual(manager.request.post(ORIGIN+'/api/schedule/initial-preview').status,401)


if __name__ == '__main__':
    unittest.main(verbosity=2)
