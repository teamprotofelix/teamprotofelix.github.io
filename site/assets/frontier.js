'use strict';
(() => {
  const source=document.getElementById('frontier-messages');
  let messages={};try{if(source)messages=JSON.parse(source.textContent);}catch{}
  window.tpfT=s=>Object.prototype.hasOwnProperty.call(messages,s)?messages[s]:s;
  const langs={ko:'index.html',en:'index.en.html',ja:'index.ja.html'};
  const lang=document.documentElement.lang;
  // The root/PWA launch remembers preference. Explicit locale paths always win.
  try {
    const home=new URL('./',location.href), preferred=localStorage.getItem('tpf-language');
    if(location.pathname===home.pathname&&!location.search&&Object.prototype.hasOwnProperty.call(langs,preferred)&&preferred!==lang){
      const next=new URL(langs[preferred],home);next.hash=location.hash;location.replace(next.href);
    }else if(Object.prototype.hasOwnProperty.call(langs,lang))localStorage.setItem('tpf-language',lang);
  }catch{} // Storage denial or unusual browsing contexts must not block the page.
  const links=[...document.querySelectorAll('[data-language]')];
  function preserveAnchor(){for(const a of links){const path=langs[a.dataset.language];if(path)a.setAttribute('href',path+location.hash);}}
  preserveAnchor();window.addEventListener('hashchange',preserveAnchor);
  const menu=document.getElementById('frontier-menu'), nav=document.getElementById('hq-nav'), header=document.querySelector('.top');
  if(menu&&nav){
    const compact=matchMedia('(max-width: 1100px)');
    function setOpen(open,returnFocus=false){nav.classList.toggle('frontier-open',open);menu.setAttribute('aria-expanded',String(open));if(returnFocus)menu.focus();}
    document.documentElement.classList.add('frontier-ready');menu.hidden=false;
    menu.addEventListener('click',()=>setOpen(menu.getAttribute('aria-expanded')!=='true'));
    nav.addEventListener('click',event=>{if(compact.matches&&event.target.closest('a'))setOpen(false);});
    document.addEventListener('keydown',event=>{if(event.key==='Escape'&&compact.matches&&menu.getAttribute('aria-expanded')==='true')setOpen(false,true);});
    compact.addEventListener?.('change',()=>setOpen(false));
    if(header&&'ResizeObserver' in window){new ResizeObserver(()=>{document.documentElement.style.setProperty('--frontier-header',`${Math.ceil(header.getBoundingClientRect().height)+12}px`);}).observe(header);}
  }
})();
