"""Optional Windows browser replay. Run python -m pandora.check_conversation with Playwright and Edge."""
from threading import Thread
from playwright.sync_api import sync_playwright
from . import conversation, growth, speech


def check(lan=None):
    sample = speech.bridge("fixtures", samples=[
        dict(voice="Microsoft Zira Desktop", text="tools", rate=0)])[0]
    with conversation.build(growth.catalog(), lan=lan) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="msedge", args=["--mute-audio", "--use-fake-device-for-media-stream"])
        page = browser.new_page(ignore_https_errors=bool(lan), viewport=dict(width=390, height=844))
        page.set_default_timeout(12000)
        calls, errors = [], []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("request", lambda r: calls.append(r.url.split("/")[-1]))
        page.goto(server.origin+"/")

        def pair():
            if lan:
                page.fill("#code", server.code.decode())
                page.click("#unlock button")
                page.wait_for_selector("#pair", state="hidden")

        if lan:
            def post(path, **job):
                return page.request.post(server.origin+path, data=job, headers={"Origin":server.origin})
            assert post("/ask", text="tools").status == 403
            assert post("/pair", code="wrong").status == 403
            assert post("/pair", code=server.code.decode()).status == 429
            page.wait_for_timeout(2100)
        pair()
        page.evaluate("""sample => {
          navigator.mediaDevices.getUserMedia = async () => {
            if (window.deny) throw Error("denied");
            const ctx = new AudioContext({sampleRate:16000});
            const out = ctx.createMediaStreamDestination();
            const data = new Int16Array(Uint8Array.from(atob(sample), c=>c.charCodeAt(0)).buffer);
            const src = ctx.createBufferSource();
            src.buffer = ctx.createBuffer(1,data.length,16000);
            if (!window.silent) src.buffer.copyToChannel(Float32Array.from(data,x=>x/32768),0);
            src.connect(out);
            src.start(ctx.currentTime+0.3);
            window.track = out.stream.getTracks()[0];
            return out.stream;
          };
        }""", sample)
        page.fill("#draft", "tools")
        page.press("#draft", "Enter")
        page.wait_for_selector(".pick")
        typed = page.inner_text("#history")
        page.click("#clear")
        page.click("#settings")
        page.select_option("#mode", "guided")
        page.click("#done")

        def record():
            page.click("#record")
            page.wait_for_selector("#record.busy")

        record()
        page.wait_for_timeout(1900)
        page.click("#record")
        page.wait_for_function("() => !capture")
        assert page.input_value("#draft") == "tools", page.inner_text("#status")
        assert calls.count("ask") == 1 and page.evaluate("track.readyState") == "ended"
        page.click("#send")
        page.wait_for_selector(".pick")
        assert typed == page.inner_text("#history")
        page.click("#speak")
        page.fill("#draft", "show the first one")
        page.click("#send")
        page.wait_for_function("() => playback?.audio.currentTime > 0")
        assert "log" in page.locator("article div").last.inner_text()
        page.locator(".listen").last.click()
        assert page.evaluate("playback === null")
        page.fill("#draft", "keep")
        record()
        page.click("#cancel")
        assert calls.count("hear") == 1 and page.evaluate("track.readyState") == "ended"
        page.evaluate("window.silent=true")
        record()
        page.wait_for_timeout(800)
        page.click("#record")
        page.wait_for_function("() => !capture")
        assert "No phrase" in page.inner_text("#status"), page.inner_text("#status")
        page.evaluate("window.deny=true")
        page.click("#record")
        page.wait_for_function("() => !capture")
        assert "unavailable" in page.inner_text("#status")
        assert page.input_value("#draft") == "keep" and calls.count("ask") == 3
        page.reload()
        pair()
        assert not page.input_value("#draft") and not page.inner_text("#history")
        page.set_viewport_size(dict(width=390, height=844))
        page.click("[data-q=recent]")
        page.wait_for_selector(".pick")
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        assert not errors, errors
        print("PASS typed, guided draft, follow-up, muted playback, discard, silence, denial, reload, narrow view")
        browser.close()
        server.shutdown()


if __name__ == "__main__":
    import sys
    check(*sys.argv[1:])
