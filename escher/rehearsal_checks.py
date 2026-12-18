"""Browser checks for the pinned rehearsal. No model or personal shelf."""
import base64
import gzip
import json
from pathlib import Path
import subprocess
import threading

from playwright.sync_api import sync_playwright
from pandora.escher_hive import studio, Shelf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "escher/preflight"
BASE = "789391eb0cef4216a26c95fc53e9ca78a3b74e55"


def disconnected(*args):
    raise AssertionError("Unexpected translation")


def garden(page, dest, results, record):
    def png():
        return page.eval_on_selector("#print", "c=>c.toDataURL()")

    initial = page.input_value("#patternWords")
    print(ascii(page.inner_text("#gardenStatus")), flush=True)
    assert page.is_visible("#print")
    before = png()
    if record:
        OUT.mkdir(exist_ok=True)
        (OUT/"garden.png").write_bytes(base64.b64decode(before.split(",")[1]))
    page.evaluate("window.originalInk=byId('print').getContext('2d').getImageData(0,0,1200,780).data")
    page.fill("#patternWords", initial.replace("five", "seven"))
    page.click("#compose")
    compare = """()=>{
      const now=byId('print').getContext('2d').getImageData(0,0,1200,780).data;
      const diff=[0,0,0];
      for(let i=0;i<now.length;i+=4){
        if(now[i]!==originalInk[i]||now[i+1]!==originalInk[i+1]||now[i+2]!==originalInk[i+2])
          diff[i/4%1200<420?0:i/4%1200<780?1:2]++;
      }
      return diff;
    }"""
    changes = page.evaluate(compare)
    print(changes, flush=True)
    assert changes[0] and not changes[1] and changes[2]
    results["changed_pixels"] = changes
    edited = png()
    page.click("#recover")
    page.wait_for_function("!byId('recover').disabled", timeout=90000)
    print(ascii(page.inner_text("#gardenStatus")), flush=True)
    assert page.is_visible("#reuse")
    assert "5 ways" in page.inner_text("#familyQuestion")
    page.click("#linkNo")
    page.click("#linkUndo")
    assert "5 ways" in page.inner_text("#familyQuestion")
    page.click("#linkYes")
    page.click("#linkYes")
    assert "One matching" in page.inner_text("#familyQuestion")
    assert "second alba 3 leaves" in page.inner_text("#recipe")
    page.click("#reuse")
    assert png() == edited
    page.click("#restoreWords")
    assert page.input_value("#patternWords")==initial.replace("five", "seven")
    page.fill("#patternWords", "A bud is a bud. Draw a bud.")
    page.click("#compose")
    assert png() == edited and page.is_disabled("#recover")
    results["cycle"] = page.inner_text("#gardenStatus")
    # Start with a blank document. Only the PNG crosses into this reader.
    reader = page.context.new_page()
    docs = dest / "docs"
    for script in ("style/pyro", "escher/description", "escher/patterns", "escher/inverse"):
        reader.add_script_tag(path=str(docs/(script+".js")))
    inverse = reader.evaluate("""async url=>{
      const img=new Image();img.src=url;await img.decode();
      const c=document.createElement('canvas');c.width=1200;c.height=780;
      const ctx=c.getContext('2d');ctx.drawImage(img,0,0);
      const data=ctx.getImageData(0,0,1200,780);
      const {text,attempts}=await describeInk(data);
      data.data[0]^=1;
      let error='';
      try{await describeInk(data);}catch(e){error=e.message;}
      return {text,attempts,error};
    }""", before)
    print(ascii(inverse), flush=True)
    assert inverse["error"] and "lantern" not in inverse["text"]
    results["inverse"] = inverse
    for script in ("discover", "core"):
        reader.add_script_tag(path=str(docs/f"recursive-hive/{script}.js"))
    probe = reader.evaluate((ROOT/"escher/probe_check.js").read_text("utf8"),
                            dict(original=initial, recovered=inverse["text"]))
    results["main_probe"] = probe
    print(probe, flush=True)
    assert probe["control"]["status"] == "ambiguous"
    assert probe["question"]["ask"] == probe["reversed"]["ask"] == "colour"
    assert probe["conflict"]["status"] == "conflict"
    for i, name in enumerate(("original", "recovered")):
        row = probe["predictions"][name]
        assert row["unchanged"] == [0,0,0] and row["count"] == changes
        assert probe["answers"][i]["candidates"] == [name]
        blue = probe["heldOut"][i]
        assert blue[0] and blue[2] and bool(blue[1]) == (name == "original")
    reader.close()
    # Same ink admits distinct dependencies. Replace the first stem colour in each recipe.
    for key, words in [("original",initial), ("recovered",inverse["text"])]:
        page.fill("#patternWords",words)
        page.click("#compose")
        assert png()==before
        page.fill("#patternWords",words.replace("green","red",1))
        page.click("#compose")
        assert not page.is_disabled("#recover")
        results[key+"_recolour"] = page.evaluate(compare)
    a,b = results["original_recolour"],results["recovered_recolour"]
    print("Recolour",a,b,flush=True)
    assert all(a) and b==[a[0],0,a[2]]
    page.fill("#patternWords",initial)
    page.click("#compose")
    # Measure attachment and orientation separately from visual matching.
    test = """words=>{
      const s=Garden.parse(words),c=document.createElement('canvas');
      c.width=1200;c.height=780;
      return Garden.render(c,Garden.compile(s,s.map(()=>24))).map(f=>({
        leaves:f.pins.filter(([name])=>name.startsWith('lea')).length,
        reflected:f.frame[0]<0,
        joined:f.joints.length===2 && f.joints[0].tip.every((v,i)=>v===f.joints[1].origin[i])
      }));
    }"""
    for count, words in [(5, initial), (7, initial.replace("five", "seven"))]:
        frames = page.evaluate(test, words)
        assert frames == [dict(leaves=n, reflected=i==1, joined=True)
                          for i,n in enumerate([count,3,count])], frames
        results[f"frames_{count}"] = frames
    old = page.context.new_page()
    old.add_script_tag(path=str(docs/"style/pyro.js"))
    old.add_script_tag(content=subprocess.check_output(
        ["git","show",BASE+":docs/escher/description.js"],cwd=ROOT).decode())
    old.add_script_tag(path=str(docs/"escher/patterns.js"))
    assert not any(f["joined"] for f in old.evaluate(test, initial))
    old.close()


