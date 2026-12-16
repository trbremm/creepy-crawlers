"""Optional silent recording of the live toy, via Chrome's canvas recorder."""
import base64
from check_frankenbolt_page import sync_playwright,url,root

with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome",headless=True)
    p=browser.new_page(viewport={"width":1280,"height":840})
    p.goto(url)
    video=p.evaluate("""async () => {
      const recording=document.createElement('canvas');
      recording.width=984;recording.height=672;
      const paint=recording.getContext('2d');
      const stream=recording.captureStream(24);
      const recorder=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8',videoBitsPerSecond:2300000});
      const chunks=[];
      recorder.ondataavailable=e=>chunks.push(e.data);
      const end=new Promise(resolve=>recorder.onstop=resolve);
      restart(true);
      recorder.start();
      await new Promise(resolve=>{
        function copy(){
          paint.drawImage(canvas,0,0,984,672);
          if(r.t>=132){play(false);resolve()}else requestAnimationFrame(copy);
        }
        copy();
      });
      await new Promise(resolve=>setTimeout(resolve,600));
      recorder.stop();await end;
      const reader=new FileReader();
      const done=new Promise(resolve=>reader.onload=()=>resolve(reader.result));
      reader.readAsDataURL(new Blob(chunks,{type:'video/webm'}));
      return (await done).split(',')[1];
    }""")
    print(p.evaluate('({hits,count,wrong})'))
    p.evaluate("""async src => {
       const v=document.createElement('video');v.src='data:video/webm;base64,'+src;
       await v.play(); if(!v.videoWidth) throw Error('Empty movie');
    }""",video)
    with (root/'sphero/results/frankenbolt_phase.webm').open('xb') as f:
        f.write(base64.b64decode(video))
    browser.close()
