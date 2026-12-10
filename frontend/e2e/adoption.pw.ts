import {expect, test, type Page} from '@playwright/test';
import {execFileSync} from 'node:child_process';
import {mkdir, writeFile} from 'node:fs/promises';
import path from 'node:path';
import {installVisualFonts, fontEvidence, settleLoginFonts} from './visualFontFixture';

const sha = execFileSync('git', ['rev-parse', 'HEAD'], {
  cwd: process.env.SHELTER_VISUAL_FRONTEND, encoding: 'utf8',
}).trim();
const dir = process.env.SHELTER_VISUAL_OUTPUT || path.join('.evidence', sha);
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
      const legacyLabel=dialog.getByText('SHA-256 原圖相同',{exact:true});
      const currentLabel=dialog.getByText('原始照片完全相同',{exact:true});
      if(process.env.SHELTER_VISUAL_FRONTEND)await expect(legacyLabel.or(currentLabel)).toBeVisible();
      else await expect(currentLabel).toBeVisible();
      await dialog.locator('img').evaluate(img => img.decode());
      await capture(page, width, 'duplicate');
      await expect(dialog.getByRole('button', {name: '確認此選擇'})).toBeDisabled();
    });
    test('adoption results and care filter', async ({page}) => {
      await page.addInitScript(() => sessionStorage.setItem('shelter_session',
        JSON.stringify({role: 'manager', user_id: 1})));
      const dog = {animal_id: 1, name: '測試犬', species: 'dog', breed: '米克斯', age_months: 12, intake_date:'2024-01-31',
        dewormed: 'yes', vaccinated: 'yes', sterilized: 'no', health: 'healthy', predicted_adoption_speed: 2};
      let previewCalls=0,confirmedCalls=0,browseCalls=0;
      let failNextBrowse=false;
      let visualBrowse=true;
      const snapshots=new Map<string,Array<typeof dog & {visual_score?:number}>>();
      await page.route('**/api/**', route => {
        const url = new URL(route.request().url());
        if (url.pathname === '/api/adoption/criteria-preview') {
          previewCalls++;
          expect(route.request().postDataJSON()).toEqual({criteria_text:'打過針且狗',allow_external_proposal:false});
          return route.fulfill({json:{status:'needs_manual',clauses:[{text:'打過針',canonical:null,locked:false},{text:'狗',canonical:'狗',locked:true}],required_filters:null,llm_fallback_count:0,changed:false}});
        }
        if (url.pathname === '/api/adoption/questionnaire')
          return route.fulfill({json: {data_scope: 'bifor_synthetic_showcase', visual_browse: visualBrowse}});
        if (url.pathname === '/api/adoption/analysis/1') {
          return route.fulfill({json:{animal:{...dog,id:1},status:'analyzed',score:2,
            base_value:1.5,raw_margin:2,model_output:2,model_version:'fixture',
            analyzed_at:'2026-12-10T00:00:00Z',contributions_json:[{feature:'Age',value:12,shap:0.5}]}});
        }
        if (url.pathname === '/api/adoption/browse-page') {
          const {snapshot_id,page} = route.request().postDataJSON();
          const source=snapshots.get(snapshot_id);
          if(!source)return route.fulfill({status:409,json:{detail:'搜尋結果已失效'}});
          const rows=source.filter(row=>Object.entries(page.display_filters??{}).every(([field,value])=>row[field as keyof typeof row]===value));
          return route.fulfill({json:{changed:false,snapshot_id,page:{offset:page.offset,limit:page.limit,total:rows.length},recommendations:rows.slice(page.offset,page.offset+page.limit)}});
        }
        if (url.pathname === '/api/adoption/browse') {
          browseCalls++;
          const {query,criteria_text,criteria_rewrite,snapshot,page} = route.request().postDataJSON();
          if(failNextBrowse){failNextBrowse=false;return route.fulfill({status:503,json:{detail:'搜尋暫時失敗'}});}
          if (criteria_rewrite) {
            expect(criteria_text).toBe('打過針且狗');
            expect(criteria_rewrite).toEqual(['已接種疫苗','狗']);
            confirmedCalls++;
            return route.fulfill({json:{changed:false,query,recommendations:[dog]}});
          }
          if (criteria_text && criteria_text !== '已絕育且已接種疫苗的狗')
            return route.fulfill({status: 422, json: {detail: '照護條件無法完整解析'}});
          const recommendations=criteria_text?[]:[query?{...dog,visual_score:0.25}:dog];
          if(snapshot){
            const snapshot_id=String(browseCalls).padStart(48,'0');
            snapshots.set(snapshot_id,recommendations);
            return route.fulfill({json:{changed:false,query,snapshot_id,page:{offset:0,limit:page.limit,total:recommendations.length},recommendations}});
          }
          return route.fulfill({json:{changed:false,query,recommendations}});
        }
        return route.fulfill({status: 503, json: {detail: 'fixture'}});
      });
      await page.goto('/adoption');
      await expect(page.getByRole('article')).toContainText('測試犬');
      if (!process.env.SHELTER_VISUAL_FRONTEND) {
        const hero=page.locator('.shelter-adoption-hero');
        await expect(hero).toBeVisible();
        await expect(hero.getByRole('button')).toHaveCount(0);
        await expect(page.getByRole('article').getByRole('link')).toHaveCount(1);
        await expect(page.getByRole('link',{name:'查看詳情：測試犬'})).toHaveAttribute('href','/adoption/1');
        expect(await hero.evaluate(el=>el.scrollWidth<=el.clientWidth+1)).toBe(true);
      }
      await capture(page, width, 'rank');
      if (!process.env.SHELTER_VISUAL_FRONTEND) {
        await page.getByRole('link',{name:'查看詳情：測試犬'}).click();
        await expect(page).toHaveURL(/\/adoption\/1$/);
        await expect(page.getByRole('heading',{name:'SHAP 特徵貢獻'})).toBeVisible();
        await expect(page.getByText('年齡（月） · 特徵值 12 · 貢獻 +0.500000')).toBeVisible();
        await capture(page, width, 'analysis-detail');
        await page.getByRole('link',{name:'返回領養分析'}).click();
        await expect(page.getByRole('article')).toContainText('測試犬');
      }
      await page.getByLabel('描述想找的動物').fill(description);
      await page.getByRole('button', {name: '搜尋', exact: true}).click();
      await expect(page.getByRole('article')).toContainText('0.250');
      const oldLine=page.getByText('模型使用的英文描述',{exact:false});
      const newLine=page.getByText('外觀相似度不是領養成功率。',{exact:true});
      const line=process.env.SHELTER_VISUAL_FRONTEND?oldLine.or(newLine):newLine;
      await line.scrollIntoViewIfNeeded();
      await capture(page, width, 'search');
      if (!process.env.SHELTER_VISUAL_FRONTEND) {
        expect(await line.evaluate(p => p.scrollWidth <= p.clientWidth)).toBe(true);
        const checkbox = page.getByLabel('已絕育', {exact: true});
        await checkbox.focus();
        await expect(checkbox).toBeFocused();
        expect((await checkbox.boundingBox())?.width).toBe(20);
      }
      const beforeFilter=browseCalls;
      await page.getByLabel('已絕育', {exact: true}).check();
      await expect(page.getByRole('article')).toHaveCount(0);
      const empty=page.getByText('目前沒有符合條件的動物。',{exact:true});
      if(process.env.SHELTER_VISUAL_FRONTEND)await expect(empty.or(page.getByText('目前沒有符合條件的研究展示動物。',{exact:true}))).toBeVisible();
      else await expect(empty).toBeVisible();
      expect(browseCalls).toBe(beforeFilter);
      if (!process.env.SHELTER_VISUAL_FRONTEND) {
        // V7 removes the duplicate free-text care condition UI, not the API
        // contract (covered by native integration tests).
        await expect(page.getByLabel('必要照護條件（可留空）')).toHaveCount(0);
        await expect(page.getByRole('button',{name:'檢查並修正照護條件'})).toHaveCount(0);
        await expect(page.getByRole('group',{name:'逐一確認照護條件'})).toHaveCount(0);
        await capture(page,width,'care-filter-empty');
        await page.getByRole('button',{name:'清除篩選'}).click();
        await expect(page.getByRole('article')).toContainText('測試犬');
        expect(browseCalls).toBe(beforeFilter);
        failNextBrowse=true;
        await page.getByRole('button',{name:'搜尋',exact:true}).click();
        await expect(page.getByRole('alert').filter({hasText:'搜尋暫時失敗'})).toBeVisible();
        await capture(page,width,'browse-error');
        await page.getByRole('button',{name:'重試',exact:true}).click();
        await expect(page.getByRole('article')).toContainText('測試犬');
        expect(previewCalls).toBe(0);
        expect(confirmedCalls).toBe(0);
        await expect(page.getByRole('heading',{name:/認識每一隻動物，\s*找到適合彼此的家。/})).toBeVisible();
        await expect(page.getByRole('heading',{name:'領養媒合問卷'})).toHaveCount(0);
        visualBrowse=false;
        const beforeDisabled=browseCalls;
        await page.reload();
        await expect(page.getByRole('alert').filter({hasText:'領養搜尋暫時無法使用'})).toHaveCount(1);
        await expect(page.getByRole('alert').filter({hasText:'領養搜尋暫時無法使用'})).toBeVisible();
        await expect(page.getByRole('heading',{name:'領養媒合問卷'})).toHaveCount(0);
        await expect(page.getByRole('button',{name:'搜尋',exact:true})).toHaveCount(0);
        expect(browseCalls).toBe(beforeDisabled);
      }
    });
  });
}
