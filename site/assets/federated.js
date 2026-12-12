'use strict';
(() => {
  const normalize=v=>String(v).normalize('NFKC').toLowerCase().trim();
  function matches(r,q,type,node=''){
    return (type==='all'||r.kind===type)&&(!node||r.nodes.includes(node))&&normalize(q).split(/\s+/).filter(Boolean).every(w=>normalize(r.search).includes(w));
  }
  if(typeof module==='object'&&module.exports)module.exports={matches,normalize};
  if(typeof document==='undefined')return;
  const get=id=>document.getElementById(id), payload=get('fed-data');
  if(!payload)return;
  const data=JSON.parse(payload.textContent),labels=data.labels,controls=get('fed-controls'),query=get('fed-query'),type=get('fed-type'),results=get('fed-results'),more=get('fed-more'),graph=get('constellation-node');
  if(!controls||!query||!type||!results||!more)return;
  let node='',limit=24;
  const make=(tag,text)=>{const el=document.createElement(tag);if(text!==undefined)el.textContent=text;return el;};
  function reveal(hash){
    const t=get(hash.slice(1));if(!t||!t.closest('[hidden]'))return;
    if(t.matches('.project'))get('reset')?.click();
    if(t.matches('.question-card')){const f=get('question-domain');if(f){f.value='all';f.dispatchEvent(new Event('change'));}}
    if(t.matches('.library-card'))get('library-reset')?.click();
    if(hash.startsWith('#evo-'))get('evo-reset')?.click();
  }
  function render(){
    const visible=data.records.filter(r=>matches(r,query.value,type.value,node));
    get('fed-count').textContent=labels.results+': '+visible.length+(node?' · '+(graph?.selectedOptions[0]?.textContent||node):'');
    get('fed-count').dataset.graphNode=node;
    get('fed-empty').hidden=visible.length!==0;more.hidden=visible.length<=limit;results.replaceChildren();
    for(const r of visible.slice(0,limit)){
      const card=make('article');card.className='fed-result';card.dataset.recordId=r.id;
      card.append(make('p',labels[r.kind]+(r.status_label?' · '+r.status_label:'')),make('h3',r.title),make('p',r.summary));
      const context=make('dl');context.className='fed-context';
      for(const [key,items] of [['related_domains',r.related_domains],['related_projects',r.related_projects],['methods',r.methods]]){
        if(!items.length)continue;
        context.append(make('dt',labels[key]),make('dd',items.map(item=>item.title).join(' · ')));
      }
      if(context.childElementCount)card.append(context);
      const a=make('a',labels.open);a.href=r.href;
      if(r.href.startsWith('#'))a.addEventListener('click',()=>reveal(r.href));
      else {a.target='_blank';a.rel='noopener noreferrer';}
      card.append(a);
      if(r.source){const s=make('a',labels[r.source_role]||labels.source);s.dataset.sourceRole=r.source_role;s.href=r.source;s.target='_blank';s.rel='noopener noreferrer';card.append(s);}
      const focus=r.kind==='relation'?r.nodes[0]:r.id;
      if(graph&&[...graph.options].some(o=>o.value===focus)){
        const b=make('button',labels.node);b.type='button';b.addEventListener('click',()=>{graph.value=focus;graph.dispatchEvent(new Event('change',{bubbles:true}));location.hash='constellation';graph.focus();});card.append(b);
      }
      results.append(card);
    }
  }
  const restart=()=>{limit=24;render();};
  query.addEventListener('input',restart);type.addEventListener('change',restart);
  get('fed-reset').addEventListener('click',()=>{node='';query.value='';type.value='all';restart();query.focus();});
  get('fed-graph').disabled=!graph;get('fed-graph').addEventListener('click',()=>{node=graph?.value||'';query.value='';type.value='all';restart();query.focus();});
  graph?.addEventListener('change',()=>{if(node){node=graph.value;restart();}});
  more.addEventListener('click',()=>{limit+=24;render();});
  document.addEventListener('keydown',event=>{if(event.key==='/'&&!event.altKey&&!event.ctrlKey&&!event.metaKey&&!event.shiftKey&&!event.target.closest?.('input, textarea, select, [contenteditable]')){event.preventDefault();query.focus();}});
  document.querySelectorAll('#research-federation a[href^="#"],#research-timeline a[href^="#"]').forEach(a=>a.addEventListener('click',()=>reveal(a.hash)));
  controls.hidden=false;render();
})();
