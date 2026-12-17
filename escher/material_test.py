"""Offline language and material interventions against the delivered page."""
import base64
from playwright.sync_api import sync_playwright
from pandora.escher_rig import SITE,read
from pandora.escher_interference import OUT, dump, HOME


def run():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge")
        page=browser.new_page(reduced_motion="reduce")
        page.context.set_offline(True)
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto((SITE/"index.html").as_uri()+"#glass")
        assert not errors,errors
        print("Loaded",flush=True)
        result=page.evaluate(read(HOME/"material_tests.js"))
        print(result["stats"],flush=True)
        for key,url in result["images"].items():
            (OUT/(key+".png")).write_bytes(base64.b64decode(url.split(",")[1]))
        before=page.evaluate("paper.toDataURL()")
        page.click("#say button[type=submit]")
        assert page.evaluate("paper.toDataURL()")==before
        page.locator("#paper").click(position=dict(x=100,y=120))
        assert page.evaluate("medium.x!==448 && medium.y!==285")
        page.select_option("#medium","water")
        page.check("#reverse")
        page.locator("#separation").press("Home")
        assert page.evaluate("medium.reverse && medium.gap===0")
        for text,condition in [
            ("Draw a barbell and release the left weight","state.release==='left' && state.travel===1"),
            ("Draw a winged creature and move the wings to segment five","state.mount===5"),
            ("Show two ripples over the fish","subject.value==='fish' && medium.mode==='water'"),
            ("Cancel them","medium.reverse && medium.gap===0"),
            ("Draw a moth under glass lit from below","medium.mode==='glass' && state.sun===90")]:
            page.fill("#request",text)
            page.click("#say button[type=submit]")
            assert page.evaluate(condition),text
        page.get_by_text("Try a sentence", exact=True).click()
        page.locator("#phrases button").nth(1).click()
        assert page.input_value("#request")=="Show two ripples over the fish."
        page.click("#say button[type=submit]")
        assert page.evaluate("medium.mode==='water' && !medium.reverse && medium.gap===210")
        page.click("#cancel")
        assert page.evaluate("medium.gap===0 && medium.reverse")
        page.set_viewport_size(dict(width=390,height=844))
        assert page.evaluate("document.documentElement.scrollWidth<=390")
        assert not errors,errors
        dump(OUT/"checks.json",result["stats"])
        browser.close()


if __name__=="__main__":
    run()
