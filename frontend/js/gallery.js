document.addEventListener('DOMContentLoaded',()=>{
 const grid=document.getElementById('media-grid');if(!grid)return;
 const buttons=[...document.querySelectorAll('[data-filter]')];
 const cards=[...grid.querySelectorAll('.media-card')];
 const search=document.getElementById('media-search');
 const empty=document.getElementById('media-empty');let filter='all';
 function render(){const q=(search?.value||'').trim().toLowerCase();let count=0;cards.forEach(card=>{const matchType=filter==='all'||card.dataset.type===filter;const matchText=!q||(card.dataset.search+' '+card.textContent).toLowerCase().includes(q);const visible=matchType&&matchText;card.hidden=!visible;if(visible)count++;});if(empty)empty.hidden=count!==0;}
 buttons.forEach(btn=>btn.addEventListener('click',()=>{filter=btn.dataset.filter;buttons.forEach(b=>{const on=b===btn;b.classList.toggle('is-active',on);b.setAttribute('aria-pressed',String(on));});render();}));
 search?.addEventListener('input',render);render();
});
