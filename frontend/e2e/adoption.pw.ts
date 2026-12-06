import {expect, test, type Page} from '@playwright/test';
import {execFileSync} from 'node:child_process';
import {mkdir, writeFile} from 'node:fs/promises';
import path from 'node:path';

const sha = execFileSync('git', ['rev-parse', 'HEAD'], {
  cwd: process.env.SHELTER_VISUAL_FRONTEND, encoding: 'utf8',
}).trim();
const dir = path.join('.evidence', sha);
const widths = [320, 360, 390, 768, 1024, 1280, 1440];
const description = 'longhaired'.repeat(14);

async function capture(page: Page, width: number, state: string) {
  await page.evaluate(() => document.fonts.ready);
  await mkdir(dir, {recursive: true});
  const png = state + '-' + width + '.png';
  await page.screenshot({path: path.join(dir, png), animations: 'disabled'});
  await writeFile(path.join(dir, png + '.json'), JSON.stringify({
    sha, run: process.env.GITHUB_RUN_ID || null, path: new URL(page.url()).pathname,
    width, height: 900, state, browser: page.context().browser()?.version(), data: 'mock',
    png, report: '../report/index.html', results: '../results',
  }, null, 2));
}

for (const width of widths) {
  test.describe(String(width), () => {
    test.use({viewport: {width, height: 900}});
    test('login', async ({page}) => {
      await page.route('**/healthz', r => r.fulfill({json: {status: 'ok'}}));
      await page.goto('/');
      await expect(page.getByRole('status')).toHaveText('後端已連線。');
      await capture(page, width, 'login');
      await expect(page.locator('form'))
        .toHaveScreenshot('login-' + width + '.png', {animations: 'disabled'});
    });
    test('adoption results and care filter', async ({page}) => {
      await page.addInitScript(() => sessionStorage.setItem('shelter_session',
        JSON.stringify({role: 'manager', user_id: 1})));
      const dog = {animal_id: 1, name: '測試犬', species: 'dog', breed: '米克斯', age_months: 12,
        dewormed: 'yes', vaccinated: 'yes', sterilized: 'no', health: 'healthy', predicted_adoption_speed: 2};
      await page.route('**/api/**', route => {
        const url = new URL(route.request().url());
        if (url.pathname === '/api/adoption/questionnaire')
          return route.fulfill({json: {data_scope: 'bifor_synthetic_showcase', visual_browse: true}});
        if (url.pathname === '/api/adoption/browse') {
          const {query} = route.request().postDataJSON();
          return route.fulfill({json: {changed: false, query, recommendations: [query ? {...dog, visual_score: 0.25} : dog]}});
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
    });
  });
}
