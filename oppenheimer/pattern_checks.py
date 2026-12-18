"""Black-box paper checks plus an isolated reader which only gets PNGs."""
import base64
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from pandora.escher_patterns import PAGE, ROOT, capacities, live

FRESH = [
    "A sprig is a pink straight stem with six leaves on the right. "
    "A tile is a brown square. Draw a sprig beside a tile.",
    "A whorl is a blue tentacle curling right with three suckers on the left. "
    "Draw a whorl beside a mirrored whorl. Give the second whorl 6 suckers.",
    "A flag is a teal straight stem with four leaves on the left. "
    "A crest is a gold flower with eight petals. A lamp is a flag with a crest at its tip. "
    "A sail is a red triangle. Draw a lamp beside a sail."
]


def check(browser):
    context = browser.new_context(offline=True)
    page = context.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(PAGE)
    studies = page.evaluate("studies.map(s=>s.join(' '))")
    puzzle = studies.pop()
    assert puzzle == " ".join(json.loads((ROOT/"escher/garden-probe.json").read_bytes())["original"].splitlines())
    assert len(studies) == 4
    garden, sea, sense, short = studies
    results = {}

    def draw(text, valid=True):
        page.fill('#words', text)
        page.click('#run')
        page.wait_for_function("!document.querySelector('#run').disabled")
        msg = page.inner_text('#status')
        assert msg.startswith("Drawn") == valid, (text, msg)
        return page.evaluate("paper.toDataURL()")

    def inspect(text):
        return page.evaluate("""text=>{
          const plan=Garden.compile(Garden.parse(text),Array(24).fill(24));
          const cv=document.createElement("canvas");cv.width=1200;cv.height=780;
          cv.getContext("2d",{willReadFrequently:true});
          const geometry=Garden.render(cv,plan);
          const tiles=[60,420,780].map(x=>cv.getContext("2d").getImageData(x,0,360,780).data);
          function hash(a){let v=7;for(const b of a)v=(v*31+b)>>>0;return v;}
          return {tiles:tiles.map(hash),geometry};
        }""",text)

    original = draw(garden)
    linked = draw(garden.replace("five","seven"))
    assert original != linked
    assert draw("A root is a green straight stem with five leaves on the left. A cap is a gold flower with eight petals. A lamp is a root with a cap at its tip. Draw a lamp.") == draw("Draw a green straight stem with five leaves on the left with a gold flower with eight petals at its tip.")
    base = inspect(garden)
    shared = inspect(garden.replace('five','seven'))
    local = inspect(garden+' Give the second reed 3 leaves.')
    assert [len(r['pins']) for r in shared['geometry']] == [7,7,7]
    assert [len(r['pins']) for r in local['geometry']] == [5,3,5]
    assert all(a!=b for a,b in zip(base['tiles'],shared['tiles']))
    assert [a!=b for a,b in zip(base['tiles'],local['tiles'])] == [False,True,False]
    for row in base['geometry']+shared['geometry']+local['geometry']:
        assert row['joints'][0]['tip']==row['joints'][1]['origin']
    assert draw(garden.replace("mirrored","mirrored mirrored"))==draw(garden.replace("mirrored ",""))
    assert draw(sea.replace("four","five"))!=draw(sea)
    swap = short.replace("bud is","token is").replace("shell is","bud is").replace("token is","shell is")
    assert draw(swap)==draw(short.replace('shell beside a bud','bud beside a shell'))!=draw(short)
    assert draw(short)==draw("Draw a teal star beside a pink flower with nine petals.")
    assert draw(short)==draw("A shell is a teal star. A bud is a pink flower with nine petals. Draw a shell beside a bud.")
    lookalike = "A fern is a green straight stem with five leaves on the left. "
    twins = lookalike+lookalike.replace("fern","spray")+"Draw a fern beside a spray beside a fern."
    assert [a!=b for a,b in zip(inspect(twins)['tiles'],inspect(twins.replace('five','six',1))['tiles'])]==[True,False,True]
    swapped = sense.replace("feels warm","feels temp").replace("feels cool","feels warm").replace("feels temp","feels cool")
    assert draw(sense)!=draw(swapped)
    assert draw(sense)==draw("A disk is a blue circle. A sail is a red triangle. Draw a disk beside a sail.")
    assert draw(short.replace("Draw","Wait. Draw"))==draw(short)
    last = draw(short)
    for bad in ["Draw a missing.", "A fern is a root. A root is a fern. Draw a root.",
                short+" Give the third shell 5 dots.", short+" A shell is a circle."]:
        assert draw(bad,False)==last
    oversized="A globe is a large blue circle. Draw a large tilted globe beside a large tilted globe."
    fitted=draw(oversized)
    page.uncheck("#fit")
    assert draw(oversized)!=fitted
    page.check("#fit")
    assert any(g['scale']<g['proposed'] for g in inspect(oversized)['geometry'])
    results["binding"] = dict(shared=[7,7,7],local=[5,3,5],negative=4,joins=9)
    results["glyphs"]=page.evaluate("""()=>{
      const a=PrintReader.alphabet,normal=PrintReader.read(PrintReader.print(a));
      const other=PrintReader.read(PrintReader.print(a,"serif"));
      const damaged=PrintReader.print("reed");
      damaged.getContext("2d").clearRect(19,0,19,28);
      return {exact:normal===a,otherCorrect:[...other].filter((c,i)=>c===a[i]).length,
       otherUnknown:other.split("?").length-1,total:a.length,damaged:PrintReader.read(damaged)};
    }""")
    assert results["glyphs"]["exact"] and results["glyphs"]["damaged"]=="r ed"
    # Separate context. The reader has no editor, no calls to the hive, no examples.
    reader=browser.new_context(offline=True).new_page()
    for js in ['style/pyro','escher/description','pattern-garden/patterns','pattern-garden/inverse']:
        reader.add_script_tag(path=str(ROOT/'docs'/(js+'.js')))
    def reverse(png,damage=False):
        return reader.evaluate("""async ([png,damage])=>{
          const img=new Image();img.src=png;await img.decode();
          const c=document.createElement("canvas");c.width=1200;c.height=780;
          const g=c.getContext("2d",{willReadFrequently:true});g.drawImage(img,0,0);
          const rgba=g.getImageData(0,0,1200,780);
          if(damage) rgba.data[0]^=1;
          try{return await describeInk(rgba);}
          catch(e){return {rejected:e.message};}
        }""",[png,damage])

    results['reader']=[]
    for i,program in enumerate(studies+FRESH):
        source=draw(program)
        answer=reverse(source)
        answer["sample"]=i
        answer["sha256"]=hashlib.sha256(base64.b64decode(source.split(',')[1])).hexdigest()
        if 'text' in answer:
            answer["same"]=draw(answer["text"])==source
        results["reader"].append(answer)
    # Change an unseen count after inversion. Equality must survive the edit.
    edits=[("6 leaves","4 leaves","six leaves","four leaves"),
           ("6 suckers","5 suckers","6 suckers","5 suckers"),
           ("4 leaves","8 leaves","four leaves","eight leaves")]
    for i,(before,after,old,new) in enumerate(edits):
        row=results["reader"][4+i]
        if "text" in row:
            changed=draw(row["text"].replace(before,after))
            row["edited"]=changed==draw(FRESH[i].replace(old,new)) and changed!=draw(FRESH[i])
    assert 'rejected' in reverse(draw("Draw a wavy blue ribbon."))
    assert 'rejected' in reverse(last,True)
    assert draw(short)==last
    with TemporaryDirectory() as tmp:
        with page.expect_download() as info:
            page.click("#save")
        path=Path(tmp)/"ink.png"
        info.value.save_as(path)
        page.set_input_files("#file",str(path))
        page.wait_for_function("document.querySelector('#status').textContent.startsWith('Paper loaded')")
        assert page.evaluate("paper.toDataURL()")==last
    page.click("#read")
    page.wait_for_function("!document.querySelector('#read').disabled",timeout=90000)
    assert page.is_enabled('#again')
    page.click('#again')
    assert page.evaluate("paper.toDataURL()")==last
    page.set_viewport_size({"width":390,"height":810})
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    results["budgets"]=[]
    for seed in range(4050,4053):
        for i,program in enumerate(studies+[short.replace("Draw","Wait. Draw")]):
            lines=page.evaluate("s=>Garden.parse(s).map(x=>x.line)",program)
            counts=capacities(lines,False,seed)
            cut=capacities(lines,True,seed)
            arms=[counts,cut,[1]*len(lines),[24]*len(lines)]
            outcome=page.evaluate("""([s,arms])=>arms.map(a=>{
              try{const p=Garden.compile(Garden.parse(s),a);
                const c=document.createElement("canvas");c.width=1200;c.height=780;
                c.getContext("2d",{willReadFrequently:true});Garden.render(c,p);
                return c.toDataURL();}
              catch(e){return null;}
            })""",[program,arms])
            assert outcome[3] and outcome[1] is None and outcome[2] is None
            results["budgets"].append(dict(seed=seed,study=i,slots=counts,live=outcome[0]==outcome[3]))
    probe=context.new_page()
    probe.on('pageerror',lambda e: errors.append(str(e)))
    live(probe)
    probe.wait_for_function("!document.querySelector('#run').disabled",timeout=90000)
    assert probe.inner_text('#status').startswith('Drawn')
    probe.select_option('#memory','cut')
    probe.click('#run')
    probe.wait_for_function("!document.querySelector('#run').disabled",timeout=90000)
    assert 'No room' in probe.inner_text('#status')
    assert not errors,errors
    print(json.dumps(results,indent=2,ensure_ascii=True))
    assert all(r.get("same") for r in results["reader"])
    assert all(r.get("edited") for r in results["reader"][4:])
    assert all(r["live"] == (r["study"]!=4) for r in results["budgets"])
