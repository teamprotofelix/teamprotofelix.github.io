'use strict';
(() => {
 const section=document.querySelector('#constellation-interactive'), data=document.querySelector('#constellation-data');
 if(!section||!data)return;
 const graph=JSON.parse(data.textContent), by=new Map(graph.nodes.map(n=>[n.id,n]));
 const select=document.querySelector('#constellation-node'), type=document.querySelector('#constellation-type'), svg=document.querySelector('#constellation-svg'), neighbors=document.querySelector('#constellation-neighbors');
 const status=document.querySelector('#constellation-status'), focus=document.querySelector('#constellation-focus'), description=document.querySelector('#constellation-description'), anchor=document.querySelector('#constellation-anchor');
 const tr=s=>window.tpfT?.(s)??s;
 const labels={thematic:tr('주제상 연결'),documented:tr('등록 문서 근거'),proposed:tr('탐구 제안')}, kinds={domain:tr('연구 분야'),project:tr('프로젝트'),question:tr('탐구 질문'),evidence:tr('문서 근거')};
 const initial=by.has('domain:intelligence')?'domain:intelligence':graph.nodes[0].id;
 const ns='http://www.w3.org/2000/svg';
 function shape(tag,attrs,parent=svg){const el=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))el.setAttribute(k,String(v));parent.append(el);return el;}
 function focusNode(id){if(!by.has(id))return;select.value=id;select.dispatchEvent(new Event('change',{bubbles:true}));}
 function textAt(label,x,y,klass,parent=svg){const el=shape('text',{x,y,'text-anchor':'middle',class:klass},parent);el.textContent=label;return el;}
 function node(n,x,y,center=false,showLabel=false){const g=shape('g',{class:`cg-node cg-${n.kind}${center?' cg-center':''}`,transform:`translate(${x} ${y})`});const r=center?24:11;shape('circle',{r:r+6,class:'cg-halo'},g);shape('circle',{r,class:'cg-dot'},g);const t=shape('title',{},g);t.textContent=n.title; if(center){textAt(n.title.length>22?n.title.slice(0,21)+'…':n.title,0,44,'cg-label',g);}else{if(showLabel)textAt(n.title.length>15?n.title.slice(0,14)+'…':n.title,0,30,'cg-small-label',g);g.addEventListener('click',()=>focusNode(n.id));g.setAttribute('aria-hidden','true');}}
 function render(){
  const n=by.get(select.value)||by.get(initial);if(!n)return;
  const links=graph.relations.filter(x=>(x.from===n.id||x.to===n.id)&&(type.value==='all'||x.relation_type===type.value)).map(x=>({edge:x,node:by.get(x.from===n.id?x.to:x.from)}));
  links.sort((a,b)=>a.node.kind.localeCompare(b.node.kind)||a.node.title.localeCompare(b.node.title,document.documentElement.lang||'ko'));
  status.textContent=`${kinds[n.kind]}${n.status?' · '+n.status:''} · ${tr('직접 연결 {n}개').replace('{n}',links.length)}`;focus.textContent=n.title;description.textContent=n.description;anchor.href=n.anchor;svg.replaceChildren();neighbors.replaceChildren();
  const cx=340,cy=258;shape('circle',{cx,cy,r:183,class:'cg-orbit'});shape('circle',{cx,cy,r:105,class:'cg-orbit'});
  // A fixed, reproducible radial neighborhood. No continuous physics simulation.
  const outer=links.length>12?Math.ceil(links.length*.65):links.length;
  const pts=links.map((l,i)=>{const ring=i<outer?outer:links.length-outer,j=i<outer?i:i-outer,r=i<outer?183:105,a=-Math.PI/2+2*Math.PI*j/Math.max(ring,1);return {...l,x:cx+Math.cos(a)*r,y:cy+Math.sin(a)*r};});
  for(const p of pts)shape('line',{x1:cx,y1:cy,x2:p.x,y2:p.y,class:`cg-edge cg-${p.edge.relation_type}`});
  for(const p of pts)node(p.node,p.x,p.y,false,links.length<=10);node(n,cx,cy,true);
  for(const l of links){const row=document.createElement('div'),button=document.createElement('button'),reason=document.createElement('small');row.className='constellation-neighbor';button.type='button';button.textContent=`${l.node.title} · ${kinds[l.node.kind]}`;button.addEventListener('click',()=>{focusNode(l.node.id);select.focus();});reason.textContent=`${labels[l.edge.relation_type]} · ${l.edge.rationale}${l.edge.evidence_ref?' · '+l.edge.evidence_ref:''}`;row.append(button,reason);neighbors.append(row);}
  if(!links.length){const p=document.createElement('p');p.textContent=n.status==='UNKNOWN'?tr('상세 미확인 프로젝트: 관계를 부여하지 않았습니다.'):tr('선택한 유형의 관계가 없습니다.');neighbors.append(p);}
 }
 select.value=initial;select.addEventListener('change',render);type.addEventListener('change',render);document.querySelector('#constellation-home').addEventListener('click',()=>{type.value='all';focusNode(initial);});
 // Existing filters may hide linked cards. Reset only the relevant filter on navigation.
 anchor.addEventListener('click',()=>{const target=document.getElementById(anchor.hash.slice(1));if(!target?.hidden)return;if(target.matches('.project'))document.querySelector('#reset')?.click();if(target.matches('.question-card')){const f=document.querySelector('#question-domain');f.value='all';f.dispatchEvent(new Event('change'));}if(target.matches('.library-card'))document.querySelector('#library-reset')?.click();});
 render();section.hidden=false;
})();
