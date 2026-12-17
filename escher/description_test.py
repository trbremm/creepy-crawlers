"""Drive the sketch form in offline Edge. Save the actual paper."""
from pathlib import Path
import base64
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
out = root / "escher" / "sketches"
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge")
    page = browser.new_page(reduced_motion="reduce")
    page.context.set_offline(True)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((root/"docs/escher/index.html").as_uri()+"#describe")
    assert not errors, errors
    def draw(text):
        page.fill("#request", text)
        page.click("#say button[type=submit]")
        return page.inner_text("#response")

    page.evaluate("""() => {
        window.sheet=document.createElement('canvas');
        sheet.width=960;sheet.height=624;
    }""")
    for name, text in zip(["arm","plant","ribbon","shapes"], page.evaluate("descriptions")):
        result = draw(text)
        print(name, result.encode("ascii","replace"), errors)
        assert result.startswith("Sketch"), result
        page.evaluate("""index=>sheet.getContext('2d').drawImage(paper,
                      480*(index%2),312*Math.floor(index/2),480,312)""",
                      ["arm","plant","ribbon","shapes"].index(name))
        data = page.evaluate("paper.toDataURL()")
        (out/(name+".png")).write_bytes(base64.b64decode(data.split(",")[1]))

    data = page.evaluate("sheet.toDataURL()")
    (out/"preview.png").write_bytes(base64.b64decode(data.split(",")[1]))
    def shot(text):
        result = draw(text)
        assert result.startswith("Sketch"), result
        return page.evaluate("redraw()"), page.evaluate("paper.toDataURL()")

    basic, _ = shot("Draw a tentacle")
    assert len(basic["pins"]) == 12
    words = "Draw a curved, tapering appendage with repeated suckers along one side."
    arm, _ = shot(words)
    assert len(arm["pins"]) == 10
    prompt = "Draw a straight tapering tube with six suckers on the left."
    left, ink = shot(prompt)
    right, other = shot(prompt.replace("left", "right"))
    assert left["bounds"] == right["bounds"] and ink != other
    assert len(left["pins"]) == len(right["pins"]) == 6
    for (_, x, y), (_, u, v) in zip(left["pins"],right["pins"]):
        assert x < 600 < u and abs(y-v)<1e-6
    more, dots = shot(prompt.replace("six", "11"))
    assert len(more["pins"]) == 11 and more["bounds"] == left["bounds"] and dots != ink
    for word, replacement in [("straight","curling left"),("tapering","uniform")]:
        variant, image = shot(prompt.replace(word,replacement))
        assert variant["bounds"] != left["bounds"] and image != ink
    for invalid in ["A tentacle with zero spots", "Draw a stem with 49 leaves",
                    "A purple feather with glowing flames"]:
        assert not draw(invalid).startswith("Sketch")
        assert page.evaluate("paper.toDataURL()") == image
    shot("A red circle above a blue square")
    assert page.evaluate("ctx.getImageData(600,188,1,1).data[0]") == 188
    assert page.evaluate("ctx.getImageData(600,592,1,1).data[0]") == 68
    with page.expect_download() as save:
        page.click("#saveInk")
    assert save.value.suggested_filename == "drawing.png"
    assert save.value.path().read_bytes() == base64.b64decode(page.evaluate("paper.toDataURL()").split(",")[1])
    draw("Draw a fish with two ripples")
    assert page.input_value("#subject") == "fish" and page.input_value("#medium") == "water"
    assert not errors, errors
    print("Side, count, taper, bend, placement, rejection, PNG and rig return passed")
    browser.close()
