// Actual inline UI logic + minimal DOM fixture (not a browser/visual test).
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),{execFileSync}=require('node:child_process');
const root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'static/index.html'),'utf8');
const source=html.split('<script>')[1].split('</script>')[0];
const realCases=JSON.parse(execFileSync(process.env.PYTHON||'python3',['-c',
"import json; from dataclasses import asdict; from harness import Harness; cases={'rubric':'分析动机，评估理论，25%','topic':'国际学生如何使用学术支持？','feedback':'因此需要进一步解释证据。','plan':'14 天 2000 words 每天 2 小时'}; print(json.dumps({m:asdict(Harness().run(m,t)) for m,t in cases.items()},ensure_ascii=False))"
],{cwd:root,encoding:'utf8'}));
class Node{
 constructor(){this.hidden=new Set();this.classList={add:(...v)=>v.forEach(x=>this.hidden.add(x)),remove:(...v)=>v.forEach(x=>this.hidden.delete(x)),toggle:(v,set)=>set?this.hidden.add(v):this.hidden.delete(v),contains:v=>this.hidden.has(v)};this.children=[];this.textContent='';this.value='';this.options=[{},{}];this.dataset={};this.className='';}
 replaceChildren(...items){this.children=items} append(...items){this.children.push(...items)} addEventListener(){} setAttribute(){} focus(){}
}
const elements=new Map(),node=id=>{if(!elements.has(id))elements.set(id,new Node());return elements.get(id)};
const modes=['rubric','topic','feedback','plan'].map(mode=>{let n=new Node();n.dataset.mode=mode;return n});
const steps=['guard','route','context','tools','generation','validate'].map(step=>{let n=step==='generation'?node('generation-step'):new Node();n.dataset.step=step;return n});
const flatten=n=>[n.textContent,...n.children.map(flatten)].join(' ');
const errorResponse={error:'已脱敏的故障',provider:'deepseek',session:'a'.repeat(32),trace:[
 {stage:'输入检查',detail:'输入通过',status:'ok',t_ms:0},
 {stage:'路由',detail:'DeepSeek 模式',status:'ok',t_ms:1},
 {stage:'模型请求',detail:'第 1/3 次 · 发起',status:'ok',t_ms:3},
 {stage:'模型请求',detail:'第 1/3 次 · 失败',status:'error',t_ms:23}],usage:{requests:1,prompt_tokens:0,completion_tokens:0}};
let next={ok:false,json:async()=>errorResponse};
const ctx={document:{getElementById:node,querySelectorAll:selector=>selector.startsWith('#architecture')?steps:modes,createElement:()=>new Node()},
 fetch:async url=>url==='/api/config'?{ok:true,json:async()=>({live_ready:true,model:'deepseek-flash'})}:url==='/api/reset'?{ok:true,json:async()=>({ok:true})}:next,console};
vm.createContext(ctx);vm.runInContext(source,ctx);
(async()=>{
 node('material').value='fake study material';node('engine').value='deepseek';
 await vm.runInContext('execute()',ctx);
 assert.equal(node('result-label').textContent,'未完成');
 assert.equal(node('error').textContent,'已脱敏的故障');
 const bundle=node('trace-list').children.find(x=>x.className.includes('trace-bundle'));
 assert.match(bundle.className,/error/);assert.match(flatten(bundle),/模型请求 1/);assert.match(flatten(bundle),/20ms/);
 assert.match(node('stats').textContent,/模型调用尝试 1 次/);
 assert.equal(node('result').classList.contains('hidden'),true);
 assert.equal(node('scaffold').classList.contains('hidden'),true);
 assert.equal(steps[1].classList.contains('done'),true);
 assert.equal(steps[4].classList.contains('failed'),true);
 assert.equal(vm.runInContext('session',ctx),'a'.repeat(32));
 for(const [mode,data] of Object.entries(realCases)){
  next={ok:true,json:async()=>data};await vm.runInContext('execute()',ctx);
  assert.equal(node('result-label').textContent,'离线演示');
  assert.equal(node('scaffold').classList.contains('hidden'),false);
  assert.equal(node('generation-step').textContent,'⑤ 本地规则');
  assert.equal(steps[4].classList.contains('done'),true);
  assert.match(node('stats').textContent,/模型调用尝试 0 次/);
  const visible=flatten(node('scaffold-grid'));
  assert.match(visible,{rubric:/Bloom.*分析/s,topic:/选题自查.*操作化/s,feedback:/论证结构自查.*reasoning/s,plan:/时间预算.*28 h.*10 h.*18 h/s}[mode]);
  if(mode==='plan') console.log('PLAN DOM: '+visible);
 }
 vm.runInContext('renderScaffold({})',ctx);assert.equal(node('scaffold').classList.contains('hidden'),true);
 vm.runInContext('renderScaffold({"自查维度":["<img src=x onerror=alert(1)>"]})',ctx);
 assert.match(flatten(node('scaffold-grid')),/<img src=x onerror=alert\(1\)>/); // literal text nodes, not parsed HTML
 assert.equal(node('scaffold').classList.contains('hidden'),false);
 vm.runInContext('renderScaffold({"时间预算估算":null})',ctx);
 assert.match(flatten(node('scaffold-grid')),/暂未提供/);
 vm.runInContext('renderTrace([{stage:"模型请求",detail:"第 1/3 次 · 发起",status:"ok",t_ms:1},{stage:"工具调用",detail:"unpaired",status:"ok",t_ms:2},{stage:"模型请求",detail:"第 2/3 次 · 完成",status:"ok",t_ms:3}])',ctx);
 assert.equal(node('trace-list').children.length,3); // don't silently merge/drop mismatched events
 await vm.runInContext('reset()',ctx);
 assert.equal(node('scaffold').classList.contains('hidden'),true);
 assert.equal(node('trace-list').children.length,0);
 assert.equal(steps.some(x=>x.classList.contains('done')||x.classList.contains('failed')),false);
 assert.equal(node('generation-step').textContent,'⑤ Generation');
 assert.equal(node('pending').classList.contains('hidden'),true);
 console.log('PASS: real backend facts → frontend DOM fixture for four scaffolds; error pairing/duration, status, missing data, literal text, reset, and demo labeling. No visual browser claim.');
})().catch(e=>{console.error(e);process.exitCode=1});
