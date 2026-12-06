import {expect, test, type Page} from '@playwright/test';
import {execFileSync} from 'node:child_process';
import {mkdir, writeFile} from 'node:fs/promises';
import path from 'node:path';
import {installVisualFonts, fontEvidence, settleLoginFonts} from './visualFontFixture';

const sha = execFileSync('git', ['rev-parse', 'HEAD'], {
  cwd: process.env.SHELTER_VISUAL_FRONTEND, encoding: 'utf8',
}).trim();
const dir = path.join('.evidence', sha);
const widths = [320, 360, 390, 768, 1024, 1280, 1440];
const description = 'longhaired'.repeat(14);

test.beforeEach(async ({page}, info) => {
  const pairedCandidate = Boolean(process.env.GITHUB_RUN_ID && !process.env.SHELTER_VISUAL_FRONTEND);
  await installVisualFonts(page, pairedCandidate && info.title === 'login');
});
test.afterEach(async ({page}) => { fontEvidence(page); });

async function capture(page: Page, width: number, state: string) {
  await page.evaluate(() => document.fonts.ready);
  await mkdir(dir, {recursive: true});
  const png = state + '-' + width + '.png';
  await page.screenshot({path: path.join(dir, png), animations: 'disabled'});
  await writeFile(path.join(dir, png + '.json'), JSON.stringify({
    sha, run: process.env.GITHUB_RUN_ID || null, path: new URL(page.url()).pathname,
    width, height: 900, state, browser: page.context().browser()?.version(), data: 'mock',
    png, fonts: fontEvidence(page), report: '../report/index.html', results: '../results',
  }, null, 2));
}

