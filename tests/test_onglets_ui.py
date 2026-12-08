"""Onglets Données, Exercices, Déboguer dans un vrai navigateur (ignoré si Playwright est absent)."""
import os,sys,tempfile,threading,json
try:
    import playwright
except ImportError:
    print("Playwright absent : test ignoré"); raise SystemExit(0)
os.environ["MINILAB_DATA"]=tempfile.mkdtemp()
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
os.environ["MINILAB_SANS_FENETRE"] = "1"
from minilab.serveur import make_server
srv,url=make_server([]); threading.Thread(target=srv.serve_forever,daemon=True).start()
from playwright.sync_api import sync_playwright
work=tempfile.mkdtemp(); open(work+"/notes.csv","w").write("nom,age,note\nAna,20,15.5\nLuc,22,12\n")
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":1300,"height":800}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(2500)
    def ev(js): return pg.evaluate(js)
    # --- Données
    ev("()=>{document.querySelector('[data-tab=donnees]').click()}")
    ev(f"()=>{{chdir({json.dumps(work)})}}"); pg.wait_for_timeout(500)
    ev("setTimeout(()=>importData(),0)"); pg.wait_for_timeout(800)
    pg.fill("#dlg input[placeholder*='chemin']", work+"/notes.csv") if False else None
    ev(f"()=>{{const i=document.querySelectorAll('#dlg input')[1]; i.value='notes.csv'; i.dispatchEvent(new KeyboardEvent('keydown',{{key:'Enter',bubbles:true}}));}}"); pg.wait_for_timeout(1200)
    print("import dlg:", ev("()=>document.querySelector('#dlg h3')?.textContent"), ev("()=>document.querySelectorAll('#dlg .data-table tr').length"))
    ev("()=>{document.querySelector('#dlg input[name=mode][value=readcell]').checked=true; [...document.querySelectorAll('#dlg .actions button')].pop().click()}"); pg.wait_for_timeout(1500)
    print("vars:", ev("()=>variables.map(v=>v.name+':'+v.class)"))
    ev("()=>{run('A=[1 2;3 4];',{})}"); pg.wait_for_timeout(1000)
    ev("()=>{refreshDataVars(); $('dVar').value='A'}"); ev("setTimeout(()=>viewVariable(),0)"); pg.wait_for_timeout(700)
    ev("()=>{const i=document.querySelectorAll('#dlg .data-table input'); i[0].value='9'; [...document.querySelectorAll('#dlg .actions button')].pop().click()}"); pg.wait_for_timeout(1200)
    print("A edited:", ev("()=>variables.find(v=>v.name==='A').value"))
    # --- Exercices
    ev("setTimeout(()=>chooseExercise(),0)"); pg.wait_for_timeout(800)
    ev("()=>document.querySelector('#dlg .ex-item').click()"); pg.wait_for_timeout(800)
    print("tab:", ev("()=>doc().name"), ev("()=>doc().content.split('\\n')[0]"))
    ev("()=>{src.value=doc().content+'\\nr = 79;'; doc().content=src.value}")
    ev("setTimeout(()=>checkExercise(),0)"); pg.wait_for_timeout(1000)
    print("check:", ev("()=>document.querySelector('#dlg h3')?.textContent"), ev("()=>document.querySelector('#xProgress').textContent"))
    ev("()=>$('dlg').close()")
    # --- Débogage
    code="x = 1;\nfunction r = d(v)\n  r = v*2;\nend\ny = d(x);\ndisp(y)\n"
    ev("()=>{newDoc(null,"+json.dumps(code)+"); doc().name='dbg.m'}")
    ev(f"()=>{{docs[cur].path={json.dumps(work+'/dbg.m')}; docs[cur].saved=docs[cur].content; }}")
    open(work+"/dbg.m","w").write(code)
    ev("()=>{toggleBreak(3)}"); print("breaks:", ev("()=>[...doc().breaks]"), ev("()=>document.querySelectorAll('#gutter .bp').length"))
    ev("setTimeout(()=>startDebug(false),0)"); pg.wait_for_timeout(2000)
    print("paused:", ev("()=>[paused, debugLine, document.querySelector('#debugPanel')?.innerText.slice(0,80)]"))
    ev("()=>$('dbgOver').click()"); pg.wait_for_timeout(1000)
    print("after over:", ev("()=>[paused, debugLine]"))
    ev("()=>$('dbgContinue').click()"); pg.wait_for_timeout(1500)
    print("end:", ev("()=>[debugging, busy, document.querySelector('#out').innerText.slice(-30)]"))
    assert errs==[], errs
    assert ev("()=>variables.some(v=>v.name==='notes'&&v.class==='cell')") and "2x2" in ev("()=>variables.find(v=>v.name==='A').value")
    assert ev("()=>exercises.filter(e=>e.done).length")==1
    assert ev("()=>[debugging,busy]")==[False,False]
    print("onglets (navigateur) : OK"); b.close()
