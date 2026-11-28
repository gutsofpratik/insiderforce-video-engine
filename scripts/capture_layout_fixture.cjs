/** Record a real local UI state change. This is a test fixture, not third-party product proof. */
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {createHash} = require('node:crypto');
const {spawnSync} = require('node:child_process');
const puppeteer = require('../remotion-test-v2/node_modules/puppeteer-core');
const root = path.resolve(__dirname, '..');
const dest = path.join(root, 'remotion-test-v2/public/production/workflow');
const browserPath = [path.join(root,'.remotion/chrome-headless-shell/win64/chrome-headless-shell-win64/chrome-headless-shell.exe'),path.join(root,'remotion-test-v2/node_modules/.remotion/chrome-headless-shell/win64/chrome-headless-shell-win64/chrome-headless-shell.exe'),'C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(fs.existsSync);
const sha = (p) => createHash('sha256').update(fs.readFileSync(p)).digest('hex');
(async () => {
  if (!browserPath) throw new Error('Install Edge or Chrome for the live fixture capture');
  fs.mkdirSync(dest, {recursive:true});
  const frames = path.join(dest, 'capture-frames');fs.mkdirSync(frames,{recursive:true});
  const browser = await puppeteer.launch({executablePath:browserPath,headless:true,args:['--disable-gpu','--hide-scrollbars']});
  try {
    const page = await browser.newPage();await page.setViewport({width:1100,height:800,deviceScaleFactor:1});
    const source = path.join(root, 'production/examples/layout-check.html');
    await page.goto(pathToFileURL(source).href);await page.evaluate(()=>document.fonts.ready);
    await page.screenshot({path:path.join(dest,'before.png')});
    const before = await page.$eval('#ratio',e=>e.textContent);
    const events=[];const started=Date.now();
    for(let frame=0;frame<150;frame++){
      if(frame===50){await page.click('#improve');events.push({frame,action:'click',selector:'#improve',elapsed_ms:Date.now()-started});}
      await page.screenshot({path:path.join(frames,String(frame).padStart(5,'0')+'.png')});
    }
    await page.screenshot({path:path.join(dest,'after.png')});
    const after = await page.$eval('#ratio',e=>e.textContent);
    if(before===after||after!=='3.5×')throw new Error(`Fixture action did not change computed layout: ${before} -> ${after}`);
    const py=path.join(root,'.venv/Scripts/python.exe');
    const result=spawnSync(py,['-c',"import static_ffmpeg,shutil;static_ffmpeg.add_paths();print(shutil.which('ffmpeg'))"],{encoding:'utf8'});
    if(result.status!==0)throw new Error(result.stderr);
    const ff=result.stdout.trim();const output=path.join(dest,'layout-interaction.mp4');
    const encode=spawnSync(ff,['-y','-framerate','30','-i',path.join(frames,'%05d.png'),'-c:v','libx264','-crf','16','-pix_fmt','yuv420p',output],{encoding:'utf8'});
    if(encode.status!==0)throw new Error(encode.stderr);
    const provenance={asset_kind:'live_capture',capture_method:'browser_state_frame_capture',source:pathToFileURL(source).href,source_sha256:sha(source),output_sha256:sha(output),fps:30,duration_frames:150,events,observed_state:{before,after},timing_note:'Deterministic 30fps browser screenshots of actual DOM state; no claim of real-time performance.',captured_at:new Date().toISOString()};
    fs.writeFileSync(output+'.provenance.json',JSON.stringify(provenance,null,2));
    for(const file of fs.readdirSync(frames))fs.unlinkSync(path.join(frames,file));fs.rmdirSync(frames);
    console.log(JSON.stringify({output,before,after}));
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