for (const width of widths) {
  test.describe(String(width), () => {
    test.use({viewport: {width, height: 900}});
    test('login', async ({page}) => {
      // Same clock and pointer for baseline and candidate; retain exact screenshot checks.
      await page.clock.setFixedTime(new Date('2026-12-06T03:00:00Z'));
      await page.route('**/healthz', r => r.fulfill({json: {status: 'ok'}}));
      await page.goto('/');
      await expect(page.getByRole('status')).toHaveText('後端已連線。');
      await page.mouse.move(0, 0);
      await settleLoginFonts(page);
      await capture(page, width, 'login');
      await expect(page.locator('form'))
        .toHaveScreenshot('login-' + width + '.png', {animations: 'disabled'});
    });
    test('intake duplicate review', async ({page}) => {
      await page.clock.setFixedTime(new Date('2026-12-06T03:00:00Z'));
      await page.addInitScript(() => sessionStorage.setItem('shelter_session',
        JSON.stringify({role: 'manager', user_id: 1})));
      const png = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a3Z0AAAAASUVORK5CYII=';
      await page.route('**/api/**', route => {
        const url = new URL(route.request().url());
        if (url.pathname.endsWith('/clip/status')) return route.fulfill({json: {enabled: true, required: true}});
        if (url.pathname.endsWith('/check-preview')) return route.fulfill({json: {
          mode: process.env.SHELTER_VISUAL_FRONTEND ? 'clip_embedding' : 'sha256', check_id: 'fixture', confirmation_required: true, gallery_photos: 1, gallery_animals: 1,
          warning: '請人工確認疑似重複候選', candidates: [{animal_id: 1, name: '測試犬', is_active: true, score: process.env.SHELTER_VISUAL_FRONTEND ? 1 : null,
            exact_sha256_match: true, photo_preview: 'data:image/png;base64,' + png}],
        }});
        if (url.pathname.endsWith('/exited')) return route.fulfill({json: []});
        return route.fulfill({status: 503, json: {detail: 'fixture'}});
      });
      await page.goto('/animals/new');
      await expect(page.getByLabel('名稱（必填）')).toBeVisible();
      await capture(page, width, 'intake');
      await page.locator('input[type=file]').last().setInputFiles({
        name: 'fixture.png', mimeType: 'image/png', buffer: Buffer.from(png, 'base64'),
      });
      const dialog = page.getByRole('dialog', {name: '疑似重複建檔提醒'});
      await expect(dialog.getByText('SHA-256 原圖相同', {exact: false})).toBeVisible();
      await dialog.locator('img').evaluate(img => img.decode());
      await capture(page, width, 'duplicate');
      await expect(dialog.getByRole('button', {name: '確認此選擇'})).toBeDisabled();
    });
    test('adoption results and care filter', async ({page}) => {
      await page.addInitScript(() => sessionStorage.setItem('shelter_session',
        JSON.stringify({role: 'manager', user_id: 1})));
      const dog = {animal_id: 1, name: '測試犬', species: 'dog', breed: '米克斯', age_months: 12,
        dewormed: 'yes', vaccinated: 'yes', sterilized: 'no', health: 'healthy', predicted_adoption_speed: 2};
      let previewCalls=0,confirmedCalls=0;
      await page.route('**/api/**', route => {
        const url = new URL(route.request().url());
        if (url.pathname === '/api/adoption/criteria-preview') {
          previewCalls++;
          expect(route.request().postDataJSON()).toEqual({criteria_text:'打過針且狗',allow_external_proposal:false});
          return route.fulfill({json:{status:'needs_manual',clauses:[{text:'打過針',canonical:null,locked:false},{text:'狗',canonical:'狗',locked:true}],required_filters:null,llm_fallback_count:0,changed:false}});
        }
        if (url.pathname === '/api/adoption/questionnaire')
          return route.fulfill({json: {data_scope: 'bifor_synthetic_showcase', visual_browse: true}});
        if (url.pathname === '/api/adoption/browse') {
          const {query,criteria_text,criteria_rewrite} = route.request().postDataJSON();
          if (criteria_rewrite) {
            expect(criteria_text).toBe('打過針且狗');
            expect(criteria_rewrite).toEqual(['已接種疫苗','狗']);
            confirmedCalls++;
            return route.fulfill({json:{changed:false,query,recommendations:[dog]}});
          }
          if (criteria_text && criteria_text !== '已絕育且已接種疫苗的狗')
            return route.fulfill({status: 422, json: {detail: '照護條件無法完整解析'}});
          return route.fulfill({json: {changed: false, query, recommendations: criteria_text ? [] : [query ? {...dog, visual_score: 0.25} : dog]}});
        }
        return route.fulfill({status: 503, json: {detail: 'fixture'}});
      });
      await page.goto('/adoption');
      await expect(page.getByRole('article')).toContainText('測試犬');
      await capture(page, width, 'rank');
      await page.getByLabel('描述想找的動物').fill(description);
      await page.getByRole('button', {name: '搜尋', exact: true}).click();
      await expect(page.getByRole('article')).toContainText('0.250');
      await page.getByText('模型使用的英文描述', {exact: false}).scrollIntoViewIfNeeded();
      await capture(page, width, 'search');
      if (!process.env.SHELTER_VISUAL_FRONTEND) {
        const line = page.getByText('模型使用的英文描述', {exact: false});
        expect(await line.evaluate(p => p.scrollWidth <= p.clientWidth)).toBe(true);
        const checkbox = page.getByLabel('已絕育', {exact: true});
        await checkbox.focus();
        await expect(checkbox).toBeFocused();
        expect((await checkbox.boundingBox())?.width).toBe(20);
      }
      await page.getByLabel('已絕育', {exact: true}).check();
      await expect(page.getByRole('article')).toHaveCount(0);
      await expect(page.getByText('目前沒有符合條件的研究展示動物。')).toBeVisible();
      if (!process.env.SHELTER_VISUAL_FRONTEND) {
        await page.getByRole('button', {name:'清除篩選'}).click();
        await page.getByLabel('必要照護條件（可留空）').fill('已絕育且已接種疫苗的狗');
        const [response] = await Promise.all([
          page.waitForResponse(r=>r.url().endsWith('/api/adoption/browse')),
          page.getByRole('button',{name:'搜尋',exact:true}).click(),
        ]);
        expect(response.request().postDataJSON().criteria_text).toBe('已絕育且已接種疫苗的狗');
        await expect(page.getByRole('article')).toHaveCount(0);
        await expect(page.getByText('必要條件：已絕育且已接種疫苗的狗')).toBeVisible();
        await capture(page,width,'structured-criteria');
        await page.getByLabel('必要照護條件（可留空）').fill('已絕育或健康');
        await page.getByRole('button',{name:'搜尋',exact:true}).click();
        await expect(page.getByRole('alert')).toContainText('照護條件無法完整解析');
        await page.getByLabel('必要照護條件（可留空）').fill('打過針且狗');
        await page.getByRole('button',{name:'搜尋',exact:true}).click();
        await expect(page.getByRole('alert')).toContainText('照護條件無法完整解析');
        expect(previewCalls).toBe(0);
        await page.getByRole('button',{name:'檢查並修正照護條件'}).click();
        await expect(page.getByRole('group',{name:'逐一確認照護條件'})).toBeVisible();
        await expect(page.getByLabel('確認條件 2')).toHaveAttribute('readonly','');
        await expect(page.getByRole('button',{name:'確認條件並搜尋'})).toBeDisabled();
        await page.getByLabel('確認條件 1').fill('已接種疫苗');
        expect(confirmedCalls).toBe(0);
        await page.getByRole('button',{name:'取消修正'}).click();
        await expect(page.getByRole('group',{name:'逐一確認照護條件'})).toHaveCount(0);
        expect(confirmedCalls).toBe(0);
        await page.getByRole('button',{name:'檢查並修正照護條件'}).click();
        await page.getByLabel('確認條件 1').fill('已接種疫苗');
        await page.getByRole('button',{name:'確認條件並搜尋'}).scrollIntoViewIfNeeded();
        const reviewGroup=page.getByRole('group',{name:'逐一確認照護條件'});
        expect(await reviewGroup.evaluate(el=>el.scrollWidth<=el.clientWidth)).toBe(true);
        await capture(page,width,'criteria-review');
        await page.getByRole('button',{name:'確認條件並搜尋'}).click();
        await expect(page.getByRole('article')).toContainText('測試犬');
        await expect(page.getByText('必要條件：已接種疫苗且狗')).toBeVisible();
        expect(confirmedCalls).toBe(1);
        expect(previewCalls).toBe(2);
      }
    });
  });
}
