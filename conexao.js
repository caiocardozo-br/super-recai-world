/* Liga o jogo ao Firebase. Três níveis, decididos pelo banco (firestore.rules):
   dono = muda tudo | dupla = marca missões | resto = só olha. Nenhum e-mail fica neste site. */
(function(){
  var C = window.FB_CONFIG, F = window.FB; if(!C || !F) return;
  var app = F.initializeApp(C), auth = F.getAuth(app), fs = F.initializeFirestore(app, {experimentalAutoDetectLongPolling:true});
  auth.languageCode = 'pt-BR';
  var pronto = new Promise(function(ok){ var fim = F.onAuthStateChanged(auth, function(u){ fim(); ok(u); }, function(){ ok(null); }); });
  function aviso(x){ if(window.CONTA && window.CONTA.aviso) window.CONTA.aviso(x); }
  /* só "permissão negada" quer dizer que a conta não é da dupla; qualquer outra falha é conexão: avisa e tenta de novo */
  function pode(nivel){ return pronto.then(function(u){
    if(!u) return false;
    function tenta(){ return F.getDocFromServer(F.doc(fs,'acesso/'+nivel)).then(function(){ aviso(false); return true; }, function(e){
      if(/permission-denied/.test(e && e.code || '')){ aviso(false); return false; }
      aviso(true); return new Promise(function(ok){ setTimeout(ok, 3000); }).then(tenta);
    }); }
    return tenta();
  }); }
  var dono, dupla;
  var user = {
    isOwner:function(){ return dono || (dono = pode('dono')); },
    canEdit:function(){ return dupla || (dupla = pode('dupla')); },
    id:function(){ return pronto.then(function(u){ return u ? u.uid : null; }); }
  };
  function erro(e){ var c = e && e.code || ''; throw {code: /permission-denied/.test(c) ? 'invalid_argument' : 'unavailable', message: String(e && e.message || e)}; }
  var db = {
    doc:function(p){ var r = F.doc(fs, p); return {
      set:function(d){ return F.setDoc(r, d).catch(erro); },
      get:function(){ return F.getDoc(r).then(function(s){ return {id:s.id, exists:s.exists(), data:function(){ return s.data(); }}; }, erro); } }; },
    collection:function(p){ return {onSnapshot:function(ok, ruim){ return F.onSnapshot(F.collection(fs, p), function(s){ if(s.metadata && s.metadata.fromCache && !s.docs.length) return; ok(s); }, ruim || function(){}); }}; }
  };
  window.claude = {use:function(n){ return Promise.resolve(n==='user' ? user : n==='db' ? db : null); }};
  window.CONTA = {
    atual:function(){ return pronto; },
    entrar:function(){ return F.signInWithPopup(auth, new F.GoogleAuthProvider()).then(function(){ location.reload(); }); },
    sair:function(){ return F.signOut(auth).then(function(){ location.reload(); }); }
  };
})();
