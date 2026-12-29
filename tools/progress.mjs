// Author: Vu Le Minh
// A page that shows live which finely made (ver02) models are finished, which are being built and how they look.
// Usage: npm run progress (or npm run progress -- --all for the older groups too), then open http://localhost:5300
import { createServer } from 'node:http';
import { createReadStream, existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const art = join(dirname(fileURLToPath(import.meta.url)), '..', 'art3d');
const list = (...at) => (existsSync(join(art, ...at)) ? readdirSync(join(art, ...at)) : []);
const time = (...at) => (existsSync(join(art, ...at)) ? statSync(join(art, ...at)).mtimeMs / 1000 : 0);
const kinds = ['characters', 'monsters', 'weapons', 'buildings', 'decor', 'plants', 'fence', 'helpers'];
const added = JSON.parse(readFileSync(join(art, 'names.json'), 'utf8')); // models without a first version: { kind: { name: [title, drawing] } }
const titles = Object.assign({}, ...Object.values(added));
const wanted = {
  ...Object.fromEntries(Object.entries(added).map(([k, names]) => [k, Object.keys(names)])),
  ...(process.argv.includes('--all') && Object.fromEntries(kinds.map((k) => [k, list('blend', k).filter((f) => f.endsWith('.blend') && !f.includes('ver02')).map((f) => f.slice(0, -6))]))),
};

function alive(pid) {
  try {
    process.kill(pid, 0); // signal 0 only asks whether it is there
    return true;
  } catch {
    return false;
  }
}

function state() {
  const jobs = {};
  for (const f of list('progress').filter((f) => f.endsWith('.json'))) {
    try {
      const j = JSON.parse(readFileSync(join(art, 'progress', f), 'utf8'));
      jobs[j.name] = j;
    } catch {
      // being written at this moment
    }
  }
  const groups = Object.entries(wanted).map(([kind, names]) => ({
    kind,
    models: names.map((n) => {
      const name = `${n}-ver02`;
      const job = jobs[name];
      const built = time('blend', kind, `${name}.blend`);
      const running = job && job.stage !== 'done' && alive(job.pid);
      const status = running ? 'building' : job && job.stage !== 'done' ? 'stopped' : built ? 'done' : 'waiting';
      return { name, title: titles[n]?.[0] ?? '', status, built, picture: time('pictures', kind, `${name}.png`), light: time('glb', kind, `${name}-light.glb`) > 0, ...(running && { stage: job.stage, parts: job.parts, started: job.started }) };
    }),
  }));
  return { now: Date.now() / 1000, groups };
}

const page = `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Model workshop</title>
<style>
:root{--paper:#f6f1e6;--card:#fffdf8;--ink:#4a3a2e;--soft:#8d7c6c;--line:#e4d9c6;--go:#f39a3d;--ok:#6fb35a;--stop:#d9604f}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.4 "Segoe UI",system-ui,sans-serif}
header{position:sticky;top:0;z-index:2;background:var(--paper);border-bottom:1px solid var(--line);padding:14px 24px}
h1{font-size:20px;margin:0 0 8px;display:inline-block}#sum{float:right;color:var(--soft)}
.bar{height:12px;border-radius:6px;background:#e9dfcd;overflow:hidden;display:flex}.bar i{display:block;height:100%;background:var(--ok);transition:width .6s}.bar i+i{background:var(--go)}
main{padding:8px 24px 40px}h2{font-size:16px;margin:22px 0 10px}h2 span{color:var(--soft);font-weight:400}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}
.m{background:var(--card);border:2px solid var(--line);border-radius:12px;padding:8px;text-align:center}
.m .p{height:128px;display:grid;place-items:center;color:var(--soft)}.m img{max-width:100%;max-height:128px;cursor:zoom-in}
.m b{display:block;font-weight:600;font-size:13px;overflow:hidden;text-overflow:ellipsis}.m small{color:var(--soft)}
.building{border-color:var(--go)}.building .p img{opacity:.45}.building small{color:#b8651a}.stopped{border-color:var(--stop)}.stopped small{color:var(--stop)}.waiting{opacity:.6}
.fresh{border-color:var(--ok)}
dialog{border:0;border-radius:16px;background:var(--card);color:var(--ink);text-align:center}dialog img{width:min(80vw,520px)}dialog::backdrop{background:#0006}
</style><header><h1>Model workshop</h1><div id="sum" role="status"></div><div class="bar"><i></i><i></i></div></header><main></main><dialog onclick="this.close()"><img alt=""><p></p></dialog>
<script>
const words={shaping:'shaping',light:'baking the light',saving:'saving'},$=(s)=>document.querySelector(s);let last='';
const ago=(s)=>s<60?Math.round(s)+' s':s<3600?Math.round(s/60)+' min':s<86400?Math.round(s/3600)+' h':Math.round(s/86400)+' d';
const say=(m,now)=>m.status=='building'?words[m.stage]+(m.stage=='shaping'?', part '+(m.parts+1):'')+', '+ago(now-m.started):m.status=='done'?'done '+ago(now-m.built)+' ago'+(m.light?', light copy':''):m.status=='stopped'?'stopped with an error':'waiting';
async function look(){
 let s;try{s=await(await fetch('state')).json()}catch{$('#sum').textContent='The workshop server is not running';return}
 const all=s.groups.flatMap(g=>g.models),n=(k)=>all.filter(m=>m.status==k).length;
 document.title='('+n('done')+'/'+all.length+') Model workshop';$('#sum').textContent=n('done')+' of '+all.length+' done, '+n('building')+' being built, '+n('waiting')+' waiting';
 const [a,b]=document.querySelectorAll('.bar i');a.style.width=100*n('done')/all.length+'%';b.style.width=100*n('building')/all.length+'%';
 const html=s.groups.map(g=>'<h2>'+g.kind[0].toUpperCase()+g.kind.slice(1)+' <span>'+g.models.filter(m=>m.status=='done').length+' / '+g.models.length+'</span></h2><div class="grid">'+g.models.map(m=>'<div class="m '+m.status+(m.status=='done'&&s.now-m.built<300?' fresh':'')+'"><div class="p">'+(m.picture?'<img alt="'+m.name+'" src="picture/'+g.kind+'/'+m.name+'?'+m.picture+'">':m.title?'<img style="opacity:.55" alt="drawing of '+m.name+'" src="drawing/'+m.name+'">':'no picture yet')+'</div><b>'+m.name.replace('-ver02','')+'</b><small>'+(m.title?m.title+'<br>':'')+say(m,s.now)+'</small></div>').join('')+'</div>').join('');
 if(html!=last){$('main').innerHTML=html;last=html}
}
$('main').onclick=(e)=>{if(e.target.tagName=='IMG'){$('dialog img').src=e.target.src;$('dialog p').textContent=e.target.alt;$('dialog').showModal()}};
look();setInterval(look,2000);
</script></html>`;

createServer((ask, reply) => {
  const url = new URL(ask.url, 'http://localhost');
  const picture = /^\/picture\/([a-z]+)\/([a-z0-9-]+)$/.exec(url.pathname);
  const sheet = titles[/^\/drawing\/([a-z0-9-]+)-ver02$/.exec(url.pathname)?.[1]]?.[1];
  const drawing = sheet && join(art, '..', 'Origins', sheet);
  if (url.pathname === '/') reply.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }).end(page);
  else if (url.pathname === '/state') reply.writeHead(200, { 'content-type': 'application/json', 'cache-control': 'no-store' }).end(JSON.stringify(state()));
  else if (picture && time('pictures', picture[1], `${picture[2]}.png`)) createReadStream(join(art, 'pictures', picture[1], `${picture[2]}.png`)).pipe(reply.writeHead(200, { 'content-type': 'image/png' }));
  else if (drawing && existsSync(drawing)) createReadStream(drawing).pipe(reply.writeHead(200, { 'content-type': 'image/png' }));
  else reply.writeHead(404).end();
}).listen(5300, '127.0.0.1', () => console.log('Model workshop: http://localhost:5300'));
