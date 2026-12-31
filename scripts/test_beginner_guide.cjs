const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const html = fs.readFileSync('site/guide/index.html','utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
new vm.Script(script);
const beforeDOM = script.split('// Bind browser events')[0];
const ctx = vm.createContext({});
vm.runInContext(beforeDOM,ctx);
ctx.SCENES=vm.runInContext('SCENES',ctx);
const base={route:'learn',result:'pr',connection:'yes',connected:'yes',build:'ready',isolation:'yes'};
const cases=[];
for(const github of ['yes','no','unknown'])for(const desktop of ['yes','skip'])for(const factory of ['yes','skip'])for(const publish of ['yes','skip']){
  const a={...base,github,desktop,factory,publish,ai:'muse',theme:'サイコロ'};
  const scenes=ctx.visibleScenes(a);
  const ids=Array.from(scenes,s=>s.id);
  assert.equal(ids.length,new Set(ids).size);
  assert.equal(ids[0],'home');
  assert.equal(ids.at(-1),'finish');
  assert.equal(ids.includes('github-note'),github!=='yes');
  assert.equal(ids.includes('s4b-pages'),publish==='yes');
  assert.ok(ids.indexOf('s3b-pr')<ids.indexOf('q-publish'));
  assert.equal(ids.includes('s5-desktop'),desktop==='yes');
  assert.equal(ids.includes('s6-install'),desktop==='yes');
  assert.equal(ids.includes('s7-pat2'),factory==='yes');
  assert.equal(ids.includes('s8-first'),factory==='yes');
  assert.ok(!scenes.some(s=>s.kind==='quiz'||s.praise||s.kind==='explain'));
  for(const s of scenes){
    const body=typeof s.text==='function'?s.text(a):s.text;
    assert.ok(['home','reference'].includes(s.id)?ctx.panelHTML(s).length>0:typeof body==='string'&&body.length>0,s.id);
    if(s.prompt){const p=typeof s.prompt==='function'?s.prompt(a):s.prompt;assert.ok(p);}
  }
  cases.push(ids.length);
}
assert.equal(cases.length,24);
const web=ctx.SCENES.find(s=>s.id==='s3a-web').prompt({...base,theme:'サイコロ'});
assert.ok(web.includes('【練習用リポジトリのURL】')&&web.includes('サイコロ')&&web.includes('mainには直接反映しない'));
assert.ok(!web.includes('muse-practice'));
assert.ok(ctx.SCENES.find(s=>s.id==='s7-pat2').text.includes('AIには渡しません'));
assert.ok(ctx.SCENES.find(s=>s.id==='s1a-repo').doList.some(x=>x.endsWith('｜「Private」（非公開）を選びましょう。')));
assert.ok(!ctx.visibleScenes({...base,publish:''}).some(s=>s.id==='s4b-pages'));
assert.ok(!ctx.SCENES.some(s=>s.id==='q-visibility'));
assert.ok(ctx.SCENES.find(s=>s.id==='s4b-pages').prompt().includes('公開設定は変更しない'));
assert.ok(ctx.SCENES.find(s=>s.id==='s4b-pages').text().includes('先にAIに点検'));
assert.ok(ctx.SCENES.find(s=>s.id==='s5-desktop').text.includes('最初から入っているわけではありません'));
console.log('Guide syntax and 24 branch combinations passed; scenes per route:',Math.min(...cases),'-',Math.max(...cases));

for(const publish of ['yes','skip']) { const ids=Array.from(ctx.visibleScenes({...base,github:'yes',publish,desktop:'skip',factory:'skip'}),s=>s.id); assert.ok(ids.indexOf('s3-preview')<ids.indexOf('s3b-pr')); assert.ok(ids.includes('s3-preview')); }
assert.ok(web.includes('固定commit')&&web.includes('HTMLファイル'));
const preview=ctx.SCENES.find(s=>s.id==='s3-preview'); assert.ok(preview.text(base).includes('Pagesもマージも不要')); assert.ok(preview.links.some(l=>l.url==='examples/preview.html')); assert.equal(fs.readFileSync('site/guide/examples/preview.html','utf8'),fs.readFileSync('templates/web-minimal/index.html','utf8'));
const wf=fs.readFileSync('templates/web-minimal/.github/workflows/html-preview.yml','utf8'); assert.ok(wf.includes('contents: read')&&wf.includes('head.repo.full_name == github.repository')&&wf.includes('persist-credentials: false')&&wf.includes('sha256sum index.html')&&!wf.includes('deploy-pages')&&!wf.includes('pages: write')); console.log('Preview before merge, exact sample and optional no-deployment workflow checked');

const publishChoice=ctx.SCENES.find(s=>s.id==='q-publish');
const publishScene=ctx.SCENES.find(s=>s.id==='s4b-pages');
assert.ok(publishChoice.text.includes('お互いの工夫を参考に')&&publishChoice.text.includes('オープンソース'));
assert.deepEqual(Array.from(publishChoice.choices,c=>c.v),['ask','yes','skip']);
assert.ok(publishChoice.trouble.includes('HTTPSやサーバー'));
assert.ok(!publishChoice.text.includes('非公開のままで十分'));
assert.ok(publishChoice.choices.some(c=>c.v==='skip'&&c.label==='今は公開しない'));
assert.ok(publishScene.points[0].includes('使ったり改造したりしてよいことにはなりません')&&publishScene.points[0].includes('ライセンス（使ってよい条件）'));
assert.ok(publishScene.points.some(x=>x.includes('コピーは回収できない')));
assert.ok(publishScene.prompt().includes('個人情報')&&publishScene.prompt().includes('未確認範囲')&&publishScene.prompt().includes('本人承認後'));
assert.ok(publishScene.doList[0].includes('練習用')&&publishScene.doList[0].includes('ここで履歴も公開'));
const review=ctx.SCENES.find(s=>s.id==='review');
assert.ok(review.prompt().includes('公開・権限追加はしない')&&review.prompt().includes('未確認範囲'));
assert.ok(!ctx.visibleScenes({...base,publish:'ask'}).includes(publishScene));
console.log('Approved publication copy, optional hosting and explicit owner approval checked');

// 2026-12-09 acceptance fixes: optional repo URL fills prompts, phases match the scene, resume notice
assert.equal(ctx.normRepo(' https://github.com/user-1/app-practice.git/ '),'https://github.com/user-1/app-practice');
for(const bad of ['http://github.com/a/b','https://github.com/a','https://evil.example/a/b','https://github.com/a/b?x=1','https://github.com/a/b c','javascript:alert(1)'])assert.equal(ctx.normRepo(bad),'',bad);
assert.ok(ctx.SCENES.find(s=>s.id==='s1a-repo').repoInput);
vm.runInContext("repoUrl='https://github.com/user-1/app-practice'",ctx);
const filled=ctx.SCENES.find(s=>s.id==='s3a-web').prompt({...base,theme:'サイコロ'});
assert.ok(filled.startsWith('https://github.com/user-1/app-practice ')&&!filled.includes('【練習用リポジトリのURL】'));
assert.ok(!ctx.SCENES.find(s=>s.id==='s2-read').text({ai:'muse'}).includes('置き換え'));
vm.runInContext("repoUrl=''",ctx);
assert.ok(ctx.SCENES.find(s=>s.id==='s2-read').text({ai:'muse'}).includes('置き換え'));
assert.equal(ctx.SCENES.find(s=>s.id==='s3-preview').phase,2);
assert.equal(ctx.SCENES.find(s=>s.id==='s3b-pr').phase,2);
assert.ok(/data-phase="2">(<[^>]+>)*試す・(<[^>]+>)*公開</.test(html));
assert.ok(html.includes('id="resumeFresh"')&&!html.includes('id="resumeGo"'));
console.log('Optional repo URL, phase labels and resume notice checked');
const read=ctx.SCENES.find(s=>s.id==='s2-read');
assert.ok(read.doList({ai:'chatgpt'}).some(x=>x.includes('「Only select repositories」')));
assert.ok(read.trouble({ai:'muse'}).includes('Meta Muse AI')&&!read.trouble({ai:'claude'}).includes('Muse'));
assert.ok(!html.includes('パスワードや認証コードはAIにも渡しません')&&!read.trouble({}).includes('パスワード'));
assert.ok(ctx.SCENES.find(s=>s.id==='s3a-web').note.includes('パスワード'));
const setup=ctx.SCENES.find(s=>s.id==='s7-pat2');
assert.ok(setup.prompt().includes('Private')&&setup.prompt().includes('PATやパスワードは求めない')&&setup.prompt().includes('書き込めない'));
{const ids=ctx.SCENES.map(s=>s.id);const i=ids.indexOf('future-use');assert.equal(JSON.stringify(ids.slice(i,i+6)),JSON.stringify(['future-use','factory-why','factory-what','factory-author','reference','q-factory']));assert.ok(ctx.SCENES.find(s=>s.id==='factory-what').text.includes('承認すれば'));assert.ok(ctx.SCENES.find(s=>s.id==='factory-author').text.includes('必ずしもこれを使う必要はありません'));}
assert.ok(!ctx.SCENES.find(s=>s.id==='welcome').text(base).includes('PAT'));
// time-weighted progress: every scene has an estimate, default route is about 30 minutes, progress follows minutes
assert.ok(ctx.SCENES.every(s=>typeof s.mins==='number'),'mins');
const fresh=ctx.timeline(ctx.visibleScenes(base),0,{});
assert.ok(fresh.remain>=25&&fresh.remain<=32,'default route '+fresh.remain);
assert.equal(ctx.timeMins(ctx.SCENES.find(s=>s.id==='github-note'),{}),0);
const route={...base,github:'yes',ai:'chatgpt',publish:'skip',desktop:'skip',factory:'skip'};
const rv=ctx.visibleScenes(route);let last=-1,lastRemain=1e9;
rv.forEach((s,i)=>{const t=ctx.timeline(rv,i,route);assert.ok(t.pct>=last&&t.remain<=lastRemain,s.id);last=t.pct;lastRemain=t.remain;});
const half=rv.findIndex((s,i)=>ctx.timeline(rv,i,route).pct>=50);
assert.ok(['s3a-web','result','s3-preview'].includes(rv[half].id),'half at '+rv[half].id);
assert.equal(ctx.sceneMinsLabel(ctx.SCENES.find(s=>s.id==='s5-desktop')),'任意・15分くらい');
assert.equal(ctx.sceneMinsLabel(ctx.SCENES.find(s=>s.id==='q-ai')),'');
// blocks follow the order of the actions
function panelAt(id,i){ctx.step=i;vm.runInContext('stepAt['+JSON.stringify(id)+']=step',ctx);return ctx.panelHTML(ctx.SCENES.find(s=>s.id===id));}
assert.ok(!panelAt('s4b-pages',0).includes('data-copy="prompt"'));
const publishPanel=panelAt('s4b-pages',1);
assert.ok(publishPanel.includes('data-copy="prompt"')&&publishPanel.indexOf('prompt-box')<publishPanel.indexOf('box steps'));
assert.ok(panelAt('s7-pat2',0).includes('data-copy="prompt"'));
assert.ok(!panelAt('s2-read',0).includes('data-copy="prompt"'));
assert.ok(panelAt('s2-read',2).includes('data-copy="prompt"'));
console.log('Time-weighted progress and block order checked');
// optional parts do not move the main bar backwards
const full={...base,github:'yes',ai:'muse',publish:'yes',desktop:'yes',factory:'yes'};const fv=ctx.visibleScenes(full);let lp=-1;
fv.forEach((s,i)=>{const t=ctx.timeline(fv,i,full);assert.ok(t.pct>=lp,'backwards at '+s.id);lp=t.pct;});
assert.equal(ctx.timeline(fv,0,full).remain,ctx.timeline(ctx.visibleScenes(route),0,route).remain);
console.log('Optional parts excluded from the main time');
// typing animation: text types out, panel waits, OK or tap finishes typing first
assert.ok(/function startType\(text\)/.test(html)&&html.includes('},90);')&&html.includes('startType(resolve(s.text))'));
assert.ok(html.includes('if(!typed){finishType();return}'));
assert.ok(html.includes("$('msgBox').onclick=finishType"));
console.log('Typing animation checked');

// steps are shown one at a time; later blocks wait for the last step; success reads "...たらOK"
assert.ok(!panelAt('s1a-repo',0).includes('id="repoUrl"')&&!panelAt('s1a-repo',0).includes('success-box'));
assert.ok(panelAt('s1a-repo',3).includes('id="repoUrl"')&&panelAt('s1a-repo',3).includes('success-box'));
assert.ok(!panelAt('s1a-repo',2).includes('step-ok'));
for(const s of ctx.SCENES.filter(s=>s.success)){const v=typeof s.success==='function'?s.success({}):s.success;assert.ok(/たらOK。/.test(v),s.id);}
assert.ok(!html.includes('<b>目安</b>'));
assert.ok(ctx.SCENES.find(s=>s.id==='welcome').text(base).includes('実際に試作したアプリを公開することもできます。'));
console.log('One-by-one steps and OK wording checked');
assert.ok(html.includes('navigator.clipboard.writeText(value)')&&html.includes('field.select()'));

// every step names the screen where it is done
for(const s of ctx.SCENES.filter(s=>s.doList)){const v=typeof s.doList==='function'?s.doList({ai:'claude'}):s.doList;for(const x of v)assert.ok(/^[^｜]+｜/.test(x),s.id+': '+x);}
assert.ok(html.includes('<span class="where">'));
console.log('Step locations checked');
assert.ok(!html.includes('利用許可のあるWindows端末')&&!html.includes('希望する人だけ'));
console.log('Plain publish and Windows wording checked');
for(const s of ctx.SCENES.filter(s=>s.doList)){for(const ai of ['claude','muse']){const v=typeof s.doList==='function'?s.doList({ai}):s.doList;for(const x of v)assert.ok(/(ましょう|ます|ください|ません)。$/.test(x),s.id+': '+x);}}
console.log('Polite step endings checked');
assert.ok(ctx.SCENES.find(s=>s.id==='factory-author').quote[0].includes('知見から学べれば'));
assert.ok(html.includes('<h4>作者より</h4>'));
console.log('Factory intro pages checked');

const pages=ctx.SCENES.find(s=>s.id==='s4b-pages'); assert.ok(pages.prompt().includes('GitHub Actions方式')); assert.ok(pages.doList.some(x=>x.includes('Source')&&x.includes('GitHub Actions'))); assert.ok(!pages.doList.some(x=>x.includes('Deploy from a branch')));
const deploy=fs.readFileSync('templates/web-minimal/.github/workflows/pages.yml','utf8'); assert.ok(deploy.includes('repository.has_pages')&&deploy.includes('actions/deploy-pages@v4')&&deploy.includes('path: _site')&&!deploy.includes('enablement: true')); console.log('Approved Pages Actions default guidance passed');

const desktop=ctx.SCENES.find(s=>s.id==='s5-desktop'); assert.ok(desktop.prompt({theme:'fixture'}).includes('無料ローカル署名')&&desktop.prompt({theme:'fixture'}).includes('秘密鍵は送信しない')); console.log('Local evaluation signing guidance passed');
require('./guide_routes.cjs');

assert.ok(ctx.home().includes('href="./starter.html"'));
assert.ok(ctx.reference().includes('href="./starter.html"'));

for(const file of ['app-factory.svg','favicon.svg','app-factory.ico','apple-touch-icon.png']){
  assert.ok(html.includes('./icons/'+file));
  assert.ok(fs.statSync('site/guide/icons/'+file).size>0);
}
const ico=fs.readFileSync('site/guide/icons/app-factory.ico');
assert.equal(ico.readUInt16LE(2),1);
assert.equal(ico.readUInt16LE(4),9);
[16,20,24,32,40,48,64,128,256].forEach((size,i)=>{
  const pos=6+i*16, offset=ico.readUInt32LE(pos+12);
  assert.equal(ico[pos]||256,size);
  assert.equal(ico.readUInt32BE(offset+16),size);
  assert.equal(ico.readUInt32BE(offset+20),size);
});
