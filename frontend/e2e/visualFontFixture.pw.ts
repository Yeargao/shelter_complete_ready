import {test, expect} from '@playwright/test';
import {mkdtemp, readdir, rm, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {readOrCaptureFont} from './visualFontFixture';

test('font capture/replay retains real bytes and rejects damaged cache', async () => {
  const root=await mkdtemp(path.join(tmpdir(),'font-fixture-test-'));
  const url='https://fonts.googleapis.com/css2?family=fixture';
  let calls=0;
  try {
    const captured=await readOrCaptureFont(root,url,'fixture-agent',async()=>{
      calls++;return {status:200,contentType:'text/css',body:Buffer.from('@font-face {}')};
    });
    const replay=await readOrCaptureFont(root,url,'fixture-agent',async()=>{throw Error('must not fetch again');});
    expect(captured).toEqual(replay);expect(calls).toBe(1);
    const file=path.join(root,(await readdir(root))[0]);
    await writeFile(file,JSON.stringify({...captured,sha256:'0'.repeat(64)}));
    await expect(readOrCaptureFont(root,url,'fixture-agent',async()=>{throw Error('must not silently refresh');})).rejects.toThrow('digest');
    await expect(readOrCaptureFont(root,'https://evil.example/font','fixture-agent',async()=>{throw Error('must not fetch');})).rejects.toThrow('Unexpected');
  } finally { await rm(root,{recursive:true,force:true}); }
});

// Synthetic header only: tests metadata bounds, not font decoding or glyph quality.
// Real WOFF2 bytes must still be decoded by Chromium in paired visual tests.
test('mislabeled font bytes keep strict header, MIME and replay checks', async () => {
  const root=await mkdtemp(path.join(tmpdir(),'font-mime-test-'));
  const font='https://fonts.gstatic.com/l/font?kit=fixture';
  const body=Buffer.alloc(64);
  body.write('wOF2',0,'ascii');body.writeUInt32BE(0x00010000,4);
  body.writeUInt32BE(body.length,8);body.writeUInt16BE(1,12);
  body.writeUInt32BE(32,16);body.writeUInt32BE(8,20);
  const capture=(url:string,contentType:string,bytes:Buffer)=>readOrCaptureFont(root,url,'fixture-agent',async()=>({status:200,contentType,body:bytes}));
  try {
    const captured=await capture(font,'text/html; charset=utf-8',body);
    expect(captured.contentType).toBe('text/html; charset=utf-8');
    expect(Buffer.from(captured.body,'base64')).toEqual(body);
    expect(await readOrCaptureFont(root,font,'fixture-agent',async()=>{throw Error('must replay');})).toEqual(captured);
    await expect(capture(font+'-html','text/html',Buffer.from('<html>not a font</html>'))).rejects.toThrow('WOFF2');
    await expect(capture(font+'-fake','font/woff2',Buffer.from('<html>not a font</html>'))).rejects.toThrow('WOFF2');
    await expect(capture(font+'-short','text/html',body.subarray(0,60))).rejects.toThrow('WOFF2');
    await expect(capture(font+'-mime','application/json',body)).rejects.toThrow('metadata');
    await expect(capture('https://fonts.googleapis.com/css2?family=bad','text/html',body)).rejects.toThrow('metadata');
  } finally { await rm(root,{recursive:true,force:true}); }
});
