window.bouquetFinder = (() => {
// Bouquet search. data: [{no,n,occ,tags,fl:"flower and colour words"}], alias: word -> [tags]. Tags are never shown to the player.
const PHRASES=[["passed away","sympathy"],["mother in law","mom"],["father in law","dad"],["happy mothers day","mothersday"],["mothers day","mothersday"],["mother day","mothersday"],["father day","fathersday"],["valentine day","valentine"],["happy fathers day","fathersday"],["fathers day","fathersday"],["valentines day","valentine"],["get well soon","getwell"],["get well","getwell"],["thank you","thankyou"],["good luck","goodluck"],["new job","newjob"],["new year","newyear"],["new home","newhome"],["new house","newhome"],["new baby","newbaby"],["new car","newcar"],["new beginning","newbeginning"],["good night","goodnight"],["good morning","goodmorning"],["miss you","missyou"],["missing you","missyou"],["thinking of you","thinkingofyou"],["best friend","bestfriend"],["i love you","love"],["well done","congrats"],["cheer up","cheerup"],["welcome home","welcome"],["baby shower","newbaby"],["step mom","mom"],["step dad","dad"],["passed the exam","exam"],["passed exam","exam"],["in love","love"],["baby boy","newbaby boy"],["baby girl","newbaby girl"]];
const STOP=new Set("for my a an the to i im want wants wanted give giving gift gifts flower flowers bouquet bouquets her him his she he they them our your you from of and in on at is it who with some something need please day day's one best day".split(" ").filter(x=>x!=="best"));
const NEAR={wife:["partner"],husband:["partner"],girlfriend:["partner"],boyfriend:["partner"],partner:["wife","husband","girlfriend","boyfriend"],grandma:["elder"],grandpa:["elder"],elder:["grandma","grandpa"],mom:["parents"],dad:["parents"],parents:["mom","dad"],bestfriend:["friend"],friend:["bestfriend","classmate"],coworker:["boss"],boss:["coworker"],son:["child"],daughter:["child"],grandchild:["child"],nurse:["doctor"],doctor:["nurse"],newbaby:["baby"],baby:["newbaby"],proposal:["engagement"],engagement:["proposal"],memory:["sympathy"],surgery:["getwell"],hospital:["getwell"],bride:["wedding"],mothersday:["mom"],fathersday:["dad"],valentine:["love"],golden:[],cousin:["friend","family"]};
const PEOPLE=new Set("mom dad grandma grandpa parents wife husband partner girlfriend boyfriend couple sister brother son daughter child grandchild aunt uncle family friend bestfriend neighbor coworker boss teacher student classmate nurse doctor elder crush host".split(" "));
const SAD=new Set(["sympathy","memory"]);
const norm=s=>s.toLowerCase().replace(/['’]s\b/g,"").replace(/['’]/g,"").replace(/[^a-z0-9 ]+/g," ").replace(/\s+/g," ").trim();
function near1(a,b){ if(a===b)return true; if(Math.abs(a.length-b.length)>1)return false; let i=0,j=0,e=0; while(i<a.length&&j<b.length){ if(a[i]===b[j]){i++;j++;continue} if(++e>1)return false; if(a[i]===b[j+1]&&a[i+1]===b[j]){i+=2;j+=2}else if(a.length>b.length)i++; else if(a.length<b.length)j++; else{i++;j++} } return e+(a.length-i)+(b.length-j)<=1 }
function prepare(data,alias){ const words=new Map(); const add=(w,t)=>{ if(!words.has(w))words.set(w,new Set()); words.get(w).add(t) };
  for(const b of data)for(const t of b.tags)add(t,t); for(const w in alias)for(const t of alias[w])add(w,t);
  for(const b of data)b.w=new Set([...norm(b.n).split(" "),...norm(b.occ).split(" ")].filter(x=>!STOP.has(x))),b.f=new Set(b.fl.split(" ")); return {data,words} }
function tokens(q){ let s=" "+norm(q)+" "; for(const [p,t] of PHRASES)s=s.replaceAll(" "+p+" "," "+t+" "); let a=[...new Set(s.trim().split(" ").filter(x=>x&&!STOP.has(x)))]; if(a.length>1)a=a.filter(x=>x!=="happy"); return a }
function search(ix,q){ const tk=tokens(q); if(!tk.length)return {exact:[],also:[]};
  const all=[...ix.words.keys()], text=new Set(); for(const b of ix.data){for(const w of b.w)text.add(w);for(const w of b.f)text.add(w)}
  const M=tk.map((t,i)=>{ const tags=new Map(), put=(w,v)=>{for(const g of ix.words.get(w)||[])if((tags.get(g)||0)<v)tags.set(g,v)}; let lit=[t];
    if(ix.words.has(t))put(t,10); if(!ix.words.has(t)&&!text.has(t)){ const pre=i===tk.length-1&&t.length>=3?all.filter(w=>w.startsWith(t)):[], ptxt=i===tk.length-1&&t.length>=3?[...text].filter(w=>w.startsWith(t)):[];
      if(pre.length||ptxt.length){pre.forEach(w=>put(w,8));lit=ptxt} else if(t.length>=5){ all.filter(w=>w.length>=4&&near1(t,w)).forEach(w=>put(w,7)); lit=[...text].filter(w=>w.length>=4&&near1(t,w)) } }
    for(const [g,v] of [...tags])for(const r of NEAR[g]||[])if(!tags.has(r))tags.set(r,v*.4); return {tags,lit} });
  const sad=M.some(m=>[...m.tags].some(([g,v])=>SAD.has(g)&&v>=7)), exact=[],also=[];
  for(const b of ix.data){ const isSad=b.tags.some(t=>SAD.has(t)); if(sad&&!isSad)continue; let sc=0,hit=0,named=false;
    for(const m of M){ let v=0; b.tags.forEach((t,i)=>{const x=m.tags.get(t);if(x)v=Math.max(v,x-i*.2)}); if(!v&&M.length>1&&b.tags.includes('everyone')&&[...m.tags.keys()].some(t=>PEOPLE.has(t)))v=3; for(const w of m.lit){ if(b.w.has(w)){v=Math.max(v,norm(b.n).split(" ").includes(w)?9.5:8.5);named=true} if(b.f.has(w)){v=Math.max(v,9);named=true} } if(v){hit++;sc+=v} }
    if(isSad&&!sad&&!named&&!M.some(m=>["prayer","hospital","church"].some(t=>m.tags.has(t))))continue;
    if(hit)(hit===M.length||sad?exact:also).push([sc,b]) }
  const o=a=>a.sort((x,y)=>y[0]-x[0]||x[1].no-y[1].no).map(x=>x[1]); return {exact:o(exact),also:exact.length>=6?[]:o(also).slice(0,9)} }

  const ix = prepare(window.BOUQUETS, window.BOUQUET_ALIAS); return q => search(ix, q);
})();
