// Minimal behavior: side menu, sticky header, sliders, blog filter, bio read more.
(function(){
  var d=document, h=d.querySelector('.site-header'), m=d.getElementById('sidemenu'), b=d.querySelector('.burger');
  function menu(open){m.classList.toggle('is-open',open);m.setAttribute('aria-hidden',!open);b.setAttribute('aria-expanded',open);d.body.style.overflow=open?'hidden':'';}
  b&&b.addEventListener('click',function(){menu(true)});
  d.querySelector('.sidemenu__close').addEventListener('click',function(){menu(false)});
  d.addEventListener('keydown',function(e){if(e.key==='Escape')menu(false)});
  window.addEventListener('scroll',function(){h.classList.toggle('is-fixed',window.scrollY>200)},{passive:true});
  d.querySelectorAll('[data-slider]').forEach(function(s){
    var sl=s.querySelectorAll('.tslide'),i=0;
    var list=s.querySelector('.tslider__list'),tr=s.querySelector('.tslider__track');
    function place(){var w=sl[0].getBoundingClientRect().width,g=16;list.style.transform='translateX('+((tr.clientWidth-w)/2-i*(w+g))+'px)';}
    function go(n){sl[i].classList.remove('is-active');i=(n+sl.length)%sl.length;sl[i].classList.add('is-active');place();}
    window.addEventListener('resize',place);place();
    s.querySelector('.arrow--prev').addEventListener('click',function(){go(i-1)});
    s.querySelector('.arrow--next').addEventListener('click',function(){go(i+1)});
    setInterval(function(){go(i+1)},8000);
  });
  d.querySelectorAll('[data-hoods]').forEach(function(s){
    s.querySelectorAll('.hoods__list button').forEach(function(btn){btn.addEventListener('click',function(){
      s.querySelectorAll('.hoods__list button,.hcard').forEach(function(x){x.classList.remove('is-on')});
      s.querySelectorAll('.hcard').forEach(function(x){x.inert=true});btn.classList.add('is-on');var hc=s.querySelector('.hcard[data-i="'+btn.dataset.i+'"]');hc.classList.add('is-on');hc.inert=false;});});
  });
  d.querySelectorAll('[data-collapse]').forEach(function(t){
    var btn=t.parentNode.querySelector('[data-toggle]'); if(t.scrollHeight<400){btn&&btn.remove();return;}
    t.classList.add('is-collapsed');
    btn.addEventListener('click',function(){var c=t.classList.toggle('is-collapsed');btn.textContent=c?'Read More':'Read Less';});
  });
  var grid=d.querySelector('[data-paginate]');
  if(grid){
    var per=+grid.dataset.paginate,cards=[].slice.call(grid.children),pager=d.querySelector('.pager'),cat='All',page=0;
    function draw(){
      var list=cards.filter(function(c){return cat==='All'||c.dataset.tag===cat});
      var pages=Math.max(1,Math.ceil(list.length/per)); if(page>=pages)page=0;
      cards.forEach(function(c){c.hidden=true});
      list.slice(page*per,page*per+per).forEach(function(c){c.hidden=false});
      list.slice(page*per,page*per+per).forEach(function(c,k){c.dataset.pos=k;});
      pager.innerHTML='';
      function mk(txt,target,cls,dis,label){var x=d.createElement('button');x.type='button';x.innerHTML=txt;if(cls)x.className=cls;if(label)x.setAttribute('aria-label',label);if(dis){x.disabled=true;}else if(target!==null){x.addEventListener('click',function(){page=target;draw();grid.scrollIntoView({behavior:'smooth'})});}return x;}
      pager.appendChild(mk('&laquo;',page-1,'pg-arrow',page===0,'Previous page'));
      var last=pages-1,gap=false;
      for(var p=0;p<pages;p++){
        var show=p===0||p===last||Math.abs(p-page)<=1||(page<=1&&p<=2)||(page>=last-1&&p>=last-2);
        if(!show){if(!gap){var e=d.createElement('span');e.className='pg-gap';e.textContent='\u2026';pager.appendChild(e);gap=true;}continue;}
        gap=false;pager.appendChild(mk(p+1,p,p===page?'is-on':'',false));
      }
      pager.appendChild(mk('&raquo;',page+1,'pg-arrow',page===last,'Next page'));
    }
    d.querySelectorAll('.cats button').forEach(function(btn){btn.addEventListener('click',function(){
      d.querySelectorAll('.cats button').forEach(function(x){x.classList.remove('is-on')});btn.classList.add('is-on');cat=btn.dataset.cat;page=0;draw();});});
    draw();
  }
})();
// Properties list: filters + pagination (5 per page)
(function(){
  var sec=document.querySelector('[data-props="past"]'); if(!sec) return;
  var cards=[].slice.call(sec.querySelectorAll('.pitem')),pg=sec.querySelector('.pgn'),empty=sec.querySelector('.pempty'),per=5,page=1;
  var q=sec.querySelector('[data-f=search]'),ranges={};
  sec.querySelectorAll('[data-range]').forEach(function(r){var i=r.querySelectorAll('input');ranges[r.dataset.range]={el:r,lo:i[0],hi:i[1],min:+r.dataset.min,max:+r.dataset.max};});
  function val(r,pos){var t=pos/100;return Math.round(r.min*Math.pow(r.max/r.min,t)/ (r.min>1000?1000:10))*(r.min>1000?1000:10);}
  function fmtP(v,end){if(end&&v>=50000000)return'$50 M+';if(!end&&v<=500000)return'<$500 K';return v>=1e6?'$'+(v/1e6).toFixed(v%1e6?1:0)+' M':'$'+Math.round(v/1e3)+' K';}
  function fmtS(v,end){if(end&&v>=10000)return'10 K+';if(!end&&v<=500)return'<500';return v>=1000?(v/1000).toFixed(1)+' K':''+v;}
  function filtered(){
    var t=(q.value||'').trim().toLowerCase(),p=ranges.price,s=ranges.sqft;
    var pl=+p.lo.value,ph=+p.hi.value,sl=+s.lo.value,sh=+s.hi.value;
    var pmin=pl<=0?0:val(p,pl),pmax=ph>=100?Infinity:val(p,ph),smin=sl<=0?0:val(s,sl),smax=sh>=100?Infinity:val(s,sh);
    return cards.filter(function(c){var pr=+c.dataset.price,sq=+c.dataset.sqft;
      return (!t||c.dataset.addr.indexOf(t)>-1)&&pr>=pmin&&pr<=pmax&&sq>=smin&&sq<=smax;});
  }
  function labels(){[['price',fmtP],['sqft',fmtS]].forEach(function(x){var r=ranges[x[0]];
    var a=+r.lo.value,b=+r.hi.value;if(a>b){r.lo.value=b;a=b;}
    r.el.querySelector('[data-lo]').textContent=x[1](a<=0?0:val(r,a),false)===undefined?'':(a<=0?(x[0]==='price'?'<$500 K':'<500'):x[1](val(r,a),false));
    r.el.querySelector('[data-hi]').textContent=b>=100?(x[0]==='price'?'$50 M+':'10 K+'):x[1](val(r,b),true);});}
  function draw(){
    var list=filtered(),pages=Math.max(1,Math.ceil(list.length/per)); if(page>pages)page=1;
    cards.forEach(function(c){c.hidden=true;});
    list.slice((page-1)*per,page*per).forEach(function(c){c.hidden=false;});
    empty.hidden=list.length>0; pg.innerHTML='';
    if(pages<2)return;
    function b(txt,n,on,dis){var x=document.createElement('button');x.type='button';x.textContent=txt;if(on)x.className='is-on';if(dis)x.disabled=true;else x.addEventListener('click',function(){page=n;draw();sec.scrollIntoView({behavior:'smooth'});});pg.appendChild(x);}
    function dots(){var s=document.createElement('span');s.textContent='\u2026';pg.appendChild(s);}
    b('\u00ab',page-1,false,page===1);
    var shown=[1,2,3,pages,page-1,page,page+1].filter(function(n,i,a){return n>=1&&n<=pages&&a.indexOf(n)===i;}).sort(function(a,b){return a-b;});
    var last=0;shown.forEach(function(n){if(n-last>1)dots();b(n,n,n===page);last=n;});
    b('\u00bb',page+1,false,page===pages);
  }
  var m=location.search.match(/page=(\d+)/);if(m)page=+m[1];
  q.addEventListener('input',function(){page=1;draw();});
  Object.keys(ranges).forEach(function(k){[ranges[k].lo,ranges[k].hi].forEach(function(i){i.addEventListener('input',function(){labels();page=1;draw();});});});
  sec.querySelector('[data-f=clear]').addEventListener('click',function(){q.value='';Object.keys(ranges).forEach(function(k){ranges[k].lo.value=0;ranges[k].hi.value=100;});labels();page=1;draw();});
  labels();draw();
})();
// Property detail: gallery, lightbox, accordions, description toggle
(function(){
  var g=document.querySelector('[data-gallery]'); if(!g) return;
  var lb=document.querySelector('[data-lightbox]'),imgs=[].slice.call(lb.querySelectorAll('img')),cells=[].slice.call(g.querySelectorAll('.pgal__cell img')),page=0,per=5;
  function show(){cells.forEach(function(c,i){var im=imgs[(page*per+i)%imgs.length];if(!im){c.parentNode.hidden=true;return;}c.parentNode.hidden=imgs.length<=i&&imgs.length<per;c.src=im.currentSrc||im.src;c.alt=im.alt;});}
  var pages=Math.max(1,Math.ceil(imgs.length/per));
  document.querySelector('[data-prev]').addEventListener('click',function(){page=(page-1+pages)%pages;show();});
  document.querySelector('[data-next]').addEventListener('click',function(){page=(page+1)%pages;show();});
  var ob=document.querySelector('[data-open-lightbox]');if(ob)ob.addEventListener('click',function(){lb.hidden=false;document.body.style.overflow='hidden';imgs.forEach(function(i){i.loading='eager';});});
  function close(){lb.hidden=true;document.body.style.overflow='';}
  document.querySelector('[data-close-lightbox]').addEventListener('click',close);
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!lb.hidden)close();});
  show();
  document.querySelectorAll('.pacc__head').forEach(function(h){h.addEventListener('click',function(){var a=h.parentNode,o=a.classList.toggle('is-open');h.setAttribute('aria-expanded',o);});});
  document.querySelectorAll('.pacc').forEach(function(a,i){var first=a.parentNode.querySelector('.pacc')===a;a.classList.toggle('is-open',first);});
  var d=document.querySelector('[data-collapse2]');
  if(d){var b=d.querySelector('[data-toggle2]');b.addEventListener('click',function(){var c=d.classList.toggle('is-collapsed');b.textContent=c?'Read More':'Read Less';});}
})();

