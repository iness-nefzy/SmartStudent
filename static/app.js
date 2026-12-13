const el = id => document.getElementById(id);
const pct = (x,d=1) => (100*x).toFixed(d).replace('.', ',') + ' %';
const num = x => Number(x).toLocaleString('fr-FR',{maximumFractionDigits:2});
const fields = [['note_moyenne','Moyenne',20],['absences','Absences',30],['heures_revision','Révision',8],['heures_sommeil','Sommeil',12]];
const colors=['#8752ee','#22c6ae','#22bce0','#f3ac3c','#dc63a2','#6881f7'];
function element(tag,cls,text){
 const n=document.createElement(tag); if(cls) n.className=cls; if(text!==undefined) n.textContent=text; return n;
}
function renderDistribution(m){
 const entries=Object.entries(m.clustering.profiles);let position=0;const slices=[];
 el('train-size').textContent=num(m.data.train_size);el('cluster-legend').replaceChildren();
 entries.forEach(([id,p],i)=>{
   const fraction=p.count/m.data.train_size, color=colors[i%colors.length];
   const end=position+fraction*100;slices.push(color+' '+position+'% '+end+'%');position=end;
   const row=element('div','cluster-row'), label=element('div','cluster-label');
   const dot=element('i','dot');dot.style.setProperty('--dot',color);
   label.append(dot,element('span','',p.name),element('b','',pct(fraction)));
   const track=element('div','track'), bar=element('div');bar.style.width=(fraction*100)+'%';bar.style.background=color;track.append(bar);
   row.append(label,track,element('span','cluster-note','Groupe '+id+' · '+num(p.count)+' étudiants'));
   el('cluster-legend').append(row);
 });
 el('donut').style.background='conic-gradient('+slices.join(',')+')';
}
function renderConfusion(c){
 const cm=c.confusion_matrix, max=Math.max(...cm.flat(),1);
 el('classification-chart').replaceChildren();
 cm.forEach((values,i)=>{
   const row=element('div','chart-row'), pair=element('div','bar-pair');
   row.append(element('span','chart-axis',i===0?'Réussite réelle':'Échec réel'));
   values.forEach((v,j)=>{
     const line=element('div','bar-line'), bar=element('div',j===0?'success':'fail');
     bar.style.width=(v/max*86)+'%';line.append(bar,element('b','',v));pair.append(line);
   });
   row.append(pair);el('classification-chart').append(row);
 });
 el('test-total').textContent=num(c.test_size)+' observations de test · nombre d’étudiants';
}
async function metrics(){
 try{
  const r=await fetch('/api/metrics');if(!r.ok)throw Error('Métriques indisponibles');
  const m=await r.json(),c=m.classification;
  el('students').textContent=num(m.data.rows);el('accuracy').textContent=pct(c.accuracy);el('clusters').textContent=m.clustering.k;el('failure-rate').textContent=pct(m.data.failure_rate);
  for(const key of ['precision','recall','f1','auc']){
    const v=key==='auc'?c.roc_auc:c[key];
    el(key).textContent=key==='auc'?v.toFixed(2).replace('.',','):pct(v,0);
    el('ring-'+key).style.setProperty('--angle',(v*360)+'deg');
  }
  el('silhouette').textContent=m.clustering.silhouette_test.toFixed(2).replace('.',',');
  renderDistribution(m);renderConfusion(c);
 }catch(e){el('error').textContent=e.message;}
}
async function analyze(){
 if(!el('form').reportValidity())return;
 el('error').textContent='';el('analyze').disabled=true;
 try{
  const payload=Object.fromEntries([...new FormData(el('form'))].map(([k,v])=>[k,Number(v)]));
  const response=await fetch('/api/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  const result=await response.json();if(!response.ok)throw Error(result.error);
  el('probability').textContent=pct(result.probability,1);
  const color=result.level==='Élevé'?'#da536a':result.level==='Modéré'?'#d49529':'#1db290';
  el('gauge').style.setProperty('--angle',(result.probability*360)+'deg');el('gauge').style.setProperty('--gauge',color);
  el('level').textContent='Risque '+result.level.toLowerCase();el('level').style.color=color;
  el('status').textContent='Analyse disponible';el('status').style.color='#198b70';el('status').style.background='#e4faf3';
  el('profile').textContent=result.profile.name;el('group').textContent='Groupe '+result.cluster+' · '+result.profile.count+' étudiants';
  el('comparison').replaceChildren();
  for(const [key,name,max] of fields){
   const row=element('div','comp-row'), bars=element('div','comp-bars');
   for(const value of [payload[key],result.profile.means[key]]){const fill=element('div');fill.style.width=Math.max(0,Math.min(100,value/max*100))+'%';bars.append(fill);}
   row.append(element('span','',name),bars,element('b','',num(payload[key])+' / '+num(result.profile.means[key])));el('comparison').append(row);
  }
  el('tips').replaceChildren();for(const tip of result.recommendations)el('tips').append(element('li','',tip));
  el('empty').hidden=true;el('results').hidden=false;
 }catch(e){
  el('error').textContent=e.message;el('results').hidden=true;el('empty').hidden=false;el('status').textContent='En attente';el('status').style.color='';el('status').style.background='';
  el('tips').replaceChildren(element('li','','Lancez une analyse pour recevoir vos conseils.'));
 }finally{el('analyze').disabled=false;}
}
el('form').addEventListener('submit',e=>{e.preventDefault();analyze();});
document.querySelectorAll('[data-example]').forEach(btn=>btn.addEventListener('click',()=>{
 const values=btn.dataset.example==='regular'?[15,2,3.5,8]:[7,12,.5,5];
 ['note','absences','revision','sleep'].forEach((id,i)=>el(id).value=values[i]);analyze();
}));
document.querySelectorAll('nav a').forEach(link=>link.addEventListener('click',()=>{document.querySelectorAll('nav a').forEach(a=>a.classList.remove('active'));link.classList.add('active');}));
metrics();analyze();
