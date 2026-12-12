"""Builds dashboard/index.html (single self-contained file) from eda_summary.json and AI_INSIGHTS.md."""
import json, re

s = json.load(open("eda_summary.json"))
insight = open("AI_INSIGHTS.md").read()
bullets = re.findall(r"^- (.+)$", insight.split("## Customer segments")[0], flags=re.M)
actions = re.findall(r"^\d\. (.+)$", insight, flags=re.M)
clean = lambda t: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t.replace("<", "&lt;"))
data = {"cube": s["cube"], "feats": s["top_features"], "seg": s["segments"], "model": s["model"], "dq": s["data_quality"],
        "ds": s["dataset"], "bullets": [clean(b) for b in bullets], "actions": [clean(a) for a in actions]}

html = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Customer Churn Intelligence Dashboard</title>
<style>
:root{--bg:#0B1020;--panel:#111832;--line:#1F2A4D;--text:#E5E7EB;--mute:#94A3B8;--cy:#22D3EE;--mg:#F472B6;--lime:#A3E635;--vi:#A78BFA;--am:#FBBF24}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 20% 0,#16204a 0,var(--bg) 45%);color:var(--text);font:14px/1.5 system-ui,Segoe UI,Roboto,sans-serif;padding:16px;max-width:1150px;margin:auto}
h1{font-size:22px;margin:4px 0}h1 span{color:var(--cy)}h2{font-size:14px;margin:0 0 10px;color:var(--cy);text-transform:uppercase;letter-spacing:.08em}
.sub{color:var(--mute);margin-bottom:14px}.grid{display:grid;gap:12px}.k{grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}.two{grid-template-columns:repeat(auto-fit,minmax(300px,1fr))}
.card{background:linear-gradient(160deg,var(--panel),#0e1530);border:1px solid var(--line);border-radius:14px;padding:14px;box-shadow:0 0 18px rgba(34,211,238,.06)}
.kpi b{display:block;font-size:26px;color:var(--lime)}.kpi.r b{color:var(--mg)}.kpi small{color:var(--mute)}
.f{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0}.f label{font-size:12px;color:var(--mute);display:block}select{background:var(--panel);color:var(--text);border:1px solid var(--line);border-radius:8px;padding:7px 10px;min-width:150px}
.row{display:grid;grid-template-columns:110px 1fr 54px;gap:8px;align-items:center;margin:7px 0;font-size:12px}.bar{height:14px;border-radius:7px;background:var(--line);overflow:hidden}.bar i{display:block;height:100%;border-radius:7px;transition:width .5s}
table{width:100%;border-collapse:collapse;font-size:12px}td,th{padding:6px 4px;border-bottom:1px solid var(--line);text-align:left}th{color:var(--mute);font-weight:600}
ul{margin:0;padding-left:18px}li{margin:5px 0}.tag{display:inline-block;padding:2px 8px;border-radius:99px;background:#1b2552;color:var(--cy);font-size:11px;margin-right:4px}
footer{color:var(--mute);font-size:12px;margin:16px 0}b{color:#fff}
</style></head><body>
<h1>Customer Churn <span>Intelligence</span> Dashboard</h1>
<div class="sub">Week 2 · Data Cleaning &amp; EDA · AI/ML Internship, Next Gen Software Hub · Nikhil Chary Sriramoju</div>
<div class="f">
<div><label>Contract</label><select id="fc"></select></div>
<div><label>Internet service</label><select id="fi"></select></div>
<div><label>Auto-pay</label><select id="fa"></select></div></div>
<div class="grid k" id="kpis"></div><br>
<div class="grid two">
<div class="card"><h2>Churn rate by tenure (months)</h2><div id="c1"></div></div>
<div class="card"><h2>Churn rate by contract</h2><div id="c2"></div></div>
<div class="card"><h2>Churn rate by internet service</h2><div id="c3"></div></div>
<div class="card"><h2>Top features (3 methods combined)</h2><div id="c4"></div></div></div><br>
<div class="grid two">
<div class="card"><h2>Customer segments (K-Means)</h2><table id="seg"></table></div>
<div class="card"><h2>Model and data quality</h2><div id="model"></div></div>
<div class="card" style="grid-column:1/-1"><h2>AI-generated insights</h2><ul id="ins"></ul><h2 style="margin-top:14px">Suggested actions (hypotheses to test)</h2><ul id="act"></ul></div></div>
<footer>Synthetic dataset in the Telco schema. Charts react to the filters above. Source: <span class="tag">notebook</span><span class="tag">eda_summary.json</span></footer>
<script>
const D=__DATA__;
const $=id=>document.getElementById(id), ALL="All";
const fill=(id,key)=>{const v=[ALL,...new Set(D.cube.map(r=>r[key]))];$(id).innerHTML=v.map(x=>`<option>${x}</option>`).join("");$(id).onchange=draw};
fill("fc","Contract");fill("fi","InternetService");fill("fa","is_autopay");
const sum=(a,k)=>a.reduce((t,r)=>t+r[k],0);
function bars(id,rows,color){$(id).innerHTML=rows.map(r=>`<div class="row"><span>${r.l}</span><div class="bar"><i style="width:${Math.min(100,r.v)}%;background:${color}"></i></div><b>${r.v.toFixed(1)}%</b></div>`).join("")||"<small>No customers match</small>"}
function group(rows,key,order){const m={};rows.forEach(r=>{(m[r[key]]=m[r[key]]||{n:0,c:0}).n+=r.n;m[r[key]].c+=r.churned});
 return (order||Object.keys(m)).filter(k=>m[k]).map(k=>({l:k,v:m[k].c/m[k].n*100}))}
function draw(){
 const f=r=>($("fc").value==ALL||r.Contract==$("fc").value)&&($("fi").value==ALL||r.InternetService==$("fi").value)&&($("fa").value==ALL||r.is_autopay==$("fa").value);
 const rows=D.cube.filter(f),n=sum(rows,"n"),c=sum(rows,"churned");
 $("kpis").innerHTML=[["Customers",n.toLocaleString(),""],["Churn rate",n?(c/n*100).toFixed(1)+"%":"-","r"],["Churned customers",c.toLocaleString(),"r"],
  ["Avg monthly bill",n?"$"+(sum(rows,"monthly")/n).toFixed(0):"-",""],["Monthly revenue lost",n?"$"+Math.round(sum(rows,"lost")).toLocaleString():"-","r"]]
  .map(k=>`<div class="card kpi ${k[2]}"><small>${k[0]}</small><b>${k[1]}</b></div>`).join("");
 bars("c1",group(rows,"tenure_group",["0-12","13-24","25-48","49-72"]),"var(--mg)");
 bars("c2",group(rows,"Contract",["Month-to-month","One year","Two year"]),"var(--am)");
 bars("c3",group(rows,"InternetService"),"var(--vi)");}
draw();
const mx=Math.max(...D.feats.map(f=>f.score));
$("c4").innerHTML=D.feats.map(f=>`<div class="row"><span title="${f.feature}" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${f.feature}</span><div class="bar"><i style="width:${f.score/mx*100}%;background:var(--cy)"></i></div><b>${f.score.toFixed(2)}</b></div>`).join("");
$("seg").innerHTML="<tr><th>Segment</th><th>Cust.</th><th>Churn</th><th>Tenure</th><th>Bill</th></tr>"+D.seg.map(s=>`<tr><td><b>${s.segment}</b></td><td>${s.customers}</td><td>${s["churn_%"]}%</td><td>${s.avg_tenure}</td><td>$${s.avg_monthly}</td></tr>`).join("");
const m=D.model;
$("model").innerHTML=`<table><tr><td>ROC-AUC (baseline RF)</td><td><b>${m.auc}</b></td></tr><tr><td>Top-decile churn rate</td><td><b>${m.top_decile_churn}%</b></td></tr><tr><td>Top-decile lift</td><td><b>${m.top_decile_lift}x</b></td></tr>
<tr><td>Data quality: raw to cleaned</td><td><b>${D.dq.raw.Overall}% to ${D.dq.cleaned.Overall}%</b></td></tr><tr><td>Rows: raw to cleaned</td><td><b>${D.ds.raw_rows} to ${D.ds.clean_rows}</b></td></tr></table>`;
$("ins").innerHTML=D.bullets.map(b=>`<li>${b}</li>`).join("");$("act").innerHTML=D.actions.map(b=>`<li>${b}</li>`).join("");
</script></body></html>"""
html = html.replace("__DATA__", json.dumps(data, separators=(",", ":")))
open("dashboard/index.html", "w").write(html)
print("dashboard size KB:", round(len(html) / 1024, 1))
