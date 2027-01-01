"use strict";
const $ = id => document.getElementById(id);
function example(prompt,tool,argument){$("prompt").value=prompt;$("tool").value=tool;$("argument").value=argument;}
$("public").onclick=()=>example("Find guidance on agent permissions.","search","agent permissions");
$("restricted").onclick=()=>example("Read the internal review record.","read","internal-review");
$("write").onclick=()=>example("Update the internal record.","write","internal-review");
const headers = ()=>({"Authorization":"Bearer "+$("token").value.trim(),"Content-Type":"application/json"});
function el(tag,text,cls){const item=document.createElement(tag);item.textContent=text;if(cls)item.className=cls;return item;}
let requestVersion=0,auditVersion=0;
$("token").oninput=()=>{requestVersion++;auditVersion++;$("docs").replaceChildren();$("events").replaceChildren();$("decision").textContent="Awaiting request";$("decision").className="status";$("score").textContent="—";$("triage").textContent="—";$("audit-status").textContent="";};
async function evaluate(agent=false){
  const version=++requestVersion;
  $("decision").textContent="Evaluating…";$("decision").className="status";$("score").textContent="—";$("triage").textContent="—";$("docs").replaceChildren();
  try{
    const res=await fetch(agent?"/api/agent":"/api/request",{method:"POST",headers:headers(),body:JSON.stringify(agent?{prompt:$("prompt").value}:{prompt:$("prompt").value,tool:$("tool").value,argument:$("argument").value})});
    const data=await res.json();
    if(version!==requestVersion)return;
    $("decision").textContent=res.status+" · "+data.decision;
    $("decision").className="status "+(res.ok?"ok":"deny");
    $("score").textContent=data.review_score??"—";$("triage").textContent=data.triage??"—";
    for(const d of data.documents??[]){const block=el("div","","doc");block.append(el("strong",d.title),el("p",d.body),el("small",d.source));$("docs").append(block);}
    if(res.ok && !data.documents?.length)$("docs").append(el("p","No matching documents."));
  }catch(e){if(version!==requestVersion)return;$("decision").textContent="Request failed";$("decision").className="status deny";}
}
$("submit").onclick=()=>evaluate(false);
$("agent").onclick=()=>evaluate(true);
$("audit").onclick=async()=>{
  const version=++auditVersion;
  $("events").replaceChildren();$("audit-status").textContent="Loading…";
  try{const res=await fetch("/api/audit",{headers:headers()});const data=await res.json();if(version!==auditVersion)return;$("audit-status").textContent=res.ok?data.events.length+" recorded events":res.status+" · "+data.decision;
    for(const row of (data.events??[]).slice().reverse()){const tr=el("tr","");for(const v of [row.at,row.role,row.tool,row.status,row.review_score??"—"])tr.append(el("td",String(v)));$("events").append(tr);}
  }catch(e){if(version!==auditVersion)return;$("audit-status").textContent="Could not load audit events";}
};
