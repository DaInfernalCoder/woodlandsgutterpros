
const t=document.querySelector('.nav-toggle'),n=document.querySelector('.site-nav');
t&&t.addEventListener('click',()=>{const o=t.getAttribute('aria-expanded')!=='true';t.setAttribute('aria-expanded',o);n.classList.toggle('open',o);t.textContent=o?'Close':'Menu'});
document.querySelectorAll('[data-year]').forEach(e=>e.textContent=new Date().getFullYear());
const tabs=[...document.querySelectorAll('.sel-tabs button')];
tabs.forEach(b=>b.addEventListener('click',()=>{tabs.forEach(x=>{x.setAttribute('aria-selected',x===b);document.getElementById(x.getAttribute('aria-controls')).hidden=x!==b})}));
const f=document.querySelector('form[data-booking]');
if(f){f.addEventListener('submit',async e=>{e.preventDefault();const m=f.querySelector('.form-msg'),b=f.querySelector('button');b.disabled=true;
 try{const r=await fetch('/api/booking',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(f)))});
 const j=await r.json().catch(()=>({}));m.className='form-msg show';
 if(r.ok&&j.ok){m.textContent='Got it. We will call you to confirm the visit.';f.reset()}else{m.textContent=j.error||'That did not go through. Please call us instead.';b.disabled=false}
 }catch(x){m.className='form-msg show';m.textContent='That did not go through. Please call us instead.';b.disabled=false}});
 const d=f.querySelector('input[type=date]');if(d){const x=new Date();x.setDate(x.getDate()+1);d.min=x.toISOString().slice(0,10)}}
