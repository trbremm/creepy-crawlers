"""Run with --live for the installed hive or replay the recorded draft."""
import base64
import json
import sys
from tempfile import TemporaryDirectory
from pandora.lexicon import Shelf
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright
from pandora.escher_hive import intake, locate, studio, translate, DOCS

out = Path(__file__).with_name("sketches")
record = out / "hive.json"
calls = []
live = "--live" in sys.argv
if live:
    locate()


def ask(text):
    if live:
        draft = translate(text)
    else:
        saved = json.loads(record.read_text())
        assert text == saved["request"]
        draft = saved["draft"]
    calls.append(dict(request=text, draft=draft))
    print(calls, flush=True)
    return draft


def cut(_):
    raise AssertionError("Premature consultation")


q = "Draw a tentacle with several spots on one side."
assert intake(q, [], cut)["options"] == ["left", "right"]
assert intake(q, ["right"], cut)["question"].startswith("How many")
assert intake("Draw a star or circle", [], cut)["options"] == ["star","circle"]
assert intake("Draw a tube without dots", [], cut)["status"]=="error"
assert intake("Draw a tentacle with suckers on the side facing the fish", [], cut)["status"]=="clarify"
assert intake("Draw it", [], cut)["status"] == "clarify"
assert intake("Draw a flower", [], lambda t:"Draw a flower.")["status"] == "review"
assert intake(q, ["right","6"], lambda t:"Draw a tube.")["missing"] == ["6","right"]

with TemporaryDirectory() as tmp, studio(ask,Shelf(Path(tmp)/"test.db")) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    browser = pw.chromium.launch(channel="msedge", args=["--disable-accelerated-2d-canvas"])
    page = browser.new_page(reduced_motion="reduce")
    page.set_default_timeout(180000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("requestfailed",lambda req: errors.append(req.url) if req.resource_type=="script" else None)
    origin = "http://" + server.host
    page.goto(origin+"/escher/#describe")
    assert not errors, errors
    assert page.request.post(origin+"/draft", data={"original":"test"}).status == 403
    page.get_by_text("Try a hive description",exact=True).click()
    source = page.input_value("#request")
    def paper():
        return page.evaluate("paper.toDataURL()")
    before = paper()
    page.click("#say button[type=submit]")
    assert not page.inner_text("#response").startswith("Sketch") and paper()==before
    page.click("#consult")
    page.wait_for_selector("#answer")
    assert not calls and paper()==before
    page.fill("#answer","7")
    page.click("#reply")
    page.wait_for_selector("#draft")
    assert len(calls)==1 and paper()==before
    draft = page.input_value("#draft")
    page.click("#useDraft")
    assert page.input_value("#request")==source
    assert page.evaluate("sketch.scene[0].kind==='tentacle' && sketch.scene[0].paint==='purple' && !sketch.scene[0].flip && sketch.scene[0].bend==='curling' && sketch.scene[0].marks[0].side==='left' && redraw().pins.length===7")
    plan = page.evaluate("sketch")
    after = paper()
    assert after != before
    page.get_by_text("Saved locally as "+calls[0]["request"],exact=True).wait_for()
    page.fill("#draft", draft.replace("7","3"))
    page.click("#useDraft")
    assert page.evaluate("redraw().pins.length") == 3 and paper()!=after
    assert "Edited draft" in page.inner_text("#dialogue")
    assert len(server.shelf.entries("sketch")) == 1
    page.fill("#request","Draw a green curved stem. Draw a gold flower at the tip.")
    page.click("#memory summary")
    page.fill("#partName","lantern reed")
    page.click("#teach")
    page.get_by_text("Saved locally as lantern reed", exact=True).wait_for()
    page.fill("#request","Draw a blue lantern reed with five leaves on the left")
    page.click("#consult")
    page.click("#dialogue button:first-child")
    combined = page.input_value("#draft")
    print("Combined draft",combined,flush=True)
    page.click("#useDraft")
    assert page.evaluate("sketch.scene.length===2 && sketch.scene[0].paint==='blue' && sketch.scene[1].anchor==='tip' && redraw().pins.length===5")
    assert len(calls)==1
    page.fill("#request",q)
    assert not page.is_visible("#review")
    page.click("#consult")
    page.wait_for_selector("#choose")
    page.select_option("#choose","right")
    page.click("#reply")
    page.wait_for_selector("#answer")
    assert not page.is_visible("#review") and len(calls)==1
    base="Show a barbell with light from the right and "
    page.fill("#request",base+"do not release the left weight")
    page.click("#consult")
    page.get_by_text("Keep both weights attached, or specify another change?",exact=True).wait_for(timeout=10000)
    assert not page.is_visible("#review")
    page.fill("#request",base+"release the weight")
    page.click("#consult")
    page.wait_for_selector("#choose",timeout=10000)
    page.select_option("#choose","left")
    page.click("#reply")
    page.wait_for_selector("#draft",timeout=10000)
    print("Chomsky",page.input_value("#draft"),flush=True)
    page.click("#useDraft")
    assert page.evaluate("subject.value==='barbell' && state.release==='left' && state.sun===0"), ascii(page.inner_text("#response"))
    assert len(calls)==1
    server.shutdown()
    with studio(cut,Shelf(Path(tmp)/"test.db")) as restarted:
        threading.Thread(target=restarted.serve_forever,daemon=True).start()
        page.goto("http://"+restarted.host+"/escher/#describe")
        assert not errors, errors
        for spaces in (" ", "   "):
            page.fill("#request","Draw a blue lantern"+spaces+"reed with five leaves on the left")
            page.click("#consult")
            page.locator("#dialogue button").filter(has_text="lantern reed =").first.click()
            assert page.input_value("#draft")==combined
        restarted.shutdown()
    page.context.set_offline(True)
    page.goto((DOCS/"escher/index.html").as_uri()+"#describe")
    assert not page.is_visible("#consult")
    page.fill("#request",draft)
    page.click("#say button[type=submit]")
    print("Same PNG",paper()==after,"offline",ascii(page.inner_text("#response")),flush=True)
    assert page.evaluate("sketch")==plan and page.evaluate("redraw().pins.length===7") and not errors, errors
    page.evaluate("""async ref=>{
        const img=new Image(); img.src=ref; await img.decode();
        const c=document.createElement('canvas'); c.width=1200;c.height=780;
        const g=c.getContext('2d');g.drawImage(img,0,0);
        const a=g.getImageData(0,0,1200,780).data,b=ctx.getImageData(0,0,1200,780).data;
        window.delta=a.reduce((n,v,i)=>n+Math.abs(v-b[i]),0)/a.length;
    }""",after)
    print("Mean absolute channel difference",page.evaluate("delta"),flush=True)
    assert page.evaluate("delta === 0")
    if live:
        record.write_text(json.dumps(dict(original=source,answer="7",**calls[0]),indent=2)+"\n")
        (out/"hive.png").write_bytes(base64.b64decode(after.split(",")[1]))
    browser.close()
    print("Human intake, explicit review, draft edit and disconnected replay passed.")
