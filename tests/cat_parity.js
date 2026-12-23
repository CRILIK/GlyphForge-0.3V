'use strict';
const assert=require('node:assert/strict');
global.window={};
require('../app/src/main/assets/character-catalog.js');
require('../app/src/main/assets/characters.js');
const {render:R,ids}=window.GlyphCharacters,z=Array(8).fill(0);
assert.equal(ids.length,100);
assert.equal(new Set(ids).size,100);
const quiet=new Set();
for(const m of ids){
 const off=R(m,z,0,0,0,1.6,1);
 assert.equal(off.length,169);
 assert(off.some(v=>v>0),m+' empty');
 assert.deepEqual(off,R(m,z,0,0,7.3,1.6,1),m+' moves in silence');
 quiet.add(off.map(v=>v>0?1:0).join(''));
 let poses=new Set(), shades=new Set();
 for(const group of [[0,1],[2,3,4],[5,6,7]])for(const t of [0,.125,.25,.375,.5,.75,1,1.25,1.5,2]){
  const b=z.map((v,i)=>group.includes(i)?.9:0);
  const a=R(m,b,.6,0,t,1.6,1),dim=R(m,b,.6,0,t,1.6,.2);
  assert(a.every((v,k)=>Number.isInteger(v)&&v>=0&&v<=255&&(!(v)||(k%13-6)**2+(Math.floor(k/13)-6)**2<=41)),m+' mask');
  assert(a.every((v,k)=>dim[k]<=v),m+' brightness');
  a.filter(v=>v>0).forEach(v=>shades.add(v));
  poses.add(a.map(v=>v>0?1:0).join(''));
 }
 assert(poses.size>=2,m+' no pose changes');
 assert(shades.size>=2,m+' no shades');
}
assert.equal(quiet.size,100,'Each resting silhouette must be distinct');
console.log('Catalog: 100 distinct silhouettes, movement, shades, mask and quiet-pose checks passed');
if(process.argv.includes('--catalog-only'))process.exit(0);
let n=0,bad=0;const covered=new Set();
for(const l of require('fs').readFileSync(0,'utf8').trim().split('\n')){
 const {m,i,o}=JSON.parse(l),b=i.slice(0,8),[rms,beat,t,s,br]=i.slice(8);
 const j=R(m,b,rms,beat,t,s,br);n++;covered.add(m);
 if(j.some((v,k)=>Math.abs(v-o[k])>1||(v&&(k%13-6)**2+(Math.floor(k/13)-6)**2>41))){if(bad<5)console.error(m,i);bad++;}
}
assert.equal(n,10000);assert.equal(covered.size,100);assert.equal(bad,0);
console.log({frames:n,mismatch:bad});
