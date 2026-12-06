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
