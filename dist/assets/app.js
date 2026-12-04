(function(){
"use strict";
var d=document,w=window,b=d.body;
function $(s,c){return (c||d).querySelector(s)}
function $$(s,c){return Array.prototype.slice.call((c||d).querySelectorAll(s))}
function conv(){try{if(typeof w.gtag_report_conversion==="function")w.gtag_report_conversion()}catch(e){}}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}

/* мобильное меню */
var mm=$("#mm"),burger=$(".burger"),lastFocus=null;
function openMenu(){lastFocus=d.activeElement;mm.classList.add("on");b.classList.add("lock");burger.setAttribute("aria-expanded","true");var x=$(".mm-x");x&&x.focus()}
function closeMenu(){if(!mm.classList.contains("on"))return;mm.classList.remove("on");b.classList.remove("lock");burger.setAttribute("aria-expanded","false");lastFocus&&lastFocus.focus&&lastFocus.focus()}
if(mm&&burger){
  burger.addEventListener("click",openMenu);
  $(".mm-x").addEventListener("click",closeMenu);
  $$("a",mm).forEach(function(a){a.addEventListener("click",closeMenu)});
  mm.addEventListener("click",function(e){if(e.target===mm)closeMenu()});
}

/* выпадающие меню ПК */
$$(".nav>li>button").forEach(function(btn){
  btn.addEventListener("click",function(e){
    e.stopPropagation();var li=btn.parentNode,on=!li.classList.contains("open");
    $$(".nav>li.open").forEach(function(x){x.classList.remove("open");$("button",x).setAttribute("aria-expanded","false")});
    if(on){li.classList.add("open");btn.setAttribute("aria-expanded","true")}
  });
});
d.addEventListener("click",function(e){if(!e.target.closest||!e.target.closest(".nav")){$$(".nav>li.open").forEach(function(x){x.classList.remove("open");$("button",x).setAttribute("aria-expanded","false")})}});
d.addEventListener("keydown",function(e){if(e.key==="Escape"){closeMenu();closeChat();if(md)md.hidden=true;$$(".nav>li.open").forEach(function(x){x.classList.remove("open")})}});

/* назад и наверх */
var back=$(".fb.back"),top=$(".fb.top");
if(back){back.addEventListener("click",function(){
  var same=false;try{same=d.referrer&&new URL(d.referrer).host===location.host}catch(e){}
  if(same&&history.length>1){history.back()}else{location.href="/"}
})}
if(top){
  var tick=false;
  w.addEventListener("scroll",function(){if(tick)return;tick=true;requestAnimationFrame(function(){top.hidden=w.scrollY<600;tick=false})},{passive:true});
  top.addEventListener("click",function(){w.scrollTo({top:0,behavior:"smooth"})});
}

/* WhatsApp из данных страницы */
var waNum=(function(){var a=$('a[href^="https://wa.me/"]');if(!a)return"";var m=a.getAttribute("href").match(/wa\.me\/(\d+)/);return m?m[1]:""})();
var telHref=(function(){var a=$('a[href^="tel:"]');return a?a.getAttribute("href"):""})();
function waUrl(t){return"https://wa.me/"+waNum+"?text="+encodeURIComponent(t)}

/* форма заявки */
$$("form#lead").forEach(function(f){
  f.addEventListener("submit",function(e){
    e.preventDefault();
    var g=function(n){var el=f.elements[n];return el?String(el.value||"").trim():""};
    var ph=g("phone"),err=$(".err",f);
    if(ph.replace(/\D/g,"").length<10){err.textContent="Укажите телефон: не меньше 10 цифр";f.elements.phone.focus();return}
    err.textContent="";
    var t="Заявка с сайта manipuliator.kz";
    if(g("svc"))t+="\nЧто везём: "+g("svc");
    if(g("dist"))t+="\nРайон: "+g("dist");
    if(g("desc"))t+="\nОписание: "+g("desc");
    if(g("name"))t+="\nИмя: "+g("name");
    t+="\nТелефон: "+ph;
    conv();
    w.open(waUrl(t),"_blank","noopener");
  });
});

/* ИИ-консультант */
var cw=null,kb=null,hist=[],chatBtn=$(".fb.chat");
function stem(x){return x.length>5?x.slice(0,5):x}
function words(s){return String(s).toLowerCase().replace(/ё/g,"е").replace(/[^a-zа-я0-9\s]/g," ").split(/\s+/).filter(function(x){return x.length>2}).map(stem)}
var STOP=["как","что","для","это","нужн","можн","есть","ваш","сколь","какой","какая","какие","или","мне","нам","есть","здрав","добры"];
function local(q){
  if(!kb)return{a:"Напишите задачу в WhatsApp или позвоните — подберём манипулятор и назовём цену."};
  var qs=words(q).filter(function(x){return STOP.indexOf(x)<0});
  var price=/цен|стои|сколько|прайс|тариф/i.test(q);
  if(price){for(var i=0;i<kb.items.length;i++){if(kb.items[i].u==="/ceny/"&&kb.items[i].n==="Цены")return kb.items[i]}}
  var best=null,bs=0;
  kb.items.forEach(function(it){
    var ks=words(it.k),s=0;
    qs.forEach(function(x){if(ks.indexOf(x)>=0)s+=1});
    if(s>bs){bs=s;best=it}
  });
  if(best&&bs>0)return best;
  return{a:"Лучше уточнить у оператора: опишите груз, вес, откуда и куда — подберём манипулятор и назовём цену."};
}
function summary(){var u=hist.filter(function(m){return m.role==="user"}).map(function(m){return m.content});return "Здравствуйте! Вопрос с сайта manipuliator.kz: "+u.slice(-3).join("; ")}
function addMsg(text,who,it){
  var m=d.createElement("div");m.className="msg "+who;m.innerHTML=esc(text);
  if(who==="b"&&it!==false){
    var a=d.createElement("div");a.className="acts";
    var msg=(it&&it.m)?it.m:summary();
    a.innerHTML=(it&&it.u?'<a class="o" href="'+esc(it.u)+'">Подробнее</a>':"")+'<a class="wa" href="'+esc(waUrl(msg))+'" target="_blank" rel="noopener">В WhatsApp</a>'+(telHref?'<a class="o tel" href="'+esc(telHref)+'">Позвонить</a>':"");
    $$("a.wa,a.tel",a).forEach(function(x){x.addEventListener("click",conv)});
    m.appendChild(a);
  }
  var box=$(".cw-m",cw);box.appendChild(m);box.scrollTop=box.scrollHeight;
}
function ask(q){
  q=q.trim();if(!q)return;
  addMsg(q,"u");hist.push({role:"user",content:q});
  var it=local(q);
  fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({messages:hist.slice(-10)})})
  .then(function(r){if(!r.ok)throw 0;return r.json()})
  .then(function(j){if(!j||!j.reply)throw 0;hist.push({role:"assistant",content:j.reply});addMsg(j.reply,"b",it&&it.u?it:{m:summary()})})
  .catch(function(){hist.push({role:"assistant",content:it.a});addMsg(it.a,"b",it)});
}
function buildChat(){
  cw=d.createElement("div");cw.className="cw";cw.setAttribute("role","dialog");cw.setAttribute("aria-label","ИИ-консультант");
  cw.innerHTML='<div class="cw-h"><div><b>ИИ-консультант</b><small>Подберёт манипулятор под груз</small></div><button class="ico cw-x" type="button" aria-label="Закрыть чат"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></button></div>'+
  '<div class="cw-m" aria-live="polite"></div><div class="cw-q"><button type="button">Контейнер</button><button type="button">Бытовка</button><button type="button">ЖБИ</button><button type="button">Сколько стоит?</button></div>'+
  '<form class="cw-f"><input name="q" placeholder="Напишите вопрос" aria-label="Ваш вопрос" autocomplete="off"><button type="submit" aria-label="Отправить"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 2 11 13M22 2l-7 20-4-9-9-4 20-7z"/></svg></button></form>';
  b.appendChild(cw);
  $(".cw-x",cw).addEventListener("click",closeChat);
  $$(".cw-q button",cw).forEach(function(x){x.addEventListener("click",function(){ask(x.textContent)})});
  $(".cw-f",cw).addEventListener("submit",function(e){e.preventDefault();var i=this.elements.q;ask(i.value);i.value=""});
  addMsg("Здравствуйте! Я ИИ-консультант Manipuliator.kz. Подскажу, какой манипулятор нужен под ваш груз. Что нужно перевезти или поднять?","b",false);
  fetch("/kb.json").then(function(r){return r.json()}).then(function(j){kb=j}).catch(function(){});
}
function openChat(){if(!cw)buildChat();cw.hidden=false;if(chatBtn)chatBtn.hidden=true;setTimeout(function(){var i=$(".cw-f input",cw);i&&w.innerWidth>=600&&i.focus()},50)}
function closeChat(){if(cw&&!cw.hidden){cw.hidden=true;if(chatBtn){chatBtn.hidden=false;chatBtn.focus()}}}
if(chatBtn)chatBtn.addEventListener("click",openChat);

