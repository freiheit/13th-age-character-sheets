// Counts reads, writes and likely recalculations per click, for v8 and for an experimental reordering ("new").
// Stand-in for Google Sheets: reads and writes work on fixture.json, but formulas are NOT recalculated.
// Usage: node count-calls.js [path to Code.gs]   (default: ../Code-v8.gs)
const path=require('path');const CODE=process.argv[2]||path.join(__dirname,'..','Code-v8.gs');
const fs=require('fs');const d0=fs.readFileSync(path.join(__dirname,'fixture.json'),'utf8');
let D,C,pending;
class R{constructor(sh,r,c,nr,nc){Object.assign(this,{sh,r,c,nr,nc})}
 getSheet(){return{getName:()=>this.sh}}getRow(){return this.r}getColumn(){return this.c}getNumRows(){return this.nr}getNumColumns(){return this.nc}
 getCell(i,j){return new R(this.sh,this.r+i-1,this.c+j-1,1,1)}offset(i,j,a,b){return new R(this.sh,this.r+i,this.c+j,a,b)}
 getA1Notation(){return this.r+','+this.c}
 rd(){C.reads++;if(pending){C.recalcs++;pending=false}}
 wr(){C.writes++;pending=true}
 getValues(){this.rd();return Array.from({length:this.nr},(_,i)=>Array.from({length:this.nc},(_,j)=>(D.sheets[this.sh][this.r+i-1]||[])[this.c+j-1]??''))}
 getValue(){return this.getValues()[0][0]}getFormula(){this.rd();return''}
 setValues(v){this.wr();v.forEach((row,i)=>row.forEach((x,j)=>{(D.sheets[this.sh][this.r+i-1]??=[])[this.c+j-1]=x}))}
 setValue(v){this.setValues([[v]])}setFormula(v){this.wr()}insertCheckboxes(){this.wr()}}
const ss={getRangeByName(n){C.lookups++;const x=D.names[n];if(!x)return null;const[s,a,b,c,e]=x;return new R(s,b,a,e-b+1,c-a+1)},getSpreadsheetTimeZone:()=>'UTC'};
global.SpreadsheetApp={flush(){if(pending){C.recalcs++;pending=false}}};
global.LockService={getDocumentLock:()=>({waitLock(){},releaseLock(){}})};global.Utilities={formatDate:()=>'x'};
let code=fs.readFileSync(CODE,'utf8');
const rep=(c,x,y)=>{if(!c.includes(x))throw x;return c.replace(x,y)};
let patched=rep(code,"  if (tab === 'Battle') {\n    if (is('HP_DAMAGE')","  if (value === true || value === false || is('HP_DAMAGE') || is('HP_HEAL')) { s.log = ss.getRangeByName('ACTION_LOG').getValues().map((row) => [row[0]]); matchBonusBoxes(ss); }\n  if (tab === 'Battle') {\n    if (is('HP_DAMAGE')");
patched=rep(patched,"  matchBonusBoxes(s.ss);\n  say(s, msg);","  if (!s.log) matchBonusBoxes(s.ss);\n  say(s, msg);");
patched=rep(patched,"const old = logR.getValues().map((row) => [row[0]]);","const old = s.log || logR.getValues().map((row) => [row[0]]);");
const sc={
 '14 damage':()=>['HP_DAMAGE',0,0,14],'Recovery':()=>['ACT_RECOVERY',0,0,true],
 'My turn on':()=>['TURN',0,0,true],'My turn off':()=>['TURN',0,0,false],
 'Add bonus':()=>{put('BONUS_TO','AC');put('BONUS_VALUE',2);return['ACT_ADD',0,0,true]},
 'Tick a use box in Battle':()=>{const i=lst('LIST_SRC').findIndex((k,j)=>/^P/.test(k)&&cell('LIST_USES',j)===false&&num('BE',j)>0);return['LIST_USES',i,0,true]},
 'Start battle':()=>['ACT_START',0,0,true],'End battle':()=>['ACT_END',0,0,true],'Full heal-up':()=>['ACT_HEALUP',0,0,true],'Level up':()=>['ACT_LEVELUP',0,0,true],
 'Type an ongoing amount':()=>['ONGOING',0,0,5],'Rename a power':()=>['POW_NAME',3,0,'Foo'],'Type power rules text':()=>['POW_TEXT',3,0,'Foo'],
};
const raw=n=>{const[s,a,b]=D.names[n];return[s,a,b]};
const put=(n,v)=>{const[s,a,b]=raw(n);D.sheets[s][b-1][a-1]=v};
const lst=n=>{const[s,a,b,c,e]=D.names[n];return D.sheets[s].slice(b-1,e).map(r=>r[a-1])};
const cell=(n,j)=>lst(n)[j];const num=(col,j)=>D.sheets.Battle[19+j][56];
function run(src,label){const onEdit=new Function(src+';return onEdit')();
 for(const[k,f]of Object.entries(sc)){D=JSON.parse(d0);pending=false;C={reads:0,writes:0,recalcs:0,lookups:0};
  // two bonuses on, one timed, inside a battle
  if(/turn|End|Full/.test(k)){const[s,a,b]=raw('MOD_NAME');const set=(n,i,v)=>{const[s,a,b]=raw(n);D.sheets[s][b-1+i][a-1]=v};
   [['Shield','AC','Start of my next turn'],['Bless','AC','End of this turn'],['Song','AC','End of battle']].forEach(([n,t,e],i)=>{set('MOD_NAME',i,n);set('MOD_TARGET',i,t);set('MOD_VALUE',i,1);set('MOD_ENDS',i,e);set('MOD_ACTIVE',i,true);set('MOD_ON',i,true);const[q,x,y]=raw('MOD_STRIP');D.sheets[q][y-1][x-1+i*9]=true;})}
  const[n,i,j,v]=f();const[s,a,b]=raw(n);const r=new R(s,b+i,a+j,1,1);(D.sheets[s][b+i-1]??=[])[a+j-1]=v;pending=false;
  try{onEdit({range:r,source:ss,value:typeof v==='boolean'?String(v).toUpperCase():String(v)})}catch(e){console.log(k,e.stack.split('\n').slice(0,3).join())}
  console.log(label,k.padEnd(26),JSON.stringify(C),String(lst('LAST_ACTION')[0]).slice(0,70))}}
run(code,'v8 ');run(patched,'new');
