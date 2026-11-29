// Compare drone_study QUESTIONS with the old app (index.html extract) and questions_export.json.
const fs=require('fs');
const h=fs.readFileSync('/workspace/drone_study/index.html','utf8');
const grab=n=>{const i=h.indexOf('const '+n+' = ');let j=h.indexOf('=',i)+1;const k=h.indexOf(';\n\n',j);return JSON.parse(h.slice(j,k));};
const Q=grab('QUESTIONS'),CMP=grab('CMP');
const old=JSON.parse(fs.readFileSync('/workspace/drone_study/tools/old_extract.json','utf8')).kyosokuDatabase;
const exp=JSON.parse(fs.readFileSync('/workspace/drone_app/questions_export.json','utf8'));
const O={};old.forEach(q=>O[q.code]=q);const E={};exp.forEach(q=>E[q.code]=q);
let bad=[];const ids=new Set();
for(const q of Q){
  const o=O[q.code];if(!o){bad.push('missing '+q.code);continue}
  if(ids.has(q.id))bad.push('dup id '+q.id);ids.add(q.id);
  const keys=Object.keys(q.choices);
  if(q.question!==o.question)bad.push('stem '+q.code);
  if(JSON.stringify(keys.map(k=>q.choices[k]))!==JSON.stringify(o.options))bad.push('opts '+q.code);
  if(q.choices[q.answer]!==o.options[o.answer])bad.push('ans '+q.code);
  if(E[q.code]&&q.choices[q.answer]!==E[q.code].correct)bad.push('ans-vs-export '+q.code);
  if(E[q.code]&&JSON.stringify([...keys.map(k=>q.choices[k])].sort())!==JSON.stringify([...E[q.code].options].sort()))bad.push('optset-vs-export '+q.code);
  if(!q.explanation.includes('【根拠】'))bad.push('no konkyo '+q.code);
  if(!q.hint)bad.push('no hint '+q.code);
  if(/<(u|b|mark)>/.test(q.question+keys.map(k=>q.choices[k]).join('')))bad.push('markup '+q.code);
}
const codes=new Set(Q.map(q=>q.code));
console.log(JSON.stringify({count:Q.length,uniqueCodes:codes.size,oldCount:old.length,exportCount:exp.length,
  konkyo:Q.filter(q=>q.explanation.includes('【根拠】')).length,
  egov:Q.filter(q=>q.explanation.includes('laws.e-gov.go.jp')).length,cmp:Object.keys(CMP).length,bad}));
