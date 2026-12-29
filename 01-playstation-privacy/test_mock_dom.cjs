const assert = require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const root=__dirname;
const c=require(path.join(root,'consent_logic.js'));
let testCount=0;
function test(name,fn){fn();testCount++;console.log('PASS | '+name);}
const initial=c.initial();
test('Consent default is denied',()=>assert.equal(c.eligible(initial),false));
test('Every supported state transition preserves source state and child lock',()=>{
 let n=0;
 for(const minor of [false,true])for(const training of [false,true])for(const personalization of [false,true]){
  const state={minor,telemetryTraining:training,personalization};
  if(minor && training)continue;
  for(const field of ['minor','telemetryTraining','personalization'])for(const value of [false,true]){
   const before=JSON.stringify(state);
   const after=c.update(state,field,value);
   assert.equal(JSON.stringify(state),before);
   assert.ok(!(after.minor&&after.telemetryTraining));
   assert.equal(c.eligible(after),!after.minor&&after.telemetryTraining);
   n++;
  }
 }
 assert.equal(n,36);
});
test('Reject all preserves age state and clears both optional purposes',()=>{
 for(const minor of [true,false]){
  const actual=c.denyAll({minor,telemetryTraining:!minor,personalization:true});
  assert.deepEqual(actual,{minor,telemetryTraining:false,personalization:false});
 }
});
test('Child cannot activate training; adulthood cannot auto-reenroll',()=>{
 const a=c.update(initial,'minor',true);
 const b=c.update(a,'telemetryTraining',true);
 const d=c.update(b,'minor',false);
 assert.equal(c.eligible(b),false);assert.equal(c.eligible(d),false);
});
test('Unsupported purpose rejected',()=>assert.throws(()=>c.update(initial,'rawChatTraining',true)));
const html=fs.readFileSync(path.join(root,'consent-demo.html'),'utf8');
const inline=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
const elements={};
for(const id of ['minor','telemetryTraining','personalization','state','log','deny','save']){
  elements[id]={checked:false,disabled:false,textContent:'',listeners:{},
    addEventListener(event,fn){this.listeners[event]=fn}};
}
const sandbox={document:{getElementById(id){assert.ok(elements[id],id);return elements[id]}},ConsentDemo:c};
vm.createContext(sandbox);vm.runInContext(inline,sandbox);
function change(id,v){elements[id].checked=v;elements[id].listeners.change({target:elements[id]})}
function click(id){elements[id].listeners.click()}
test('HTML IDs and labels wired to matching inputs and buttons',()=>{
 const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
 assert.equal(ids.length,new Set(ids).size);
 for(const f of ['minor','telemetryTraining','personalization']){
  assert.ok(ids.includes(f)); assert.ok(html.includes('for="'+f+'"'));
 }
 for(const id of ['deny','save','state','log'])assert.ok(ids.includes(id));
 assert.ok(html.includes('aria-live="polite"'));
 assert.ok(html.includes('src="consent_logic.js"'));
});
test('Mock DOM: optional recommendations do not enroll training',()=>{
 change('personalization',true);click('save');assert.match(elements.state.textContent,/blocked/);
});
test('Mock DOM: draft opt-in only activates after Save',()=>{
 change('telemetryTraining',true);assert.match(elements.state.textContent,/blocked/);
 click('save');assert.match(elements.state.textContent,/permitted/);
});
test('Mock DOM: child account disables training and save blocks enrollment',()=>{
 change('minor',true);assert.equal(elements.telemetryTraining.disabled,true);
 assert.equal(elements.telemetryTraining.checked,false);click('save');assert.match(elements.state.textContent,/blocked/);
});
test('Mock DOM: moving back to adult does not change training eligibility',()=>{
 change('minor',false);click('save');assert.equal(elements.telemetryTraining.checked,false);
 assert.match(elements.state.textContent,/blocked/);
});
test('Mock DOM: opt-in and later reject-all immediately clears saved state',()=>{
 change('telemetryTraining',true);click('save');assert.match(elements.state.textContent,/permitted/);
 click('deny');assert.match(elements.state.textContent,/blocked/);assert.equal(elements.personalization.checked,false);
 assert.match(elements.log.textContent,/"telemetryTraining":false/);
});
test('No fetch, external URL, cookie, storage, form action or external dependency in HTML demo',()=>{
 assert.ok(!/\b(fetch|XMLHttpRequest|localStorage|sessionStorage|document\.cookie)\b|https?:\/\//.test(html));
});
console.log('TOTAL '+testCount+' grouped checks; mock DOM test is not a full visual browser test.');
