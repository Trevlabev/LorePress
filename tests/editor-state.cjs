/* Dependency-free editor state regressions. IndexedDB is simulated, not browser qualification. */
const fs=require('node:fs');const path=require('node:path');
async function verifyState(html){
 const original=html.match(/<script>([\s\S]+)<\/script>/)[1];
 const M=new Function("return "+original.slice(original.indexOf("(function model")).replace(/\);$/,";"))();
 let checks=0;const ok=(v,label)=>{if(!v)throw Error(label);checks++;};
 const palette={paper:"F4F0E3",ink:"1D3037",accent:"21666B",panel:"E2EBE8",gold:"AD833D",dark:"123D42"};
 const sample=M.make("bestiary"), first=sample.pages[0].id;
 sample.approved_player_exports=[first];
 ok(M.validPalette(palette),"valid palette");
 for(const bad of [{ink:"000000"},{...palette,ink:"red"},{...palette,foo:"FFFFFF"},{...palette,paper:"</style>"}])ok(!M.validPalette(bad),"invalid palette");
 ok(M.contrast("FFFFFF","000000")===21,"contrast ratio");
 ok(M.effectiveTheme("gothic-archive",palette)[3]===palette.accent,"effective accent");
 const art="data:image/png;base64,AAAA",art2="data:image/png;base64,BBBB";
 const p={schema:"lorepress.spf.project.v1",book:sample,theme:"gothic-archive",palette,assets:{hero:art}};
 ok(JSON.stringify(M.unpack(p).palette)===JSON.stringify(palette),"palette round trip");
 ok(M.unpack({...p,palette:null}).palette===null,"legacy palette absence");
 let rejected=false;try{M.unpack({...p,palette:{ink:"red"}})}catch{rejected=true;}ok(rejected,"reject injected palette");
 ok(M.contentSignature(sample)===M.contentSignature({...sample,approved_player_exports:[]}),"approval-only change ignored");
 const odd=M.clone(sample);odd.pages[0].blocks.push({type:"future-secret",hidden:"unknown payload"});ok(M.handoutIssues(odd).length===1,"unknown handout block detected");
 let hooks;const boot='render();status("Local workspace");if(window.indexedDB)hydrateArtwork();';
 if(!original.includes(boot))throw Error("Boot hook changed");
 const code=original.replace(boot,'qa({state:()=>({d,theme,palette,workspaceId,asset:{...asset},assetLoading,assetStatus}),storeArtwork,hydrateArtwork,replaceWorkspaceAssets,update,checkpoint,snap,restore,projectData,bookMarkup,edit:fn=>fn(d,asset),setPalette:v=>palette=v});'+boot);
 const saved=new Map([["lorepress.spf.v1",JSON.stringify({book:sample,theme:"gothic-archive",palette,workspaceId:"workspace-original"})]]);
 const records=new Map([["workspace-original",{hero:art}]]);
 let fail=false;const soon=fn=>Promise.resolve().then(fn);
 const db={close(){},objectStoreNames:{contains:()=>true},transaction(){const tx={};tx.objectStore=()=>({get(id){const req={};soon(()=>{req.result=records.get(id);req.onsuccess?.();});return req;},put(value,id){soon(()=>{records.set(id,JSON.parse(JSON.stringify(value)));tx.oncomplete?.();});}});return tx;}};
 const indexedDB={open(){const r={result:db};soon(()=>fail?r.onerror?.():r.onsuccess?.());return r;}};
 const nodes=new Map();
 class Node {constructor(){this.dataset={};this.style={setProperty(){}};this.classList={toggle(){},add(){},remove(){}};this.children=[];this.value="";this.textContent="";this.innerHTML="";}setAttribute(){}addEventListener(){}replaceChildren(){this.children=[];}append(x){this.children.push(x);} }
 const doc={getElementById:id=>{if(!nodes.has(id))nodes.set(id,new Node());return nodes.get(id);},querySelectorAll:()=>[],createElement:()=>new Node(),body:new Node(),addEventListener(){}};
 const storage={getItem:k=>saved.get(k)||null,setItem:(k,v)=>saved.set(k,v)};
 new Function("document","localStorage","setTimeout","clearTimeout","confirm","window","qa",code)(doc,storage,fn=>{fn();return 1;},()=>{},()=>true,{indexedDB,addEventListener(){}},x=>hooks=x);
 const settle=async()=>{for(let i=0;i<60;i++)await Promise.resolve();};
 ok(hooks.state().assetLoading,"asset loading gate");
 await settle();ok(!hooks.state().assetLoading,"asset loaded");
 ok(hooks.state().asset.hero===art,"reload artwork restored");
 ok(hooks.bookMarkup().includes("--accent:#21666B"),"custom proof color");
 ok(hooks.projectData().palette.accent===palette.accent,"portable palette");
 hooks.edit(d=>d.pages[0].title="Edited approved page");hooks.update();ok(hooks.state().d.approved_player_exports.length===0,"editing clears approvals");
 hooks.edit(d=>d.approved_player_exports=[first]);hooks.update();ok(hooks.state().d.approved_player_exports.length===1,"explicit reapproval allowed");
 hooks.checkpoint();ok(JSON.parse(saved.get("lorepress.spf.v1.recovery")).workspaceId==="workspace-original","recovery points at artwork workspace");
 hooks.replaceWorkspaceAssets({other:art2},"workspace-new");await settle();ok(records.get("workspace-new").other===art2,"new artwork persisted");ok(records.get("workspace-original").hero===art,"old artwork preserved");
 hooks.replaceWorkspaceAssets({},"workspace-original",true);await settle();ok(hooks.state().asset.hero===art&&!hooks.state().asset.other,"recover isolated artwork");
 hooks.edit((d,assets)=>{assets.hero=art2;});hooks.storeArtwork();hooks.edit((d,assets)=>{assets.hero=art;});hooks.storeArtwork();await settle();ok(records.get("workspace-original").hero===art,"queued writes preserve last edit");
 fail=true;hooks.storeArtwork();await settle();ok(hooks.state().assetStatus.includes("failed"),"write failure reported");
 return {checks,scope:"model and simulated IndexedDB; not browser qualification"};
}
verifyState(fs.readFileSync(path.join(__dirname,'..','index.html'),'utf8')).then(console.log).catch(err=>{console.error(err);process.exitCode=1;});
