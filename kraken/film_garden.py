"""Silent tour captured from the two live canvases. No prerecorded motor input."""
from pathlib import Path
import base64,sys,subprocess
from playwright.sync_api import sync_playwright
import imageio_ffmpeg

dest=Path(sys.argv[1]).resolve()
with sync_playwright() as pw:
    chrome=pw.chromium.launch(channel='chrome',headless=True)
    page=chrome.new_page()
    page.goto((dest/'Tidal-Garden.html').as_uri())
    page.wait_for_function("document.querySelector('#actions').inert===false")
    page.evaluate("""() => {
      document.querySelector('#reset').click()
      document.querySelector('#pause').click()
      document.querySelector('#zoom').click()
      window.out=document.createElement('canvas')
      out.width=900;out.height=1240
    }""")
    with subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','image2pipe','-vcodec','mjpeg','-r','25','-i','-','-an','-vcodec','libx264','-threads','3','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(dest/'garden.mp4')],stdin=subprocess.PIPE) as proc:
        for i in range(375):
            raw=page.evaluate("""i=>{
              const el=s=>document.querySelector(s),v=el('#view')
              if(i===70)el('#zoom').click()
              if(i===125){
                el('#fork').click()
                el('[data-mode=scent]').click()
                const b=v.getBoundingClientRect()
                v.dispatchEvent(new PointerEvent('pointerdown',{clientX:b.left+b.width*.60,clientY:b.top+b.height*.49,isPrimary:true}))
              }
              if(i===245){
                el('#season').value=3
                el('#season').dispatchEvent(new Event('change'))
              }
              el('#step').click()
              el('#step').click()
              const c=out.getContext('2d')
              c.fillStyle='#f6eddc';c.fillRect(0,0,900,1240)
              c.drawImage(v,0,130)
              c.drawImage(el('#nerves'),0,754)
              c.fillStyle='#663e29';c.font='bold 25px Georgia'
              c.fillText('KRAKEN    /    THE TIDAL GARDEN',30,43)
              c.fillText(el('#clock').textContent,755,43)
              c.font='bold 43px Georgia'
              c.fillText(i<70?'A sheltered pool':i<125?'Eight arms in motion':i<245?'A second swimmer':'What changes in the dark?',30,103)
              c.font='bold 30px Georgia'
              c.fillText(i<70?'Six morsels release scent into the tide.':i<125?'Each column follows one arm.':i<245?'Only one twin gets an extra puff of scent.':'Night falls for the solid swimmer only.',30,1147)
              c.font='26px Georgia'
              c.fillText(i<125?el('#vitals').innerText:el('#status').innerText,30,1196)
              return out.toDataURL('image/jpeg',.92).split(',')[1]
            }""",i)
            proc.stdin.write(base64.b64decode(raw))
        proc.stdin.close()
        assert proc.wait()==0
    print(page.inner_text('#clock'),page.inner_text('#status'))
    chrome.close()
