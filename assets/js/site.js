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
    function go(n){sl[i].classList.remove('is-active');i=(n+sl.length)%sl.length;sl[i].classList.add('is-active');}
    s.querySelector('.arrow--prev').addEventListener('click',function(){go(i-1)});
    s.querySelector('.arrow--next').addEventListener('click',function(){go(i+1)});
    setInterval(function(){go(i+1)},8000);
  });
  d.querySelectorAll('[data-hoods]').forEach(function(s){
    s.querySelectorAll('.hoods__list button').forEach(function(btn){btn.addEventListener('click',function(){
      s.querySelectorAll('.hoods__list button,.hcard').forEach(function(x){x.classList.remove('is-on')});
      btn.classList.add('is-on');s.querySelector('.hcard[data-i="'+btn.dataset.i+'"]').classList.add('is-on');});});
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
      pager.innerHTML='';
      for(var p=0;p<pages;p++){var x=d.createElement('button');x.type='button';x.textContent=p+1;if(p===page)x.className='is-on';(function(p){x.addEventListener('click',function(){page=p;draw();grid.scrollIntoView({behavior:'smooth'})})})(p);pager.appendChild(x);}
    }
    d.querySelectorAll('.cats button').forEach(function(btn){btn.addEventListener('click',function(){
      d.querySelectorAll('.cats button').forEach(function(x){x.classList.remove('is-on')});btn.classList.add('is-on');cat=btn.dataset.cat;page=0;draw();});});
    draw();
  }
})();
