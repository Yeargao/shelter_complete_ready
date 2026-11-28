"""Browser acceptance on a disposable, freshly initialized runner database.

Run only with the isolated FastAPI/Vite servers started by the CI workflow.
No Gemini or production endpoints are needed.
"""
import os
import sqlite3
import unittest
import unicodedata
from contextlib import closing
from datetime import datetime
from pathlib import Path
from uuid import uuid4
from zoneinfo import ZoneInfo

from playwright.sync_api import sync_playwright, expect

ORIGIN = "http://127.0.0.1:8000"


class ChatbotBrowserAcceptance(unittest.TestCase):
    def test_two_roles_cancel_and_confirm_report(self):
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
            staff = db.execute("SELECT id FROM staff WHERE profile_id=1 ORDER BY id LIMIT 1").fetchone()[0]
            db.execute("DELETE FROM weekly_staff_accounts WHERE staff_id=? OR user_id=2", (staff,))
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

        def login(page, password):
            page.goto(ORIGIN)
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

        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            manager_context = browser.new_context(viewport={"width": 1280, "height": 900})
            staff_context = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            try:
                manager, employee = manager_context.new_page(), staff_context.new_page()
                login(manager, "01")
                login(employee, "02")
                turn, _ = send(manager, name + " 資料")
                self.assertIn(name, turn["answer"]["answer"])
                question = "回報 " + task_id + " 結果：受傷 備註：瀏覽器驗收"
                draft, card = send(employee, question)
                cmd = draft["command"]
                self.assertEqual(cmd["type"], "staff_report")
                self.assertEqual(cmd["task_id"], task_id)
                self.assertEqual(reports(), 0)
                cancelled = decide(employee, card, cmd["draft_id"], "取消")
                self.assertEqual(cancelled["status"], "cancelled")
                self.assertEqual(reports(), 0)
                draft, card = send(employee, question)
                cmd = draft["command"]
                self.assertEqual(cmd["task_id"], task_id)
                applied = decide(employee, card, cmd["draft_id"], "確認執行")
                self.assertEqual(applied["status"], "applied")
                self.assertEqual(reports(), 1)
                with closing(sqlite3.connect(path, timeout=15)) as db:
                    self.assertEqual(db.execute("SELECT health_status FROM animals WHERE id=?", (animal,)).fetchone()[0], "injured")
                    self.assertEqual(db.execute("SELECT COUNT(*) FROM weekly_report_dependencies WHERE parent_id=?", (task_id,)).fetchone()[0], 1)
                turn, _ = send(manager, "待指派照護任務")
                self.assertIn("answer", turn)
            finally:
                staff_context.close()
                manager_context.close()
                browser.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
