'use strict';
const one=(selector,root=document)=>root.querySelector(selector);
const all=(selector,root=document)=>[...root.querySelectorAll(selector)];
const menu=one('#menu'),links=one('#links');
function setMenu(open){
  menu.setAttribute('aria-expanded',String(open));
  links.classList.toggle('open',open);
}
menu.onclick=()=>setMenu(!links.classList.contains('open'));
document.addEventListener('click',e=>{if(!menu.contains(e.target)) setMenu(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape')setMenu(false)});

for(const root of all('#hero,#reviews')){
  const slides=all('.slide',root);
  let index=0,start;
  function change(step){
    index=(index+step+slides.length)%slides.length;
    slides.forEach((slide,i)=>{slide.hidden=index!==i});
  }
  all('[data-step]',root).forEach(b=>b.onclick=()=>change(+b.dataset.step));
  root.addEventListener('touchstart',e=>{start=e.changedTouches[0]},{passive:true});
  root.addEventListener('touchend',e=>{
    const end=e.changedTouches[0],dx=end.clientX-start.clientX;
    if(Math.abs(dx)>60&&Math.abs(dx)>Math.abs(end.clientY-start.clientY))change(dx<0?1:-1)
  },{passive:true});
}

const savedKey='balaji.shortlist.v1',notice=one('#notice');
let saved=new Set(),timeout;
function readSaved(){
  try{saved=new Set(JSON.parse(localStorage.getItem(savedKey)||'[]'))}catch{}
  for(const b of all('[data-save]')){
    const active=saved.has(b.dataset.save);
    b.setAttribute('aria-pressed',active);
    b.title=active?'Remove from shortlist':'Save property';
  }
}
function notify(message){
  clearTimeout(timeout);
  notice.innerHTML=message;
  timeout=setTimeout(()=>notice.replaceChildren(),5000);
}
readSaved();
for(const b of all('[data-save]')){
  b.onclick=()=>{
    const id=b.dataset.save, was=saved.has(id);
    if(was)saved.delete(id);else saved.add(id);
    try{
      localStorage.setItem(savedKey,JSON.stringify([...saved]));
      notify((was?'Removed from shortlist':'Saved on this device')+'<a href="'+one('nav .brand').href.replace(/index\.html$/,'properties.html?intent=Saved')+'">View saved</a>');
    }catch{notify('Storage unavailable. This change is temporary.')}
    readSaved();filter();
  };
}
window.addEventListener('pageshow',()=>{readSaved();filter()});
window.addEventListener('storage',()=>{readSaved();filter()});

const form=one('#discovery'),counter=one('#counter'),sort=one('#sort'),cards=all('.property');
const purchase=['Under ₹3 Cr','₹3 to ₹6 Cr','Above ₹6 Cr'],lease=['Under ₹2 L/mo','₹2 to ₹3 L/mo','Above ₹3 L/mo'];
function fields(){
  const f=form.elements,mode=f.intent.value;
  const office=mode==='Commercial'||mode==='Rent';
  if(mode==='Buy'&&f.type.value==='Office')f.type.value='';
  if(office)f.type.value='Office';
  for(const o of f.type.options)o.disabled=o.value==='Office'&&mode==='Buy';
  f.type.disabled=office;
  const commercial=office||f.type.value==='Office';
  if(commercial)f.bhk.value='';
  f.bhk.disabled=commercial;
  const ranges=commercial?lease:mode==='Buy'?purchase:[...purchase,...lease];
  const old=f.budget.value;
  f.budget.replaceChildren(new Option('Select range',''),...ranges.map(t=>new Option(t,t)));
  if(ranges.includes(old))f.budget.value=old;
}
function filter(){
  if(!counter)return;
  const f=form.elements,mode=f.intent.value,budget=f.budget.value;
  let count=0;
  const score=card=>+card.dataset.price*(card.dataset.type==='Office'?1:100);
  const ordered=cards.slice().sort((a,b)=>sort.selectedIndex===0?0:(score(a)-score(b))*(sort.selectedIndex===1?1:-1));
  for(const card of ordered){
    const d=card.dataset,office=d.type==='Office',p=+d.price;
    const ranges=office?lease:purchase;
    const band=p<(office?2:3)?0:p<=(office?3:6)?1:2;
    const show=(mode==='Saved'?saved.has(d.id):mode==='All'||(mode==='Buy'?!office:office))
      &&(!f.area.value||f.area.value===d.area)&&(!f.type.value||f.type.value===d.type)
      &&(!budget||budget===ranges[band])&&(!f.bhk.value||parseInt(f.bhk.value)===Number(d.bhk));
    card.hidden=!show;
    card.parentNode.append(card);
    if(show)count++;
  }
  counter.textContent=count+(count===1?' property':' properties');
  one('#empty').hidden=count!==0;
  const none=mode==='Saved'&&!saved.size;
  one('#empty h3').textContent=none?'Your shortlist is empty.':'No matching properties.';
  one('#empty p').textContent=none?'Use the heart on a listing to save it here.':'Try a wider search or ask Harish for other options.';
}
function updateQuery(){
  const params=new URLSearchParams(new FormData(form));
  for(const [k,v] of [...params])if(!v)params.delete(k);
  try{history.replaceState(null,'','?'+params)}catch{}
}
if(form){
  const f=form.elements,params=new URLSearchParams(location.search);
  if(counter){
    f.intent.value=params.get('intent')||'All';
    for(const k of ['area','type','bhk'])f[k].value=params.get(k)||'';
    sort.onchange=filter;
    one('#clear').onclick=()=>{
      form.reset();f.intent.value='All';sort.selectedIndex=0;fields();filter();updateQuery();
    }
  }
  fields();
  if(params.has('budget'))f.budget.value=params.get('budget');
  filter();
  form.onchange=e=>{
    if(e.target.name==='intent'){f.type.value='';f.budget.value=''}
    fields();
    if(counter){filter();updateQuery()}
  };
  if(counter)form.onsubmit=e=>{
    e.preventDefault();filter();updateQuery();
    counter.scrollIntoView({block:'start'});
  }
}
const locs=all('[data-loc]');
function choose(place){
  for(const item of locs)item.setAttribute('aria-pressed',item.dataset.loc===place);
  for(const item of all('[data-preview]'))item.hidden=item.dataset.preview!==place;
}
choose('Malad West');
for(const item of locs){
  item.onclick=()=>choose(item.dataset.loc);
  item.onkeydown=e=>{
    if(e.key==='Enter'||e.key===' '){e.preventDefault();choose(item.dataset.loc)}
  };
  item.onmouseenter=()=>{if(matchMedia('(hover:hover)').matches)choose(item.dataset.loc)};
}
const lead=one('#lead');
for(const item of all('[data-service]')){
  item.onfocus=item.onmouseenter=()=>one('.services img').src='photo-'+item.dataset.pic+'.webp';
  item.onclick=()=>lead.elements.service.value=item.dataset.service;
}
if(lead){
  const f=lead.elements;
  f.phone.oninput=()=>f.phone.setCustomValidity('');
  lead.onsubmit=e=>{
    e.preventDefault();
    const digits=f.phone.value.replace(/\D/g,'');
    if(digits.length<8||digits.length>15){
      f.phone.setCustomValidity('Enter a phone number with 8 to 15 digits.');f.phone.reportValidity();return;
    }
    const text='Hi Harish, my name is '+f.client.value.trim()+'.\nI’m interested in your service: '+f.service.value+'.\nPreferred location: '+f.area.value.trim()+'.\nMy phone number: '+f.phone.value.trim();
    location.assign('https://wa.me/919987502755?text='+encodeURIComponent(text));
  };
}
const dialog=one('#dialog'),modal=one('#modal');
one('.close').onclick=()=>dialog.close();
dialog.onclick=e=>{if(e.target===dialog)dialog.close()};
dialog.onclose=()=>{modal.replaceChildren();dialog.onkeydown=null};
function show(label){
  dialog.setAttribute('aria-label',label);
  dialog.showModal();
}
const info={
  privacy:['Privacy Policy','Your shortlist stays in this browser’s local storage. Remove saved homes using the heart on each listing or clear site data. The enquiry form opens WhatsApp with your details in a draft. WhatsApp receives the draft when you continue. You decide whether to send it to the advisor. Fonts may load from Google Fonts.'],
  disclaimer:['MahaRERA Disclaimer','Listings, plans, pricing, photographs and travel times are illustrative. They do not constitute an offer. Request current project details and registration documents directly from the advisor and check the official MahaRERA portal before relying on project information.']
};
for(const b of all('[data-info]'))b.onclick=()=>{
  const [label,copy]=info[b.dataset.info];
  modal.innerHTML='<div class="info"><h3>'+label+'</h3><p>'+copy+'</p></div>';
  show(label);
};
for(const button of all('[data-full]'))button.onclick=()=>{
  const photos=button.closest('#gallery')?all('#gallery img'):[one('img',button)];
  let i=photos.indexOf(one('img',button));
  const img=new Image();
  function step(n){
    i=(i+n+photos.length)%photos.length;
    img.src=photos[i].src;img.alt=photos[i].alt;
  }
  step(0);modal.replaceChildren(img);
  if(photos.length>1){
    const actions=document.createElement('div');actions.className='actions';
    for(const n of [-1,1]){
      const b=document.createElement('button');b.className='round';b.textContent=n===1?'›':'‹';
      b.setAttribute('aria-label',n===1?'Next photo':'Previous photo');b.onclick=()=>step(n);actions.append(b);
    }
    modal.append(actions);
    dialog.onkeydown=e=>{if(e.key==='ArrowRight')step(1);if(e.key==='ArrowLeft')step(-1)};
  }
  show('Photo viewer');
};
const emi=one('.emi[data-cost]');
if(emi){
  const money=v=>'₹'+Math.round(v).toLocaleString('en-IN');
  function calculate(){
    if(all('input',emi).some(x=>!x.validity.valid)){
      one('#payment').textContent='';one('#terms').textContent='Enter a valid payment, rate and term.';one('#breakdown').textContent='';return;
    }
    const cost=+emi.dataset.cost,down=+one('#down').value,rate=+one('#rate').value,years=+one('#years').value;
    const principal=cost*(1-down/100),r=rate/1200,months=years*12;
    const payment=r?principal*r/(1-Math.pow(1+r,-months)):principal/months;
    one('#payment').textContent=money(payment)+' / month';
    one('#terms').textContent=down+'% down payment · '+rate+'% p.a. · '+years+' years';
    one('#breakdown').textContent='Loan '+money(principal)+' · Total interest '+money(payment*months-principal)+' · Total repayments '+money(payment*months);
  }
  emi.oninput=calculate;calculate();
}
// Once the page has loaded, fetch the remaining photos in the background so they are
// ready before the visitor scrolls to them. Skipped when the browser asks to save data.
addEventListener('load',()=>{
  const c=navigator.connection;
  if(c&&(c.saveData||/2g/.test(c.effectiveType||'')))return;
  const warm=()=>{for(const img of all('img[loading=lazy]'))if(!img.closest('[hidden]'))img.loading='eager'};
  'requestIdleCallback' in window?requestIdleCallback(warm,{timeout:2500}):setTimeout(warm,1200);
});
