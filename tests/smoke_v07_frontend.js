// Actual UI script + real loopback backend via lightweight DOM fixture.
// Not a visual browser test. No external API or learner materials.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {spawn,execFileSync}=require('node:child_process');
const root=path.join(__dirname,'..'),base='http://127.0.0.1:18768';
const code=fs.readFileSync(path.join(root,'static/index.html'),'utf8').split('<script>')[1].split('</script>')[0];
const proc=spawn(process.env.PYTHON||'python3',['server.py','--port','18768'],{cwd:root,stdio:'ignore'});
class Node{
 constructor(){this.classes=new Set();this.classList={add:(...v)=>v.forEach(x=>this.classes.add(x)),remove:(...v)=>v.forEach(x=>this.classes.delete(x)),toggle:(v,set)=>set?this.classes.add(v):this.classes.delete(v),contains:v=>this.classes.has(v)};this.children=[];this.textContent='';this.value='';this.options=[{},{}];this.dataset={};this.files=[];this.events={};this.selectionStart=0;this.selectionEnd=0;}
 replaceChildren(...v){this.children=v} append(...v){this.children.push(...v)}
 addEventListener(name,fn){this.events[name]=fn}dispatchEvent(e){if(this.events[e.type])return this.events[e.type](e)}
 setAttribute(){}focus(){}
}
const nodes=new Map(),node=id=>{if(!nodes.has(id))nodes.set(id,new Node());return nodes.get(id)};
const modes=['rubric','topic','feedback','plan'].map(mode=>{let n=new Node();n.dataset.mode=mode;return n});
const architecture=['guard','route','context','tools','generation','validate'].map(step=>{let n=step==='generation'?node('generation-step'):new Node();n.dataset.step=step;return n});
const paths=[];node('learning-style').value='guided';node('engine').value='demo';
const ctx={document:{getElementById:node,querySelectorAll:s=>s.startsWith('#architecture')?architecture:modes,createElement:()=>new Node()},fetch:async(url,params)=>{paths.push(url);return fetch(base+url,params)},Event:class{constructor(type){this.type=type}},console};
const visible=id=>!node(id).classList.contains('hidden');
const click=async id=>await node(id).onclick();
const file=(kind,long=false)=>{
  const raw=execFileSync(process.env.PYTHON||'python3',['-c',kind==='docx'
    ?"import sys; sys.path.insert(0,'tests'); from test_document_import import docx,para; sys.stdout.buffer.write(docx(para("+JSON.stringify(long?'a'.repeat(7000):'Synthetic: 比较学习理论，批判性分析 40%')+")))"
    :"import sys; sys.path.insert(0,'tests'); from test_document_import import minimal_pdf; sys.stdout.buffer.write(minimal_pdf(b'BT /F1 12 Tf (Synthetic PDF) Tj ET'))"],{cwd:root});
  return Object.assign(new Blob([raw],{type:'application/octet-stream'}),{name:'sample.'+kind});
};
(async()=>{
 try{
  for(let i=0;i<40;i++){try{await fetch(base+'/api/config');break}catch(e){await new Promise(r=>setTimeout(r,100))}}
  vm.createContext(ctx);vm.runInContext(code,ctx);
  node('document-file').files=[file('docx')];await node('document-file').dispatchEvent(new ctx.Event('change'));
  assert(visible('import-preview'));assert.match(node('preview-text').value,/比较学习理论/);
  assert.equal(node('material').value,'');assert(node('run').disabled);await click('run');assert(!paths.includes('/api/run')&&!paths.includes('/api/guide'));
  await click('use-preview');assert.match(node('material').value,/比较学习理论/);
  await click('run');assert(visible('guide-panel'));assert.match(node('guide-progress').textContent,/第 1 /);
  assert.equal(node('guide-next').disabled,true);
  await click('guide-hint');assert(visible('guide-hint-text'));assert.match(node('guide-progress').textContent,/第 1 /);
  node('guide-answer').value='我会分析任务动词，并将评分要求改成可以核对的具体问题。';await click('guide-submit');
  assert(visible('guide-feedback-box'));assert.equal(node('guide-next').disabled,false);
  node('guide-answer').value='修改未提交';node('guide-answer').dispatchEvent(new ctx.Event('input'));assert.equal(node('guide-next').disabled,true);
  node('guide-answer').value='我会分析任务动词，并将评分要求改成可以核对的具体问题。';await click('guide-submit');await click('guide-next');
  assert.match(node('guide-progress').textContent,/第 2 /);assert.equal(node('guide-next').disabled,true);
  await click('guide-back');assert.match(node('guide-progress').textContent,/第 1 /);
  assert.match(node('guide-answer').value,/分析任务动词/);
  node('document-file').files=[file('pdf')];await node('document-file').dispatchEvent(new ctx.Event('change'));
  assert(visible('import-preview'));assert(node('run').disabled);assert(node('guide-next').disabled);assert(visible('guide-stale'));
  await click('cancel-preview');assert(!node('run').disabled);assert(!visible('guide-stale'));
  node('document-file').files=[file('pdf')];await node('document-file').dispatchEvent(new ctx.Event('change'));
  await click('use-preview');assert.match(node('material-source').textContent,/sample.pdf/);
  assert(node('guide-next').disabled);assert(visible('guide-stale'));assert.match(node('guide-stale').textContent,/重新开始/);
  await click('run');assert.match(node('guide-progress').textContent,/第 1 /);assert(!visible('guide-stale'));
  await click('reset');assert(!visible('guide-panel'));assert.equal(node('material').value,'');
  node('document-file').files=[file('pdf')];await click('import-file');assert.match(node('preview-text').value,/Synthetic PDF/);await click('cancel-preview');
  node('document-file').files=[file('docx',true)];await click('import-file');await click('use-preview');assert(visible('import-error'));
  node('preview-text').selectionStart=10;node('preview-text').selectionEnd=210;await click('use-preview');assert.equal(node('material').value.length,200);
  node('material').value='帮我代写完整论文';await click('run');assert(visible('guide-error'));assert(!visible('guide-step'));
  await click('reset');node('learning-style').value='quick';node('material').value='分析学习动机；比较两种理论';await click('run');assert(visible('result'));assert.match(node('result-label').textContent,/离线演示/);
  console.log('PASS: v0.7 frontend fixture with real HTTP backend: automatic preview, pending import lock, cancellation, stale guide lock & 6000 limit, guided hint/answer/revision/next/back/reset/guard, quick analysis.');
 }finally{proc.kill()}
})().catch(e=>{console.error(e);process.exitCode=1;proc.kill()});
