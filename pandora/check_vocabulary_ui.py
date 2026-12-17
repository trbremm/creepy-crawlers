"""Exercise the local review buttons with temporary storage in Edge."""
from pathlib import Path
import os
import tempfile
import threading
from playwright.sync_api import sync_playwright
from .catalog import catalog
from .lexicon import Shelf
from .server import build_server


def check():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ.update(PANDORA_WORDS="on", PANDORA_WORDS_DB=str(Path(tmp)/"test.sqlite3"),
                          PANDORA_NEEDS_DB=str(Path(tmp)/"needs.sqlite3"))
        with build_server(catalog()) as server, sync_playwright() as pw:
            worker = threading.Thread(target=server.serve_forever,daemon=True)
            worker.start()
            try:
                browser = pw.chromium.launch(channel="msedge")
                page = browser.new_page(reduced_motion="reduce")
                errors = []
                page.on("pageerror",lambda e: errors.append(str(e)))
                page.goto(server.scheme+server.host)
                page.click('[data-view="chat"]')
                page.click('[data-q="/words"]')
                box = page.get_by_label("Message Pandora")
                def send(text):
                    page.wait_for_selector("form button:enabled")
                    box.fill(text)
                    box.press("Enter")
                send("Dawn sail means a translucent wing")
                page.get_by_text("Proposed meaning #1",exact=False).wait_for()
                page.get_by_text("Review proposals",exact=True).last.click()
                page.get_by_text("Approve #1",exact=True).click()
                page.get_by_text("approve #1 in pandora.",exact=True).wait_for()
                page.reload()
                page.click('[data-view="chat"]')
                send("What does dawn sail mean?")
                page.get_by_text("Local vocabulary",exact=False).wait_for()
                assert Shelf().match("pandora","the dawn sail")[0]["meaning"]=="a translucent wing"
                send("/words forget 1")
                page.get_by_text("forget #1 in pandora.",exact=True).wait_for()
                assert not Shelf().match("pandora","dawn sail") and not errors, errors
                browser.close()
            finally:
                server.shutdown()
                worker.join()
    print("Web proposal, approval, recall after reload and deletion passed")


if __name__=="__main__":
    check()
