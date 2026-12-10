/* Diseño BEC v1.0: movimiento e integración visual; sin cálculos estadísticos. */
(() => {
  'use strict';
  const media = matchMedia('(prefers-reduced-motion: reduce)');
  const charts = new Map(), running = new WeakMap();
  const C = Object.freeze({brand:'#0B3777',acento:'#FC8900',oro:'#FFB600',serie2:'#D96A00',
    gris:'#66728A',texto:'#2D2727',linea:'#DDE3EC',fondo:'#F5F7FB',
    t1:'#2F5E9E',t2:'#6F95CF',t3:'#A9C3E8',neg:'#1493A3'});
  const FONT = "'IBM Plex Sans', system-ui, sans-serif";
  const html = v => String(v ?? '').replace(/[&<>\"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',"'":'&#39;'}[c]));
  function tooltip({titulo,periodo,valor,unidad='',definicion,descripcion,interpretacion,fuente}) {
    const fila = (etiqueta,valor) => valor == null || valor === '' ? '' : `<p><b>${etiqueta}:</b> ${html(valor)}</p>`;
    return `<div class="tooltip-bec" role="note"><span class="tooltip-bec__tag">Dato clave</span><strong class="tooltip-bec__title">${html(titulo)}</strong>${fila('Periodo',periodo)}${fila('Valor',unidad ? `${html(valor)} ${html(unidad)}` : valor)}${fila('Definición formal',definicion)}${fila('Descripción',descripcion)}${fila('Interpretación',interpretacion)}${fila('Fuente',fuente)}</div>`;
  }
  const fmt = (v,d=1) => v==null ? '—' : Number(v).toLocaleString('es-CO',{minimumFractionDigits:d,maximumFractionDigits:d});
  const animacion = () => media.matches ? {animation:false} : {animation:true,
    animationDuration:1000,animationEasing:'cubicOut',animationDelay:i=>Math.min(i,30)*35,
    animationDurationUpdate:700,animationEasingUpdate:'cubicInOut'};
  function cuenta(el,fin,formato=v=>fmt(v,0),dur=900) {
    if (!el) return;
    const previo=running.get(el);if(previo)cancelAnimationFrame(previo);
    const ini=Number(el.dataset.actual ?? el.dataset.v ?? 0);el.dataset.v=fin;
    if(media.matches || ini===fin){el.textContent=formato(fin);el.dataset.actual=fin;return;}
    const inicio=performance.now();
    const paso=t=>{const k=Math.min(1,(t-inicio)/dur),v=ini+(fin-ini)*(1-(1-k)**3);
      el.textContent=formato(v);el.dataset.actual=v;
      if(k<1)running.set(el,requestAnimationFrame(paso));else running.delete(el);};
    running.set(el,requestAnimationFrame(paso));
  }
  function actualizarClave(el,texto){
    if(!el)return;el.textContent=texto;
    el.classList.remove('nuevo');void el.offsetWidth;
    if(!media.matches)el.classList.add('nuevo');
  }
  function puntos(el,total=12,activos=1){
    el.replaceChildren();for(let i=0;i<total;i++){
      const p=document.createElement('i');if(i<activos)p.className='on';
      p.style.transitionDelay=media.matches?'0ms':`${i*90}ms`;el.append(p);
    }
    el.classList.remove('vivo');requestAnimationFrame(()=>requestAnimationFrame(()=>el.classList.add('vivo')));
  }
  function grafico(el,opciones){
    if(typeof el==='string')el=document.getElementById(el);
    if(!window.echarts){el.textContent='Motor de gráficos no disponible.';return null;}
    let c=charts.get(el);if(!c){c=echarts.init(el,null,{renderer:'canvas'});charts.set(el,c);}
    c.setOption({textStyle:{fontFamily:FONT},color:[C.brand,C.acento,C.t1,C.neg,C.serie2,C.t2,C.t3],
      ...animacion(),...opciones,...(media.matches?{animation:false}:{})},true);
    return c;
  }
  function init(){
    const panels=[...document.querySelectorAll('section.panel')];
    if('IntersectionObserver' in window && !media.matches){
      const io=new IntersectionObserver(es=>es.forEach(e=>{
        if(e.isIntersecting){e.target.classList.add('visto');io.unobserve(e.target);
          e.target.dispatchEvent(new CustomEvent('bec:visible'));}
      }),{threshold:0});
      panels.forEach(p=>{p.classList.add('revela');io.observe(p);});
    }
    const links=[...document.querySelectorAll('.indice a[href^="#"]')],vis={};
    if('IntersectionObserver' in window){
      const nav=new IntersectionObserver(es=>{es.forEach(e=>vis[e.target.id]=e.intersectionRatio);
        const id=Object.keys(vis).filter(k=>vis[k]>0).sort((a,b)=>vis[b]-vis[a])[0];
        links.forEach(a=>{const active=a.hash==='#'+id;a.classList.toggle('activo',active);
          if(active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});
      },{threshold:[0,.1,.25,.5,.75,1]});
      links.forEach(a=>{const p=document.getElementById(a.hash.slice(1));if(p)nav.observe(p);});
    }
    const scene=document.querySelector('.paisaje');
    if(scene){const mq=matchMedia('(max-width:760px)');
      const crop=()=>scene.setAttribute('viewBox',mq.matches?'560 40 760 200':'0 0 1440 240');crop();mq.addEventListener('change',crop);
      let queued=false;addEventListener('scroll',()=>{
        if(queued||media.matches)return;queued=true;requestAnimationFrame(()=>{
          const y=Math.min(scrollY,400);scene.querySelectorAll('.capa').forEach(c=>c.style.transform=`translateY(${(y*Number(c.dataset.par)).toFixed(1)}px)`);queued=false;
        });
      },{passive:true});
    }
    let resize;addEventListener('resize',()=>{clearTimeout(resize);resize=setTimeout(()=>charts.forEach(c=>c.resize()),150);});
  }
  media.addEventListener('change',()=>{
    document.querySelectorAll('.revela').forEach(p=>p.classList.add('visto'));
    charts.forEach(c=>c.setOption(animacion()));
    if(media.matches){document.querySelectorAll('.paisaje .capa').forEach(p=>p.style.transform='none');
      document.querySelectorAll('[data-v]').forEach(el=>cuenta(el,Number(el.dataset.v)));}
  });
  window.BEC=Object.freeze({C,FONT,fmt,animacion,tooltip,cuenta,actualizarClave,puntos,grafico,init});
})();
