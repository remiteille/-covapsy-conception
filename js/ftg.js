// Port JavaScript de ia/ftg.py (Follow The Gap avec gonflement des obstacles). Memes formules, memes constantes.
(function(){
  var NB=57, TH=[], MAX_STEER=20*Math.PI/180, V_MIN=0.3, V_MAX=4.5, WHEELBASE=0.257, HALF_W=0.0975;
  for(var k=0;k<NB;k++) TH.push((-140+5*k)*Math.PI/180);
  function clip(x,a,b){return Math.max(a,Math.min(b,x))}
  function ftg(scan,P){
    var r=HALF_W+P.marge, alpha=[], free=[], i, j;
    for(i=0;i<NB;i++) alpha.push(Math.asin(clip(r/Math.max(scan[i],1e-3),0,1)));
    for(j=0;j<NB;j++){ var m=Infinity;
      for(i=0;i<NB;i++) if(Math.abs(TH[j]-TH[i])<=alpha[i]) m=Math.min(m,scan[i]);
      free.push(Math.min(m,scan[j])); }
    var score=[], best=-1, bs=-Infinity, lim=100*Math.PI/180;
    for(j=0;j<NB;j++){ var s=(Math.abs(TH[j])<=lim)?Math.min(free[j],P.d_cap)-P.pref_droit*Math.abs(TH[j]):-Infinity; score.push(s); if(s>bs){bs=s;best=j} }
    var target=TH[best], steer0=P.k_dir*target;
    var dl=Infinity, dr=Infinity;
    for(j=0;j<NB;j++){ var t=TH[j]; if(t>=20*Math.PI/180&&t<=110*Math.PI/180) dl=Math.min(dl,scan[j]); if(t>=-110*Math.PI/180&&t<=-20*Math.PI/180) dr=Math.min(dr,scan[j]); }
    var rep=P.k_mur*(Math.max(P.mur_dist-dr,0)-Math.max(P.mur_dist-dl,0))/0.1;
    var steer=clip(steer0+rep,-MAX_STEER,MAX_STEER);
    var dfront=free[best], straight=Infinity;
    for(j=0;j<NB;j++) if(Math.abs(TH[j])<=10*Math.PI/180) straight=Math.min(straight,free[j]);
    var dstop=Math.min(dfront,Math.max(straight,0.5));
    var vbrake=Math.sqrt(2*P.a_frein*Math.max(dstop-P.marge_arret,0));
    var vturn=Math.sqrt(P.a_lat*WHEELBASE/Math.max(Math.tan(Math.abs(steer)),1e-3));
    var v=clip(P.v_gain*Math.min(vbrake,vturn),V_MIN,V_MAX);
    return {alpha:alpha,free:free,score:score,best:best,target:target,steer0:steer0,dl:dl,dr:dr,rep:rep,steer:steer,dfront:dfront,straight:straight,dstop:dstop,vbrake:vbrake,vturn:vturn,v:v,r:r};
  }
  window.FTG={ftg:ftg,TH:TH,NB:NB,MAX_STEER:MAX_STEER,V_MIN:V_MIN,V_MAX:V_MAX,HALF_W:HALF_W};
})();
