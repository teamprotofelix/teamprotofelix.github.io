'use strict';
(() => {
 const tr=s=>window.tpfT?.(s)??s;
 const search=document.querySelector('#library-search'), domain=document.querySelector('#library-domain');
 if(!search||!domain)return;
 const cards=[...document.querySelectorAll('.library-card')];
 const norm=s=>s.normalize('NFKC').toLocaleLowerCase().trim();
 function render(){const terms=norm(search.value).split(/\s+/).filter(Boolean);let count=0;for(const c of cards){const show=(domain.value==='all'||c.dataset.libraryDomains.split(' ').includes(domain.value))&&terms.every(t=>norm(c.textContent+' '+(c.dataset.search||'')).includes(t));c.hidden=!show;if(show)count++;}document.querySelector('#library-results').textContent=`${count} / ${cards.length}${tr('개 문서 근거')}`;document.querySelector('#library-empty').hidden=count!==0;}
 function reset(){search.value='';domain.value='all';render();}
 search.addEventListener('input',render);domain.addEventListener('change',render);document.querySelector('#library-reset').addEventListener('click',()=>{reset();search.focus();});
 for(const a of document.querySelectorAll('[data-library-target]'))a.addEventListener('click',reset);
 for(const a of document.querySelectorAll('[data-library-question]'))a.addEventListener('click',()=>{const f=document.querySelector('#question-domain');if(f){f.value='all';f.dispatchEvent(new Event('change'));}});
 window.addEventListener('hashchange',()=>{let target;try{target=document.getElementById(decodeURIComponent(location.hash.slice(1)));}catch{return;}if(target?.matches('.library-card[hidden]')){reset();target.scrollIntoView();}});
 render();
})();
