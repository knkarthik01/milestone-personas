// Run with Node 22 and jsdom 26.1.0. No participant files are read or saved.
const fs=require('node:fs'),assert=require('node:assert/strict'),{JSDOM}=require('jsdom'),{spawnSync}=require('node:child_process');
function browser(file){
 const w=new JSDOM(fs.readFileSync(file,'utf8'),{runScripts:'dangerously',pretendToBeVisual:true,beforeParse(w){w.scrollTo=()=>{};w.confirm=()=>true;}}).window;
 return [w,id=>w.document.getElementById(id)];
}
let [w,q]=browser('spark-signoff.html');
assert.equal(q('data').textContent.trim().replaceAll('\r',''),fs.readFileSync('spark43-raw.csv','utf8').trim().replaceAll('\r',''));
for (let base of ['stock','java'])for(let scope of ['all','long'])for(let goal of [5,10,20]){
 const v=w.evaluate(base,scope,goal);
 assert.equal(v.ok,scope==='long'&&(base==='stock'||goal===5));
 assert.equal(v.count,v.items.length);
 assert.equal(v.bad.length,scope==='all'&&base==='stock'?2:0);
}
assert.equal(q('save').disabled,true);q('action').selectedIndex=1;q('reason').value='Rehearse rollback';q('reason').oninput();
assert.equal(q('save').disabled,false);assert(w.note().includes('Rehearse rollback'));
q('base').value='java';q('base').onchange();assert.equal(q('save').disabled,true);assert.equal(q('reason').value,'Rehearse rollback');
q('reset').click();assert.equal(q('reason').value,'');w.close();
const records=[],cover=Array(8).fill(0);
for(let slot=1;slot<=20;slot++){
 let [p,e]=browser('review-pilot.html');
 e('code').value='R'+String(slot).padStart(2,'0');e('entry').querySelector('input[type=checkbox]').checked=true;
 e('entry').requestSubmit();
 for(let i=0;i<8;i++){
  const task=p.schedule(slot-1)[i][0];
  e([0,2,5,7].includes(task)?'yes':'no').click();e('confidence').value='4';e('effort').value=i===1?'skip':'3';e('rate').requestSubmit();
 }
 assert(e('download'));let rec=JSON.parse(p.payload());records.push(rec);
 assert.equal(new Set(rec.rows.map(r=>r.task)).size,8);
 assert.equal(rec.rows.filter(r=>r.checked).length,4);
 assert.equal(rec.rows.filter(r=>r.checked&&r.approved).length,2);
 rec.rows.forEach(r=>cover[r.task]+=Number(r.checked));
 e('quit').click();assert.equal(JSON.parse(p.payload()).rows.length,0);p.close();
}
assert(cover.every(x=>x===10));
const result=spawnSync('python',['-c',`import sys,json,score_pilot as s
r=json.load(sys.stdin)
for rec in r:
 s.validate(rec)
 assert s.scores(rec['rows'])['accuracy (%)']==100
s.summarize(r)
for bad in [[r[0],r[0]],[dict(r[0],rows=[])] ]:
 try:s.summarize(bad)
 except ValueError:continue
 raise RuntimeError('invalid input accepted')`],{input:JSON.stringify(records),encoding:'utf8'});
assert.equal(result.status,0,result.stderr);
console.log('PASS: source CSV, 12 scenarios, decision reset, 20 simulated sessions, 160 decisions, balance, discard and scoring checks.');
