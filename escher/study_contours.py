"""Check the real local drawing controls and record paired visual studies."""
import base64
from playwright.sync_api import sync_playwright
from pandora.escher_rig import HERE,SITE,read,dump

OUT=HERE/"contours"


def main():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge")
        page=browser.new_page(reduced_motion="reduce")
        page.context.set_offline(True)
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto((SITE/"index.html").as_uri()+"#moth")
        assert not errors,errors
        assert page.input_value("#subject")=="moth"
        for subject in ("moth","fish","barbell"):
            page.select_option("#subject",subject)
            page.locator("#curve").press("Home")
            ink=page.evaluate("paper.toDataURL()")
            page.locator("#curve").press("End")
            assert ink!=page.evaluate("paper.toDataURL()")
        page.select_option("#subject","moth")
        page.check("#bones")
        page.click("#pause")
        page.wait_for_function("state.time>.3")
        page.click("#pause")
        page.set_viewport_size(dict(width=390,height=844))
        assert page.evaluate("document.documentElement.scrollWidth<=390")
        data=page.evaluate(read(HERE/"check_contours.js"))
        assert not errors,errors
        print(data["metrics"],flush=True)
        for key,url in data["images"].items():
            (OUT/(key+".png")).write_bytes(base64.b64decode(url.split(",")[1]))
        dump(OUT/"checks.json",data["metrics"])
        browser.close()


if __name__=="__main__":
    main()