def language(page, dest, results):
    rows = json.loads((dest/"escher/ears/exam.json").read_bytes())
    for width,key in [(2,"ordered11"),(3,"triple11")]:
        outputs = page.evaluate("([xs,n])=>xs.map(x=>hearEnglish(x,n))",
                                [[r["text"] for r in rows], width])
        assert outputs == [r[key] for r in rows]
        results[key] = len(rows)
    page.check("#learned")
    page.fill("#request", "draw a moth under glass")
    page.click("#drawRequest")
    page.click("#applyEar")
    assert page.evaluate("subject.value==='moth' && medium.mode==='glass'")
    text = "Show a barbell with light from the right and release the left weight."
    page.fill("#request", text)
    page.click("#consult")
    page.wait_for_selector("#draft")
    page.click("#earChallenge")
    assert not page.is_visible("#draft")
    page.click("#consult")
    page.wait_for_selector("#draft")
    # Negative control reproduces the former draft submission.
    page.evaluate("""()=>{const r=byId('request'),t=r.value;r.value=byId('draft').value;
      byId('say').requestSubmit();r.value=t;}""")
    assert page.evaluate("subject.value==='moth'")
    page.click("#useDraft")
    assert page.input_value("#request") == text
    assert page.evaluate("subject.value==='barbell' && state.release==='left' && state.sun===0")
    assert not page.is_visible("#applyEar")
    results["approved_draft"] = page.inner_text("#response")


def plates(page, dest, results):
    folder = dest / "genesis"
    for n in (11,29,47):
        night = json.loads(gzip.decompress((folder/f"night/{n}.json.gz").read_bytes()))
        day = json.loads(gzip.decompress((folder/f"results/{n}.json.gz").read_bytes()))
        night["sites"] = [m["site"]+50 for m in day["manifest"][::6]]
        plate = page.evaluate((folder/"plate.js").read_text("utf-8-sig"), night)
        expected = json.loads((folder/f"night/{n}-descriptions.json").read_bytes())
        assert plate["descriptions"] == expected and len(expected)==32
        results[f"genesis_{n}"] = len(expected)


def check(dest, record):
    results = {}
    errors = []
    with studio(disconnected, Shelf(dest/"test.db"), docs=dest/"docs") as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="msedge", args=["--disable-accelerated-2d-canvas"])
        try:
            page = browser.new_context(reduced_motion="reduce").new_page()
            page.set_default_timeout(10000)
            page.on("pageerror", lambda e: errors.append(str(e)))
            origin = "http://"+server.host
            page.context.route("**/*", lambda r: r.continue_() if r.request.url.startswith(origin+"/") else r.abort())
            page.goto(origin+"/escher/#patterns")
            assert not errors, errors
            language(page,dest,results)
            plates(page,dest,results)
            garden(page,dest,results,record)
            from .family_checks import examine
            examine(browser,page,dest,results,record)
            assert not errors, errors
        finally:
            browser.close()
            server.shutdown()
    if record:
        (OUT/"checks.json").write_bytes((json.dumps(results,indent=2)+"\n").encode())
    print(ascii(results))
