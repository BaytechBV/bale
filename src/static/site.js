// Map: every .map[data-studios] becomes a Leaflet map with one marker per studio.
function initMaps(){
  document.querySelectorAll('.map[data-studios]').forEach(el=>{
    const s=JSON.parse(el.dataset.studios); if(!s.length||!window.L) return;
    const m=L.map(el,{scrollWheelZoom:false}); L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© OpenStreetMap'}).addTo(m);
    const icon=L.divIcon({className:'',html:'<svg width="28" height="38" viewBox="0 0 28 38"><path d="M14 0C6.3 0 0 6.2 0 13.9 0 24.3 14 38 14 38s14-13.7 14-24.1C28 6.2 21.7 0 14 0z" fill="#7a2e4a"/><circle cx="14" cy="14" r="5.5" fill="#fbe9ee"/></svg>',iconSize:[28,38],iconAnchor:[14,38],popupAnchor:[0,-34]});
    const esc=t=>(t||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
    const b=[]; s.forEach(x=>{b.push([x.lat,x.lng]); L.marker([x.lat,x.lng],{icon}).addTo(m).bindPopup('<b>'+esc(x.name)+'</b><br>'+esc(x.address)+' '+esc(x.city)+(x.note?'<br><small>'+esc(x.note)+'</small>':'')+(x.url?'<br><a href="'+esc(x.url)+'" target="_blank" rel="noopener nofollow">Website ↗</a>':''));});
    b.length>1?m.fitBounds(b,{padding:[30,30]}):m.setView(b[0],13);
  });
}
window.addEventListener('load',initMaps);

// Registration tabs + prefill
const tabs=document.querySelectorAll('.tabs a');
function showTab(id){document.querySelectorAll('form.reg').forEach(f=>f.hidden=f.id!==id);tabs.forEach(a=>a.classList.toggle('on',a.hash==='#'+id));}
tabs.forEach(a=>a.addEventListener('click',ev=>{ev.preventDefault();history.replaceState(null,'',a.hash);showTab(a.hash.slice(1));}));
if(location.hash==='#studio')showTab('studio');
const qc=new URLSearchParams(location.search).get('city');if(qc)document.querySelectorAll('form.reg input[name=city]').forEach(i=>i.value=qc);

// Submit to Firestore REST (create-only rules, server timestamp).
document.querySelectorAll('form.reg').forEach(f=>f.addEventListener('submit',async ev=>{
  ev.preventDefault(); const msg=f.querySelector('.msg'), btn=f.querySelector('button');
  if(f.website.value) return; // honeypot
  const d=new FormData(f), fields={type:{stringValue:f.dataset.type},lang:{stringValue:document.documentElement.lang},page:{stringValue:location.pathname},consent:{booleanValue:true}};
  for(const k of ['parentName','email','phone','childName','childAge','city','level','lessonLang','studio','message']){const v=(d.get(k)||'').toString().trim();if(v)fields[k]={stringValue:v};}
  const days=d.getAll('days'); if(days.length) fields.days={stringValue:days.join(',')};
  const id=crypto.randomUUID(), P=window.FB.project, base='projects/'+P+'/databases/(default)/documents';
  btn.disabled=true; msg.className='msg'; msg.textContent='…';
  try{
    const r=await fetch('https://firestore.googleapis.com/v1/'+base+':commit?key='+window.FB.key,{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({writes:[{update:{name:base+'/registrations/'+id,fields},currentDocument:{exists:false},updateTransforms:[{fieldPath:'createdAt',setToServerValue:'REQUEST_TIME'}]}]})});
    if(!r.ok) throw new Error(r.status);
    f.reset(); msg.className='msg ok'; msg.textContent=f.dataset.ok;
  }catch(e){msg.className='msg err'; msg.textContent=f.dataset.err;}
  btn.disabled=false;
}));
