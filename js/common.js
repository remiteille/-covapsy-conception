// bandeau de navigation commun et utilitaires (aucune dependance)
(function(){
  var pages=[["index.html","Sommaire"],["circuits.html","Circuits"],["cahier-des-charges.html","Cahier des charges"],["risques.html","Risques"],["lidar.html","Lidar"],["follow-the-gap.html","Follow The Gap"],["reseau.html","Réseau"],["slam.html","SLAM"],["medias.html","Médias"],["glossaire.html","Glossaire"]];
  var cur=location.pathname.split("/").pop()||"index.html";
  var h=document.createElement("header");h.className="bandeau";
  var n=document.createElement("nav");n.setAttribute("aria-label","Pages du site");
  pages.forEach(function(p){var a=document.createElement("a");a.href=p[0];a.textContent=p[1];if(p[0]===cur)a.setAttribute("aria-current","page");n.appendChild(a)});
  h.appendChild(n);document.body.insertBefore(h,document.body.firstChild);
  var f=document.createElement("footer");f.innerHTML="Rémi Teillerie, BUT GEII parcours AII, 2026. Dossier de conception, véhicule autonome (Rencontres de robotique GEII, épreuve BUT3).";
  document.body.appendChild(f);
})();
window.$=function(s,r){return (r||document).querySelector(s)};
window.NS="http://www.w3.org/2000/svg";
window.el=function(tag,attrs,parent){var e=document.createElementNS(NS,tag);for(var k in attrs)e.setAttribute(k,attrs[k]);if(parent)parent.appendChild(e);return e};
window.reduit=window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches;
// formatage a la francaise
window.fr=function(x,d){return Number(x).toFixed(d===undefined?2:d).replace(".",",")};

// infobulles : la premiere occurrence de chaque mot du glossaire est expliquee (survol, focus clavier)
window.addEventListener("load",function(){
  if(!window.GLOSS)return;
  var skip="script,style,svg,button,select,option,h1,h2,h3,summary,a,code,.ac,.src,.g,textarea,label,th,header,footer,canvas,#galerie figcaption strong";
  var vus={};var racine=document.querySelector("main");if(!racine)return;
  var noeuds=[],w=document.createTreeWalker(racine,NodeFilter.SHOW_TEXT,null);
  while(w.nextNode()){var n=w.currentNode;if(n.nodeValue.trim().length>2&&!(n.parentElement.closest(skip)))noeuds.push(n)}
  function esc(x){return x.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")}
  GLOSS.forEach(function(g){
    var alts=g[2].slice().sort(function(a,b){return b.length-a.length}).map(esc).join("|");
    var re=new RegExp("(^|[^A-Za-zÀ-ÿ0-9-])("+alts+")(?![A-Za-zÀ-ÿ0-9-])");
    for(var i=0;i<noeuds.length;i++){
      var n=noeuds[i];if(!n.parentNode||vus[g[0]])break;
      var m=re.exec(n.nodeValue);if(!m)continue;
      var start=m.index+m[1].length,mot=m[2];
      var apres=n.splitText(start);var reste=apres.splitText(mot.length);
      var sp=document.createElement("span");sp.className="g";sp.tabIndex=0;sp.setAttribute("data-def",g[1]);sp.setAttribute("title",g[1]);sp.textContent=mot;
      apres.parentNode.replaceChild(sp,apres);
      noeuds[i]=reste;vus[g[0]]=1;break;
    }
  });
});
