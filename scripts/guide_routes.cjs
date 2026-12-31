// Run from the repository root with node scripts/guide_routes.cjs.
// Logic checks only. No external connections or credentials.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const html = fs.readFileSync('site/guide/index.html','utf8');
const code = html.split('<script>')[1].split('</script>')[0];
const context = vm.createContext({assert, URL, console});
new vm.Script(code);
vm.runInContext(fs.readFileSync('site/guide/qr.js','utf8'),context);
vm.runInContext(code.slice(0,code.indexOf("$('panel').addEventListener")) + `
const store={};
const localStorage={setItem(k,x){store[k]=x},getItem(k){return store[k]}};
const el={value:'',classList:{remove(){}},focus(){}};
const document={getElementById(){return el},body:{classList:{contains(){return false}}}};
var window={scrollTo(){}};
render=()=>{seen.add(here);save()};
function pick(id,v){assert.equal(here,id);decide(byId(here),v)}
function pass(id){assert.equal(here,id);next()}
reset();
assert.equal(byId('home').choices.length,2);
pick('home','direct');
assert.ok(panelHTML(byId(here)).includes(ROOT));
pass('reference');pick('q-factory','yes');pass('s7-pat2');pick('isolate','no');
assert.equal(here,'finish');
reset();
pick('home','learn');pick('device','both');pass('welcome');pick('q-github','yes');pick('q-ai','chatgpt');
assert.equal(here,'s1a-repo');
stepAt[here]=2;repoUrl='https://github.com/example/practice';save();
here='home';stepAt={};load();
assert.equal(stepAt[here],2);
assert.ok(!handoffURL().includes('example'));
pass('s1a-repo');pick('connect','manual');pick('q-theme','サイコロ');
pass('s3a-web');pick('result','code');pass('code');pass('s3-preview');
pick('save','yes');pass('upload');pass('s3b-pr');
pick('q-publish','ask');pass('review');assert.equal(here,'q-publish');
assert.ok(!visibleScenes().some(s=>s.id==='s4b-pages'));
pick('q-publish','yes');pass('s4b-pages');pass('published');
move('q-publish');pick('q-publish','skip');assert.ok(!seen.has('s4b-pages'));
pick('q-desktop','yes');pass('s5-desktop');pick('build','wait');pass('hold');
assert.equal(here,'future-use');
reset();assert.equal(repoUrl,'');assert.equal(Object.keys(stepAt).length,0);
assert.equal(normRepo(ROOT),'');
assert.ok(publicQR('https://demo.github.io/test/').startsWith('<svg'));
assert.ok(!publicQR('https://github.com/example/private').startsWith('<svg'));
for(const s of SCENES){
 startLink(s.id);
 assert.ok(visibleScenes().includes(byId(here)));
 assert.ok(!answers.publish&&!answers.isolation);
}
console.log('Guide route checks passed');
`,context);
