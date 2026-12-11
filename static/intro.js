(()=>{
  const layer=document.getElementById('intro'), skip=document.getElementById('skipIntro');
  const reduce=matchMedia('(prefers-reduced-motion: reduce)');
  let timer, previous;
  const enabled=()=>{try{return localStorage.getItem('navi.intro')!=='off'}catch{return true}};
  const setEnabled=v=>{try{localStorage.setItem('navi.intro',v?'on':'off')}catch{}};
  const close=()=>{clearTimeout(timer);layer.classList.remove('playing');layer.hidden=true;document.body.classList.remove('intro-open');document.querySelectorAll('body > aside,body > main').forEach(el=>el.inert=false);if(previous&&previous.isConnected)previous.focus({preventScroll:true})};
  const play=()=>{clearTimeout(timer);previous=document.activeElement;layer.hidden=false;document.body.classList.add('intro-open');document.querySelectorAll('body > aside,body > main').forEach(el=>el.inert=true);layer.classList.remove('playing');void layer.offsetWidth;layer.classList.add('playing');skip.focus({preventScroll:true});timer=setTimeout(close,reduce.matches?1500:4800)};
  skip.onclick=close; document.addEventListener('keydown',e=>{if(!layer.hidden&&e.key==='Escape')close()});
  window.NaviIntro={play,enabled,setEnabled};
  if(enabled()&&!reduce.matches)play();
})();
