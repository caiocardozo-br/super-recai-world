import json
from playwright.sync_api import sync_playwright
S='https://caiocardozo-br.github.io/super-recai-world/'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for nome,vp in (('cel',{'width':394,'height':780}),('deitado',{'width':844,'height':390})):
        pg=b.new_page(viewport=vp); errs=[]; ruins=[]; ext=set()
        pg.on('pageerror',lambda e:errs.append(str(e)[:200])); pg.on('console',lambda m:m.type=='error' and errs.append(m.text[:160])); pg.on('response',lambda r:(r.status>=400 and ruins.append((r.status,r.url[:120])),ext.add(r.url.split('/')[2])))
        r=pg.goto(S); print(nome,'SITE:',r.status,pg.title()); pg.wait_for_timeout(2500); pg.evaluate("document.querySelector('#title').click()")
        for _ in range(90):
            pg.wait_for_timeout(200)
            if pg.locator('.ivid .skip').count(): break
        pg.wait_for_timeout(12000); v=pg.evaluate("(()=>{const v=document.querySelector('.ivid video');return v&&[v.videoWidth,v.videoHeight,+v.duration.toFixed(1),+v.currentTime.toFixed(1),v.error&&v.error.code]})()"); print('VIDEO:',v); pg.screenshot(path=nome+'-video.png')
        pg.evaluate("document.querySelector('.ivid .skip')&&document.querySelector('.ivid .skip').click()"); pg.wait_for_timeout(9000)
        print('NOTAS:',pg.locator('#notes').inner_text().replace('\n',' ')); print('FONTES:',pg.evaluate("[document.fonts.check(\"12px 'Press Start 2P'\"),document.fonts.check('900 12px Nunito')]"),sorted(ext)); pg.screenshot(path=nome+'-mapa.png')
        if nome=='cel': print('BANCO:',json.dumps(pg.evaluate("""async()=>{const d=await claude.use('db');const o={};for(const c of ['lists','texts','checks']) o[c]=await new Promise(k=>{const t=setTimeout(()=>k('sem resposta'),9000);d.collection(c).onSnapshot(s=>{clearTimeout(t);k(s.docs.map(x=>[x.id,c=='lists'?x.data().items.map(y=>y.text):x.data()]))},e=>{clearTimeout(t);k('ERRO')})});
          const w=async(p,v)=>{try{return await Promise.race([d.doc(p).set(v).then(()=>'SALVOU'),new Promise(k=>setTimeout(()=>k('sem resposta'),9000))])}catch(e){return 'negado'}};o.gravar=[await w('checks/zz_teste',{m:'m12',item:'zz',done:false}),await w('texts/zz_teste',{nome:'x'}),await w('lists/zz_teste',{items:[]})];return o}"""),ensure_ascii=False))
        pg.evaluate("document.querySelector('.castle[data-i=\"0\"]').click()"); pg.wait_for_timeout(1200); print('JANEIRO ABRE:',pg.locator('.item').count()); pg.screenshot(path=nome+'-janeiro.png'); pg.evaluate("document.querySelector('.cst .x').click()")
        pg.evaluate("document.querySelector('.castle[data-i=\"1\"]').click()"); pg.wait_for_timeout(500); print('FEVEREIRO:',pg.locator('#toast').inner_text(),'| ERROS',errs,ruins)
    b.close()
