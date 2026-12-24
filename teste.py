import json,urllib.request as U,re
from playwright.sync_api import sync_playwright
S='https://caiocardozo-br.github.io/super-recai-world/'
K=re.search(r'apiKey: "([^"]+)"',U.urlopen(S+'config.js').read().decode()).group(1)
def req(m,u,d=None):
    r=U.Request(u,method=m,data=json.dumps(d).encode() if d is not None else None,headers={'Content-Type':'application/json','Referer':S})
    try: x=U.urlopen(r); return x.status,json.loads(x.read() or b'{}')
    except U.HTTPError as e: return e.code,json.loads(e.read() or b'{}')
    except Exception as e: return 0,{'erro':str(e)[:200]}
import urllib.error; U.HTTPError=urllib.error.HTTPError
c,j=req('GET','https://www.googleapis.com/identitytoolkit/v3/relyingparty/getProjectConfig?key='+K)
print('DOMINIO LIBERADO:',c,'caiocardozo-br.github.io' in j.get('authorizedDomains',[]),j.get('error',{}).get('message',''))
c,j=req('POST','https://identitytoolkit.googleapis.com/v1/accounts:createAuthUri?key='+K,{'providerId':'google.com','continueUri':S})
print('LOGIN GOOGLE ATIVO:',c,'authUri' in j,j.get('error',{}).get('message',''))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg=b.new_page(viewport={'width':394,'height':780},device_scale_factor=2); errs=[]; ruins=[]
    pg.on('pageerror',lambda e:errs.append(str(e)[:200])); pg.on('response',lambda r: r.status>=400 and ruins.append((r.status,r.url[:120])))
    r=pg.goto(S); print('SITE:',r.status,pg.title()); pg.wait_for_timeout(2500); pg.screenshot(path='1-inicio.png')
    pg.evaluate("document.querySelector('#title').click()")
    for _ in range(90):
        pg.wait_for_timeout(200)
        if pg.evaluate("(()=>{const a=document.querySelector('.ivid .skip');if(a){a.click();return 1}return 0})()"): break
    pg.wait_for_timeout(12000)
    print('NOTAS:',pg.evaluate("document.querySelector('#notes').innerText").replace('\n',' '))
    print('CASTELOS:',pg.locator('.castle').count(),'| EDITAR VISIVEL:',pg.locator('#editBtn').is_visible())
    pg.screenshot(path='2-mapa.png',full_page=True)
    print('BANCO:',json.dumps(pg.evaluate("""async()=>{const d=await claude.use('db');const o={};
      for(const c of ['lists','texts','checks','fitas']) o[c]=await new Promise(k=>{const t=setTimeout(()=>k('sem resposta'),9000);d.collection(c).onSnapshot(s=>{clearTimeout(t);k('leu '+s.docs.length)},e=>{clearTimeout(t);k('ERRO '+(e.code||e))})});
      const w=async(p,v)=>{try{return await Promise.race([d.doc(p).set(v).then(()=>'SALVOU'),new Promise(k=>setTimeout(()=>k('sem resposta'),9000))])}catch(e){return 'negado: '+(e.message||e.code)}};
      o.gravar_missao=await w('checks/zz_teste',{m:'m12',item:'zz',done:false});o.gravar_texto=await w('texts/zz_teste',{nome:'x'});o.gravar_lista=await w('lists/zz_teste',{items:[]});
      const g=async p=>{try{await d.doc(p).get();return 'ABRIU'}catch(e){return 'negado'}};o.acesso_dono=await g('acesso/dono');o.acesso_dupla=await g('acesso/dupla');return o}"""),ensure_ascii=False))
    B='https://firestore.googleapis.com/v1/projects/super-recai-world/databases/(default)/documents/'
    for d in ('checks/zz_teste','texts/zz_teste','lists/zz_teste'):
        c,j=req('GET',B+d+'?key='+K); print('RESTO DE TESTE',d,c)
        if c==200: print('  apagar:',req('DELETE',B+d+'?key='+K)[0])
    pg.evaluate("document.querySelector('.castle[data-i=\"0\"]').click()"); pg.wait_for_timeout(1200)
    print('MISSOES JANEIRO:',pg.locator('.item').count()); pg.evaluate("document.querySelector('.item').click()"); pg.wait_for_timeout(700)
    print('MARCADAS AO TOCAR:',pg.locator('.item.on').count()); pg.screenshot(path='3-castelo.png')
    print('ERROS JS:',errs,'| ARQUIVOS COM ERRO:',ruins); b.close()
