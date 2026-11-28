import {readFileSync} from 'node:fs';
import {resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {stripTypeScriptTypes} from 'node:module';
import assert from 'node:assert/strict';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'../../../..');
const source=readFileSync(resolve(root,'remotion-test-v2/src/AdvancedMotionMath.ts'),'utf8');
const math=await import(`data:text/javascript;base64,${Buffer.from(stripTypeScriptTypes(source,{mode:'strip'})).toString('base64')}`);
const full={x:0,y:0,width:1,height:1},left={x:.075,y:.115,width:.16,height:.77},right={x:.59,y:.34,width:.325,height:.16};
for(let frame=-20;frame<150;frame++){
  const current=math.focusAt(frame,[full,left,right],[24,64]);
  assert.deepEqual(current,math.focusAt(frame,[full,left,right],[24,64]));
  math.validCrop(current);
  for(const [width,height] of [[960,820],[400,700],[300,140]]){
    const g=math.cropGeometry(1920,1080,width,height,current);
    assert.ok(g.left<=.00001&&g.top<=.00001,'source must cover the viewport');
    assert.ok(g.width+g.left>=width-.00001&&g.height+g.top>=height-.00001,'no exposed source edge');
  }
  for(let i=0;i<3;i++)assert.ok(Object.values(math.planePose(frame,0,18,i,3)).every(Number.isFinite));
}
assert.deepEqual(math.focusAt(23,[full,left],[24]),full);
const settled=math.focusAt(100,[full,left,right],[24,64]);
for(const key of Object.keys(right))assert.ok(Math.abs(settled[key]-right[key])<1e-12);
assert.throws(()=>math.validCrop({x:.9,y:0,width:.2,height:1}));
assert.throws(()=>math.cropGeometry(0,1080,960,820,full));
console.log('PASS: deterministic semantic crop relays, viewport coverage, depth transforms and invalid-source rejection.');
