import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
const base=process.env.LAB_BASE;
const operator=process.env.LAB_OPERATOR, auditor=process.env.LAB_AUDITOR;
class Element{
  constructor(){this.value="";this.textContent="";this.className="";this.children=[];}
  append(...children){this.children.push(...children);}
  replaceChildren(){this.children=[];}
}
const elements=new Map();
for(const id of ["token","prompt","tool","argument","submit","agent","public","restricted","write","decision","score","triage","docs","audit","events","audit-status"])elements.set(id,new Element());
const document={getElementById:id=>elements.get(id),createElement:()=>new Element()};
vm.runInNewContext(fs.readFileSync("web/app.js","utf8"),{document,fetch:(path,opt)=>fetch(base+path,opt)});
const $=id=>elements.get(id);
const text=el=>[el.textContent,...el.children.map(text)].join(" ");
$("token").value=operator;$("public").onclick();await $("submit").onclick();
assert.match($("decision").textContent,/^200/);assert.match(text($("docs")),/Agent permissions/);console.log("PASS public retrieval and rendering");
$("restricted").onclick();await $("submit").onclick();
assert.match($("decision").textContent,/^404/);assert.equal($("docs").children.length,0);console.log("PASS restricted access denial and stale content cleared");
$("write").onclick();await $("submit").onclick();assert.match($("decision").textContent,/^403/);console.log("PASS unauthorized write feedback");
await $("audit").onclick();assert.match($("audit-status").textContent,/^403/);console.log("PASS audit access denied for operator");
$("token").value=auditor;await $("audit").onclick();assert.match($("audit-status").textContent,/recorded events/);assert.ok($("events").children.length>=4);console.log("PASS authorized telemetry rendering");
$("restricted").onclick();await $("submit").onclick();assert.match(text($("docs")),/DEMO-REVIEW-723/);console.log("PASS auditor authorized record");
$("token").value="invalid";await $("submit").onclick();assert.match($("decision").textContent,/^401/);assert.equal($("docs").children.length,0);console.log("PASS expired/invalid session clears previous response");

$("token").value=operator;await $("agent").onclick();assert.match($("decision").textContent,/^503/);console.log("PASS disabled local LLM reported without simulated output");

$("token").value=auditor;$("restricted").onclick();await $("submit").onclick();await $("audit").onclick();assert.match(text($("docs")),/DEMO-REVIEW-723/);$("token").value=operator;$("token").oninput();assert.equal($("docs").children.length,0);assert.equal($("events").children.length,0);console.log("PASS token change immediately clears private results and audit");
$("token").value=auditor;$("restricted").onclick();const pending=$("submit").onclick();$("token").value=operator;$("token").oninput();await pending;assert.equal($("docs").children.length,0);assert.equal($("decision").textContent,"Awaiting request");console.log("PASS stale in-flight result discarded after session change");