/* приложение: установка на телефон */
var instEvt=null,md=null;
var standalone=function(){return(w.matchMedia&&w.matchMedia("(display-mode: standalone)").matches)||navigator.standalone===true};
var isIOS=/iphone|ipad|ipod/i.test(navigator.userAgent)||(navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1);
function syncInst(){var on=!standalone();$$("[data-install],[data-install-box]").forEach(function(x){x.hidden=!on});$$("[data-installed]").forEach(function(x){x.hidden=on})}
function modal(title,html){
  if(!md){md=d.createElement("div");md.className="md";md.setAttribute("role","dialog");md.setAttribute("aria-modal","true");
    md.innerHTML='<div class="md-c"><h2></h2><div class="md-t"></div><button class="btn btn-y" type="button">Понятно</button></div>';b.appendChild(md);
    $(".btn",md).addEventListener("click",function(){md.hidden=true});md.addEventListener("click",function(e){if(e.target===md)md.hidden=true})}
  $("h2",md).textContent=title;$(".md-t",md).innerHTML=html;md.hidden=false;$(".btn",md).focus();
}
function install(){
  if(instEvt){var e=instEvt;instEvt=null;e.prompt();e.userChoice.then(syncInst,syncInst);return}
  if(isIOS){modal("Установить на iPhone","<p>Откройте сайт в Safari, нажмите кнопку «Поделиться» (квадрат со стрелкой вверх) внизу экрана и выберите «На экран Домой».</p><p>На экране появится иконка Manipuliator.kz — приложение будет открываться как обычное.</p>")}
  else{modal("Установить приложение","<p>Android: в Chrome нажмите меню (три точки справа вверху) и выберите «Установить приложение» или «Добавить на главный экран».</p><p>Компьютер: в Chrome или Edge нажмите значок установки справа в адресной строке.</p>")}
}
w.addEventListener("beforeinstallprompt",function(e){e.preventDefault();instEvt=e;syncInst()});
w.addEventListener("appinstalled",function(){instEvt=null;syncInst()});
$$("[data-install]").forEach(function(x){x.addEventListener("click",function(){closeMenu();install()})});
syncInst();
if("serviceWorker" in navigator&&location.protocol==="https:"||location.hostname==="localhost"){w.addEventListener("load",function(){navigator.serviceWorker&&navigator.serviceWorker.register("/sw.js").catch(function(){})})}
})();
