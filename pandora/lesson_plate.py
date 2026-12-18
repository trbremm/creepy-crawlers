"""Escher's explicit vocabulary draws the retrospective prediction counts."""
import base64
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from .catalog import ROOT


def render(folder, evidence):
    scores = evidence["dream"]["correct"]
    items = [(label, scores[k], color) for label, k, color in (
        ("Combine", "combine", "teal"), ("Retrieve", "retrieve", "gold"),
        ("Shuffle", "shuffle", "red"))]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        page = browser.new_page(offline=True)
        for file in ("style/pyro.js", "escher/description.js"):
            page.add_script_tag(path=str(ROOT/"docs"/file))
        result = page.evaluate("""items => {
            const c=document.createElement("canvas");
            c.width=1200;c.height=780;
            const ctx=c.getContext("2d");
            const phrases=items.map(([label,n,color])=>
                n ? "A "+color+" flower with "+n+" petals." : "A "+color+" circle.");
            const plan=describe(phrases.join(" "));
            const counts=plan.scene.map(s=>s.marks[0]?.count??0);
            drawDescription(plan,ctx,0,45);
            ctx.textAlign="center";ctx.fillStyle="#3b241b";
            const text=(x,y,font,value)=>{ctx.font=font;ctx.fillText(value,x,y)};
            text(600,82,"bold 42px Georgia","What survived the night?");
            text(600,128,"22px Georgia","One petal per correct room prediction across three held-out pupils");
            items.forEach(([label,n],i)=>{
                text(240+360*i,620,"bold 30px Georgia",label);
                text(240+360*i,665,"26px Georgia",n+" / 24");
            });
            text(600,738,"18px Georgia","Aurora   /   Frozen nursery forks   /   Offline rule comparison");
            return {phrases,counts,png:c.toDataURL()};
        }""", items)
        browser.close()
    if result["counts"] != [n for _, n, _ in items]:
        raise ValueError("Description changed measurements")
    folder = Path(folder)
    (folder/"plate.png").write_bytes(base64.b64decode(result.pop("png").split(",")[1]))
    (folder/"plate.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
