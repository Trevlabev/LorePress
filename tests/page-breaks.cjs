/* Dependency-free manuscript pagination operations, not a layout qualification. */
const fs=require('node:fs');const path=require('node:path');
function verifyPageBreaks(html){
 const s=html.match(/<script>([\s\S]+)<\/script>/)[1];new Function(s);
 const M=new Function("return "+s.slice(s.indexOf("(function model")).replace(/\);$/,";"))();
 let checks=0;const ok=(b,label)=>{if(!b)throw Error(label);checks++;};
 for(const layout of ["single","columns"]){
  const d=M.make(),p=d.pages[0];p.customMetadata={source:"original"};p.blocks=[{type:"text",text:"alpha",extra:{foo:1}},{type:"future",payload:[1,2]},{type:"text",text:"omega"}];if(layout==="columns"){M.changeLayout(p,"columns");p.columns[1].push(p.columns[0].pop());}const orig=JSON.stringify(M.groups(p).flat()),oldId=p.id;d.pages[1].blocks.push({type:"xref",text:"Original",target:oldId});d.approved_player_exports=[oldId];
  const next=M.splitPage(d,0,0,1);
  ok(JSON.stringify([p,next].flatMap(q=>M.groups(q).flat()))===orig,"ordered component preservation");ok(p.id===oldId&&next.id!==oldId,"stable and new page IDs");ok(!M.validate(d).length,"valid manuscript");ok(!d.approved_player_exports.length,"approval reset");ok(next.title.endsWith("continued"),"continuation title");ok(p.customMetadata.source==="original"&&!next.customMetadata,"unknown metadata retained on original");ok(d.pages[2].blocks.at(-1).target===oldId,"existing references retained");
 }
 const d=M.make();const initial=JSON.stringify(d);for(const [col,row] of [[0,0],[0,2],[-1,0],[0,-1],[0,5]]){let rejected=false;try{M.splitPage(d,0,col,row)}catch{rejected=true;}ok(rejected&&JSON.stringify(d)===initial,"invalid split remains unchanged");}
 const b={type:"text",text:"A full paragraph. Another one.",extra:true};const original=b.text;const tail=M.splitText(b,17);ok(b.text+tail.text===original&&b.extra,"text split retains all text and original metadata");for(const [value,offset] of [["A😀B",2],["abc",0],["abc",3],["  abc",1]]){const c={type:"text",text:value};let rejected=false;try{M.splitText(c,offset)}catch{rejected=true;}ok(rejected&&c.text===value,"invalid text split unchanged");}
 return {checks,scope:"page-break model; no rendered-browser qualification"};
}
console.log(verifyPageBreaks(fs.readFileSync(path.join(__dirname,'..','index.html'),'utf8')));