/* properties: mobile Show Filters toggle */
document.querySelectorAll('.pf-toggle').forEach(function(btn){
  btn.addEventListener('click', function(){
    var f = btn.nextElementSibling;
    if(!f || !f.classList.contains('pfilters')) return;
    var open = f.classList.toggle('is-open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.firstChild.nodeValue = open ? 'Hide Filters' : 'Show Filters';
  });
});

/* home: blog carousel (4 posts per slide, all posts) */
document.querySelectorAll('[data-bslider]').forEach(function(s){
  var sl=s.querySelectorAll('.bslide'),i=0;
  function go(n){sl[i].classList.remove('is-active');sl[i].inert=true;i=(n+sl.length)%sl.length;sl[i].classList.add('is-active');sl[i].inert=false;}
  var sec=s.closest('section');
  sec.querySelector('[data-bprev]').addEventListener('click',function(){go(i-1)});
  sec.querySelector('[data-bnext]').addEventListener('click',function(){go(i+1)});
});
(function(){
  document.querySelectorAll('[data-goto]').forEach(function(a){
    function go(){ location.href = a.getAttribute('data-goto'); }
    a.addEventListener('click', go);
    a.addEventListener('keydown', function(e){ if(e.key==='Enter'||e.key===' '){ e.preventDefault(); go(); } });
  });
})();

(function(){
  var g=document.querySelector('[data-tpaginate]'); if(!g) return;
  var per=+g.dataset.tpaginate,items=[].slice.call(g.children),pager=document.querySelector('.tpager'),page=0;
  items.forEach(function(li){var b=li.querySelector('.tl-item__more');if(b)b.addEventListener('click',function(){li.querySelector('.tl-item__body').textContent=li.dataset.full;});});
  function draw(){
    var pages=Math.ceil(items.length/per);
    items.forEach(function(li,k){li.hidden=Math.floor(k/per)!==page;});
    pager.innerHTML='';
    function mk(txt,target,cls,dis,label){var x=document.createElement('button');x.type='button';x.innerHTML=txt;if(cls)x.className=cls;if(label)x.setAttribute('aria-label',label);if(dis)x.disabled=true;else x.addEventListener('click',function(){page=target;draw();});return x;}
    pager.appendChild(mk('&laquo;',page-1,'pg-arrow',page===0,'Previous page'));
    for(var p=0;p<pages;p++)pager.appendChild(mk(p+1,p,p===page?'is-on':'',false));
    pager.appendChild(mk('&raquo;',page+1,'pg-arrow',page===pages-1,'Next page'));
  }
  draw();
})();
(function(){
  var g=document.querySelector('[data-paged]');if(!g)return;
  var nav=document.querySelector('[data-pagination]'),cards=[].slice.call(g.children),per=+g.dataset.paged,pages=Math.ceil(cards.length/per),cur=1;
  if(pages<2)return;nav.hidden=false;
  var links=nav.querySelectorAll('[data-pg]');
  function show(n){cur=Math.max(1,Math.min(pages,n));
    cards.forEach(function(c,i){c.hidden=Math.floor(i/per)+1!==cur;});
    links.forEach(function(a){a.classList.toggle('is-on',+a.dataset.pg===cur);if(+a.dataset.pg===cur)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
    nav.querySelector('.pg-prev').classList.toggle('is-off',cur===1);nav.querySelector('.pg-next').classList.toggle('is-off',cur===pages);}
  nav.addEventListener('click',function(e){var a=e.target.closest('a');if(!a)return;e.preventDefault();
    if(a.dataset.pg)show(+a.dataset.pg);else if(a.parentNode.className==='pg-prev')show(cur-1);else show(cur+1);});
  show(1);
})();

(function(){
  var ul=document.querySelector('[data-hood-names]');if(!ul)return;
  var li=[].slice.call(ul.children),n=li.length,show=7,start=0;
  function render(){li.forEach(function(x,i){var k=(i-start+n)%n;x.hidden=k>=show;x.style.order=k;});}
  var sec=ul.closest('.hoods__list');
  sec.querySelector('[data-hood-prev]').addEventListener('click',function(){start=(start-1+n)%n;render();});
  sec.querySelector('[data-hood-next]').addEventListener('click',function(){start=(start+1)%n;render();});
  ul.style.display='flex';ul.style.flexDirection='column';render();
})();
