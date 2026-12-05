(() => {
  "use strict";
  const dismissIntro=()=>document.documentElement.classList.remove("intro-active");
  addEventListener("scroll",()=>{if(scrollY>60)dismissIntro()},{passive:true,once:true});
  document.addEventListener("click",dismissIntro,{once:true});
  setTimeout(dismissIntro,2700);
  const reduce=matchMedia("(prefers-reduced-motion: reduce)");
  const header=document.querySelector(".header"), hero=document.querySelector(".hero");
  const sections=[...document.querySelectorAll("main > section")];
  const dark=new Set(["hero","manifesto","showreel","flexible","method-film"]);
  const videos=[...document.querySelectorAll(".motion-video")];
  const paused=new WeakSet();
  let ticking=false;
  function update(){
    ticking=false;
    const y=window.scrollY;
    const active=sections.find(s=>{const r=s.getBoundingClientRect();return r.top<=80&&r.bottom>80});
    const isDark=active&&[...dark].some(c=>active.classList.contains(c));
    header.classList.toggle("is-dark",y>120&&isDark);
    header.classList.toggle("is-light",y>120&&!isDark);
    if(!reduce.matches){
      const reel=document.querySelector(".showreel-stage");
      if(reel){const r=reel.parentElement.getBoundingClientRect(),p=Math.max(0,Math.min(1,(innerHeight-r.top)/(innerHeight*.9)));reel.style.transform="scale("+(.84+.16*p).toFixed(4)+")";}
    }
  }
  function queue(){if(!ticking){ticking=true;requestAnimationFrame(update)}}
  addEventListener("scroll",queue,{passive:true});addEventListener("resize",queue);update();
  const observer=new IntersectionObserver(entries=>{
    for(const e of entries){if(e.isIntersecting){e.target.classList.add("has-reveal");observer.unobserve(e.target);}}
  },{threshold:.12});
  if(!reduce.matches){
    document.querySelectorAll("[data-reveal],.section-head,.category-card,.industry-grid article,.steps article").forEach((el,i)=>{el.style.setProperty("--delay",String((i%4)*65)+"ms");observer.observe(el)});
  }
  const player=new IntersectionObserver(entries=>{
    for(const e of entries){const v=e.target;
      if(e.isIntersecting&&!reduce.matches&&!paused.has(v)){v.play().catch(()=>{});}
      else v.pause();
    }
  },{threshold:.25});
  videos.forEach(v=>{
    v.muted=true; if(reduce.matches)v.pause();player.observe(v);
    const btn=v.closest(".hero,.showreel-stage")?.querySelector(".video-toggle");
    if(btn)btn.addEventListener("click",()=>{
      if(v.paused){paused.delete(v);v.closest(".hero")?.classList.remove("motion-paused");v.play().catch(()=>{});btn.textContent="Ⅱ";btn.setAttribute("aria-label","Pozastavit animaci");}
      else{paused.add(v);v.closest(".hero")?.classList.add("motion-paused");v.pause();btn.textContent="▶";btn.setAttribute("aria-label","Přehrát animaci");}
    });
  });
  const gp=document.getElementById("gallery-pause");
  if(gp)gp.addEventListener("click",()=>{const stop=gp.getAttribute("aria-pressed")!=="true";gp.setAttribute("aria-pressed",String(stop));gp.textContent=stop?"Přehrát produktové animace ▶":"Pozastavit produktové animace Ⅱ";videos.filter(v=>v.classList.contains("tile-motion")).forEach(v=>{if(stop){paused.add(v);v.pause()}else{paused.delete(v);const r=v.getBoundingClientRect();if(r.top<innerHeight&&r.bottom>0&&!reduce.matches)v.play().catch(()=>{})}})});
  reduce.addEventListener("change",()=>{if(reduce.matches)videos.forEach(v=>v.pause());else videos.filter(v=>!paused.has(v)&&v.getBoundingClientRect().top<innerHeight&&v.getBoundingClientRect().bottom>0).forEach(v=>v.play().catch(()=>{}));});
})();