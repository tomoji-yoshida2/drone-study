const fs=require('fs');const src=fs.readFileSync('/workspace/drone_app/index.html','utf8');
function grab(name){const i=src.indexOf('const '+name+' =');if(i<0)throw name;let j=src.indexOf('=',i)+1;while(/\s/.test(src[j]))j++;
 const open=src[j],close=open=='['?']':'}';let d=0,k=j,ins=false,esc=false,q='';
 for(;k<src.length;k++){const c=src[k];if(ins){if(esc)esc=false;else if(c=='\\')esc=true;else if(c==q)ins=false;continue}
  if(c=='"'||c=="'"||c=='`'){ins=true;q=c;continue} if(c==open)d++;else if(c==close){d--;if(d==0)break}}
 return eval('('+src.slice(j,k+1)+')');}
const out={};for(const n of ['kyosokuDatabase','POINT_HINTS','questionReferenceDetails','WRONG_OPTION_REASONS','HARD_PRACTICE_CODES'])out[n]=grab(n);
fs.writeFileSync(__dirname+'/old_extract.json',JSON.stringify(out,null,1));
console.log(Object.fromEntries(Object.entries(out).map(([k,v])=>[k,Array.isArray(v)?v.length:Object.keys(v).length])));
