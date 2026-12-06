/** Capture/replay the real web-font responses, not replacement glyphs.
 * CI runs both checkouts sequentially from the candidate frontend directory.
 * Cache is run/attempt scoped, outside uploaded artifacts; evidence contains hashes only.
 */
import {createHash, randomUUID} from 'node:crypto';
import {link, mkdir, readFile, unlink, writeFile} from 'node:fs/promises';
import {rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import path from 'node:path';
import type {Page, Route} from '@playwright/test';

const hash = (value: string | Buffer) => createHash('sha256').update(value).digest('hex');
const maxBytes = 2 * 1024 * 1024;
const run = process.env.GITHUB_RUN_ID;
const cacheRoot = process.env.SHELTER_VISUAL_FONT_CACHE || (run
  ? path.join(process.cwd(), 'node_modules', '.cache', 'shelter-visual-fonts', `${run}-${process.env.GITHUB_RUN_ATTEMPT || '1'}`)
  : path.join(tmpdir(), 'shelter-visual-fonts-' + randomUUID()));
if (!process.env.SHELTER_VISUAL_FONT_CACHE && !run) process.once('exit', () => rmSync(cacheRoot,{recursive:true,force:true}));
export const fontResource = /^https:\/\/(?:fonts\.googleapis\.com|fonts\.gstatic\.com)\//;

type Asset = {url: string; agent: string; contentType: string; sha256: string; body: string};
type Download = {status: number; contentType: string; body: Buffer};
function verify(entry: Asset, url: string, agent: string): Buffer {
  const stylesheet = new URL(url).hostname === 'fonts.googleapis.com';
  // Google returned actual WOFF2 bytes with text/html on 2026-12-06.
  // Only the known font host may use this exception, and only with a WOFF2 header.
  const mime = stylesheet ? /^text\/css(?:;|$)/i : /^(?:font\/woff2|text\/html)(?:;|$)/i;
  if (!entry || entry.url !== url || entry.agent !== agent || typeof entry.body !== 'string' ||
      typeof entry.contentType !== 'string' || entry.body.length > Math.ceil(maxBytes / 3) * 4 || !mime.test(entry.contentType)) {
    const observed = typeof entry?.contentType === 'string'
      ? entry.contentType.slice(0,100).replace(/[^a-zA-Z0-9\/;= ._+-]/g,'?') : '(missing)';
    throw Error('Invalid visual font fixture metadata; content-type=' + observed);
  }
  const body = Buffer.from(entry.body, 'base64');
  if (!body.length || body.length > maxBytes || body.toString('base64') !== entry.body || hash(body) !== entry.sha256) {
    throw Error('Invalid visual font fixture digest');
  }
  if (!stylesheet && (body.length <= 48 || body.toString('ascii',0,4) !== 'wOF2' ||
      body.readUInt32BE(8) !== body.length || !body.readUInt16BE(12) || body.readUInt16BE(14) !== 0 ||
      body.readUInt32BE(16) < 12 + 16 * body.readUInt16BE(12) ||
      !body.readUInt32BE(20) || body.readUInt32BE(20) > body.length - 48)) {
    throw Error('Invalid WOFF2 font fixture header');
  }
  return body;
}

export async function readOrCaptureFont(root: string, url: string, agent: string,
    download: () => Promise<Download>): Promise<Asset> {
  if (!fontResource.test(url) || typeof agent !== 'string' || agent.length > 1024) throw Error('Unexpected font URL/agent');
  await mkdir(root, {recursive:true, mode:0o700});
  const file = path.join(root, hash(JSON.stringify([url, agent])) + '.json');
  const read = async () => {
    const entry = JSON.parse(await readFile(file, 'utf8')) as Asset;
    verify(entry, url, agent);
    return entry;
  };
  try { return await read(); } catch (e) { if ((e as NodeJS.ErrnoException).code !== 'ENOENT') throw e; }
  const fetched = await download();
  if (fetched.status !== 200 || fetched.body.length > maxBytes) throw Error('Font fixture upstream unavailable or oversized');
  const entry = {url, agent, contentType:fetched.contentType, sha256:hash(fetched.body), body:fetched.body.toString('base64')};
  verify(entry, url, agent);
  const temp = file + '.' + randomUUID() + '.tmp';
  try {
    await writeFile(temp, JSON.stringify(entry), {flag:'wx', mode:0o600});
    // Publish without overwrite: concurrent readers never observe partial bytes.
    try { await link(temp, file); } catch (e) { if ((e as NodeJS.ErrnoException).code !== 'EEXIST') throw e; }
    return await read();
  } finally { await unlink(temp).catch(e => { if (e.code !== 'ENOENT') throw e; }); }
}

const sessions = new WeakMap<Page, {assets:Map<string,string>; failures:string[]; pending:Map<string,Promise<Asset>>}>();
export async function installVisualFonts(page: Page, replayOnly = false) {
  const session = {assets:new Map<string,string>(), failures:[] as string[], pending:new Map<string,Promise<Asset>>()};
  sessions.set(page, session);
  await page.route(fontResource, async (route: Route) => {
    const request = route.request(), url = request.url();
    try {
      if (request.method() !== 'GET' || !['stylesheet','font'].includes(request.resourceType())) throw Error('Unexpected font resource request');
      const agent = request.headers()['user-agent'] || '';
      const key = JSON.stringify([url,agent]);
      let pending = session.pending.get(key);
      if (!pending) {
        pending = readOrCaptureFont(cacheRoot, url, agent, async () => {
          if (replayOnly) throw Error('Login requested a font absent from paired baseline');
          const response = await route.fetch({maxRedirects:0,maxRetries:0,timeout:20000});
          return {status:response.status(),contentType:response.headers()['content-type'] || '',body:await response.body()};
        });
        session.pending.set(key,pending);
      }
      const entry = await pending;
      session.assets.set(key,entry.sha256);
      // Preserve upstream MIME in the cached metadata; replay the identical bytes
      // using the correct MIME for the validated WOFF2 response.
      const body = verify(entry,url,agent);
      const contentType = new URL(url).hostname === 'fonts.gstatic.com' ? 'font/woff2' : entry.contentType;
      await route.fulfill({status:200,headers:{'content-type':contentType,'access-control-allow-origin':'*'},body});
    } catch (e) {
      session.failures.push(`${url}: ${String(e)}`);
      await route.abort('failed');
    }
  });
}

export function fontEvidence(page: Page) {
  const session = sessions.get(page);
  if (!session || session.failures.length) throw Error('Visual font fixture failed: '+JSON.stringify(session?.failures));
  return [...session.assets].sort(([a],[b])=>a.localeCompare(b)).map(([key,sha256])=>({url:JSON.parse(key)[0],sha256}));
}

/** Load the exact computed font and text of each visible login element,
 * including placeholders. No CSS override, screenshot mask, or tolerance change.
 */
export async function settleLoginFonts(page: Page) {
  await page.evaluate(async () => {
    const form = document.querySelector('form');
    if (!form) throw Error('Missing login form');
    const groups = new Map<string,string>();
    const add = (el:Element, text:string) => {
      if (!text.trim() || !el.getClientRects().length) return;
      const css = getComputedStyle(el);
      if (css.visibility !== 'visible' || !css.fontFamily.includes('Noto Sans TC')) return;
      const spec = `${css.fontStyle} ${css.fontWeight} ${css.fontSize} ${css.fontFamily}`;
      groups.set(spec,(groups.get(spec)||'') + text);
    };
    const walker = document.createTreeWalker(form, NodeFilter.SHOW_TEXT);
    for(let n=walker.nextNode();n;n=walker.nextNode()) if(n.parentElement)add(n.parentElement,n.textContent||'');
    form.querySelectorAll('input,textarea').forEach(el => {
      const input = el as HTMLInputElement;
      add(input,input.value || input.placeholder || '');
    });
    // Login before user interaction can briefly render either connection message
    // before the ready message. Capture their real glyph ranges on BOTH passes:
    // otherwise a fast baseline may never request the "嘗" subset that a slower
    // candidate requests during the initial React commit. Use the actual status
    // element's computed font; never mutate visible DOM or the font stylesheet.
    const status = form.querySelector('[role="status"]');
    if (!status) throw Error('Missing login connection status');
    add(status, '尚未確認後端連線；仍可嘗試登入。');
    add(status, '正在預先連線至後端，您可以先輸入密碼。');
    add(status, '後端已連線。');
    if (!groups.size) throw Error('Expected Noto Sans TC login typography');
    await Promise.all([...groups].map(async ([font,text]) => {
      const faces = await document.fonts.load(font,text);
      if (!faces.length || faces.some(face=>face.status!=='loaded') || !document.fonts.check(font,text)) throw Error('Login webfont not ready');
    }));
    await document.fonts.ready;
    await new Promise<void>(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())));
  });
  if (!fontEvidence(page).some(a=>a.url.startsWith('https://fonts.gstatic.com/'))) throw Error('No captured login font resource');
}
