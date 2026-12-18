"""Send a PNG to a separate offline context. Only simulated answers follow."""
from pathlib import Path
import base64

RENDER = """text=>{
  const c=document.createElement('canvas');
  c.width=1200;c.height=780;
  const steps=Garden.parse(text);
  Garden.render(c,Garden.compile(steps,steps.map(()=>24)));
  return c.toDataURL();
}"""

# Private to the evaluator. All authors make the same print.
AUTHORS = {
    "aaa": "a ray beside a mirrored ray beside a ray. Give the second ray 6 suckers.",
    "aab": "a ray beside a mirrored ray beside a tide. Give the second ray 6 suckers.",
    "aba": "a ray beside a mirrored wave beside a ray.",
    "abb": "a ray beside a mirrored wave beside a wave. Give the second wave 4 suckers.",
    "abc": "a ray beside a mirrored wave beside a tide.",
}
PREFIX = """A ray is a purple tentacle curling right with 4 suckers on the left.
A wave is a purple tentacle curling right with 6 suckers on the left.
A tide is a purple tentacle curling right with 4 suckers on the left.
Draw """


def recolour(text, index):
    import re
    uses = re.search(r"Draw (.+?)\.", text)[1].split(" beside ")
    name = uses[index].split()[-1]
    key = f"A {name} is a purple"
    assert key in text
    return text.replace(key, f"A {name} is a blue")


def examine(browser, page, dest, results, record):
    def render(text):
        return page.evaluate(RENDER, text)

    image = render(PREFIX + AUTHORS["aaa"])
    page.click("#armsExample")
    assert page.eval_on_selector("#print","c=>c.toDataURL()") == image
    page.click("#restoreWords")
    with browser.new_context(offline=True) as isolated:
        reader = isolated.new_page()
        for name in ("style/pyro", "escher/description", "escher/patterns", "escher/inverse",
                     "escher/discover", "escher/core", "escher/families"):
            reader.add_script_tag(path=str(dest/"docs"/(name+".js")))
        candidate = reader.evaluate("""async url=>{
          const img=new Image();img.src=url;await img.decode();
          const c=document.createElement('canvas');c.width=1200;c.height=780;
          const ctx=c.getContext('2d');ctx.drawImage(img,0,0);
          window.search=await Families.read(ctx.getImageData(0,0,1200,780));
          return search;
        }""", image)
        assert len(candidate["models"]) == 5
        report = {"models":len(candidate["models"]), "trials":{}}
        baseline = candidate["inverse"]["text"]
        for key, body in AUTHORS.items():
            author = PREFIX + body
            assert render(author) == image
            history = []
            while True:
                result = reader.evaluate("xs=>Families.ask(search,xs)",history)
                if result["status"] == "resolved":
                    break
                assert result["status"] == "ask" and len(history)<3
                i,j = result["ask"]
                history.append({"input":[i,j],"observed":key[i]==key[j]})
            recipe = result["candidates"][0]["text"]
            assert render(recipe) == image
            expected = [render(recolour(author,i)) for i in range(3)]
            scores = [sum(render(recolour(text,i)) == expected[i] for i in range(3))
                      for text in (baseline,recipe)]
            assert scores[1] == 3
            report["trials"][key] = dict(answers=history,baseline=scores[0],guided=scores[1])
            if key=="aaa":
                # Same grouping and ink. A redundant local override has no visual trace.
                alternate = author+" Give the third ray 4 suckers."
                assert render(alternate) == image
                assert render(recolour(alternate,0)) == expected[0]
                def change_count(text):
                    return render(text.replace("4 suckers","7 suckers",1))
                inferred = change_count(recipe)
                report["count_edit"] = [inferred==change_count(t) for t in (author,alternate)]
                assert report["count_edit"] == [True,False]
            if record and key=="abb":
                out = Path(__file__).parent/"preflight"
                for name,url in [("arms",image),("arms-linked",expected[1])]:
                    (out/(name+".png")).write_bytes(base64.b64decode(url.split(",")[1]))
        assert sum(t["baseline"] for t in report["trials"].values()) < 15
        results["blind_families"] = report
        print(report,flush=True)
