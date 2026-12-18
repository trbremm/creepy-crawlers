"""Offline desktop and phone interaction plus saved-lesson checks."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright


def check():
    url=(Path(__file__).resolve().parents[1]/"docs/recursive-hive/index.html").as_uri()
    with sync_playwright() as pw, TemporaryDirectory() as tmp:
        b=pw.chromium.launch(channel="msedge")
        errors=[]

        def fresh(width):
            p=b.new_page(viewport={"width":width,"height":920},offline=True)
            p.on("pageerror",lambda e: errors.append(str(e)))
            p.goto(url)
            p.set_default_timeout(5000)
            assert p.is_disabled("#save") and not errors,errors
            return p

        def turn(page,n):
            page.locator("#turn").evaluate("(el,n)=>{el.value=n;el.dispatchEvent(new Event('input'))}",n)

        p=fresh(1280)
        p.click("#paint")
        assert "position 6." in p.inner_text("#home")
        p.click('[data-tool="life@1"]')
        turn(p,7)
        assert "position 10." in p.inner_text("#home")
        p.click("#light")
        assert "position 3." in p.inner_text("#home")
        p.check("#both")
        assert p.inner_text("#tree").count("mark · 3")==2
        with p.expect_download() as save:
            p.click("#save")
        f=Path(tmp)/"lesson.json"
        save.value.save_as(f)
        p.close()
        q=fresh(390)
        q.set_input_files("#open",str(f))
        q.get_by_text("Verified and restored.",exact=False).wait_for()
        assert q.is_checked("#both") and "position 3." in q.inner_text("#home")
        turn(q,11)
        q.click('[data-tool="interval@1"]')
        assert "position 3." in q.inner_text("#home")
        assert q.evaluate("document.documentElement.scrollWidth<=innerWidth")
        bad=json.loads(f.read_text(encoding="utf8"))
        bad["record"]["receipt"]["key"]="actuate@1"
        f.write_text(json.dumps(bad))
        q.set_input_files("#open",str(f))
        q.get_by_text("Rejected.",exact=False).wait_for()
        assert "position 3." in q.inner_text("#home")
        q.click("#counter")
        assert "predicted 5" in q.inner_text("#home") and q.is_disabled("#save")
        q.click("#extra")
        assert "Reverse motion fits" in q.inner_text("#receipt")
        q.click("#clear")
        assert "Two explanations" in q.inner_text("#home")
        # Different domain. Raw paper, not the angular frame contract.
        root=Path(__file__).resolve().parents[1]
        q.goto((root/"docs/pattern-garden/index.html").as_uri())
        q.add_script_tag(path=str(root/"docs/recursive-hive/core.js"))
        result=q.evaluate("""()=>{
          function inkFor(text){
            const cv=document.createElement("canvas");
            cv.width=1200;cv.height=780;cv.getContext("2d",{willReadFrequently:true});
            const steps=Garden.parse(text);
            Garden.render(cv,Garden.compile(steps,steps.map(()=>24)));
            return cv.toDataURL();
          }
          const src=studies[0].join(" ");
          const predict=(rule,n)=>inkFor(rule==="shared"?src.replace("five",String(n)):
            src+" Give the second reed "+n+" leaves.");
          const probe=(examples)=>Hive.investigate({models:["shared","local"],
            examples,probes:[3,7],predict});
          // Independent flat descriptions. No shared reed definition.
          const observed=(n,local)=>{
            const counts=local?[5,n,5]:[n,n,n];
            return inkFor("A crown is a gold flower with eight petals. "+
              ["aa","bb","cc"].map((id,i)=>"A "+id+" is a "+(i===2?"teal":"green")+
                " straight stem with "+counts[i]+" leaves on the left. A bloom"+id+
                " is a "+id+" with a crown at its tip.").join(" ")+
              " Draw a bloomaa beside a mirrored bloombb beside a bloomcc.");
          };
          const first={input:5,observed:observed(5,false)};
          const initial=probe([first]);
          const held=["shared","local"].map(kind=>{
            const local=kind==="local";
            const answer=probe([first,{input:3,observed:observed(3,local)}]);
            return answer.status==="resolved" && answer.candidates[0]===kind &&
              predict(answer.candidates[0],7)===observed(7,local);
          });
          return [initial.status,initial.ask,held];
        }""")
        assert result==["ask",3,[True,True]],result
        print("Escher shared versus occurrence inference",result)
        assert not errors, errors
        b.close()
        print("Offline desktop, mobile, new context, rejection, correction and forgetting passed.")


if __name__=="__main__":
    check()
