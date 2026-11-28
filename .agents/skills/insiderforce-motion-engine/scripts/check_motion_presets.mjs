import {readFileSync} from 'node:fs';
import {resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {stripTypeScriptTypes} from 'node:module';
import assert from 'node:assert/strict';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'../../../..');
const folder=resolve(root,'remotion-test-v2/src');
const catalog=JSON.parse(readFileSync(resolve(folder,'motionPresets.catalog.json'),'utf8'));
let source=readFileSync(resolve(folder,'PresetMath.ts'),'utf8').replace("import catalog from './motionPresets.catalog.json';",`const catalog=${JSON.stringify(catalog)};`);
const code=stripTypeScriptTypes(source,{mode:'strip'});
const {samplePreset,connectorPoint}=await import(`data:text/javascript;base64,${Buffer.from(code).toString('base64')}`);
let samples=0;
for(const def of catalog.presets){
  for(const frame of [-20,0,1,2,5,8,13,20,40,100]){
    const a=samplePreset(def.id,frame,0),b=samplePreset(def.id,frame,0);
    assert.deepEqual(a,b);assert.ok(Object.values(a).every(Number.isFinite));assert.ok(a.opacity>=0&&a.opacity<=1);samples++;
  }
  const final=samplePreset(def.id,100,0);assert.equal(final.x,0);assert.equal(final.y,0);assert.equal(final.scale,1);assert.equal(final.rotate,0);assert.equal(final.blurX,0);assert.equal(final.blurY,0);
}
assert.throws(()=>samplePreset('not-a-preset',10));assert.throws(()=>samplePreset('word-lift',10,0,{duration:0}));
for(let i=0;i<=100;i++){const p=connectorPoint(i/100,330,180);assert.ok(p.x>=5&&p.x<=325);assert.ok(p.y>=36&&p.y<=144);assert.ok(p.y===36||p.y===144||p.x===148.5);}
console.log(`PASS: ${catalog.presets.length} presets, ${samples} deterministic samples, crisp rest states and on-path connector pulse.`);
