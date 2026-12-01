
const t=document.querySelector('.nav-toggle'),n=document.querySelector('.site-nav');
t&&t.addEventListener('click',()=>{const o=t.getAttribute('aria-expanded')!=='true';t.setAttribute('aria-expanded',o);n.classList.toggle('open',o);t.textContent=o?'Close':'Menu'});
document.querySelectorAll('[data-year]').forEach(e=>e.textContent=new Date().getFullYear());
const tabs=[...document.querySelectorAll('.sel-tabs button')];
tabs.forEach(b=>b.addEventListener('click',()=>{tabs.forEach(x=>{x.setAttribute('aria-selected',x===b);document.getElementById(x.getAttribute('aria-controls')).hidden=x!==b})}));
