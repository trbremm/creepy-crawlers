"""Silent 1x recording from physical frames. No interpolation or replay commands."""
from pathlib import Path
import base64, json, subprocess, sys, time
from playwright.sync_api import sync_playwright
import imageio_ffmpeg

root=Path('docs').resolve()
dest=Path('kraken/results/playground-v1')
scratch=Path(sys.argv[1])
ff=imageio_ffmpeg.get_ffmpeg_exe()
def serve(route):
    url=route.request.url
    if url=='http://garden.local/':
        return route.fulfill(content_type='text/html',body='<script src="/style/pyro.js"></script>')
    if not url.startswith('http://garden.local/'):
        return route.abort()
    path=(root/url.split('/',3)[3]).resolve()
    if not path.is_relative_to(root) or path.suffix not in ('.js','.mjs'):
        return route.abort()
    route.fulfill(path=path,content_type='text/javascript')

with sync_playwright() as pw:
    chrome=pw.chromium.launch(channel='chrome',headless=True)
    page=chrome.new_page()
    page.route('**/*',serve)
    page.goto('http://garden.local/')
    page.evaluate("""async()=>{
      const {artist}=await import('/kraken/garden_art.mjs')
      function canvas(h){const el=document.createElement('canvas');el.width=900;el.height=h;return el}
      const v=canvas(624),n=canvas(336),out=canvas(1040),draw=artist(v,n).draw
      const c=out.getContext('2d')
      window.paint=s=>{
        const w=s.environment
        w.points=()=>w.objects
        const time=s.t/50,u=Math.min(1,Math.max(0,(time-1.6)/3.2),Math.max(0,(35-time)/3))
        const f=u*u*(3-2*u)
        draw(s,null,{plume:true,arm:-1,water:s.water,wide:f<.1,
          camera:{scale:66+f*(s.average?83:153),center:s.center.map(x=>x*f)}})
        c.fillStyle='#f0e2c6';c.fillRect(0,0,900,80)
        c.drawImage(v,0,80);c.drawImage(n,0,704)
        c.fillStyle='#603824';c.font='bold 30px Georgia';c.textAlign='left'
        c.fillText(s.phase,24,49)
        c.textAlign='right';c.font='bold 26px Georgia'
        c.fillText('1x    '+time.toFixed(2)+' s',874,48)
        c.beginPath();c.arc(412,40,9,0,Math.PI*2);c.fillStyle=s.writing?'#c74926':'#957d63';c.fill()
        c.font='bold 24px Georgia';c.textAlign='left';c.fillStyle=s.writing?'#b0331d':'#603824'
        c.fillText((s.writing?'Tuning':'Episodes')+'  '+s.episodes,434,48)
        return out.toDataURL('image/jpeg',.94).split(',')[1]
      }
    }""")
    average='--average' in sys.argv
    movie=scratch/'playground.mp4' if average else dest/'Kraken-1x.mp4'
    cmd=[ff,'-hide_banner','-loglevel','error','-y','-f','image2pipe','-vcodec','mjpeg','-framerate','25','-i','-',
         '-an','-vcodec','libx264','-threads','3','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)]
    active=0
    with (scratch/'frames.jsonl').open() as frames,subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i in range(875):
            row=''
            deadline=time.monotonic()+900
            while not row.endswith('\n'):
                row+=frames.readline()
                if not row.endswith('\n'):
                    if time.monotonic()>deadline: raise TimeoutError(i)
                    time.sleep(.25)
            frame=json.loads(row)
            frame['average']=average
            active+=frame['writing']
            assert frame['t']==2*(i+1)
            raw=base64.b64decode(page.evaluate('s=>window.paint(s)',frame))
            if i in (0,135,350,600,850):
                (scratch/f'check{i}.jpg').write_bytes(raw)
            proc.stdin.write(raw)
            if i%100==0:print(i,flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    assert active==4*frame['episodes']
    chrome.close()
assert imageio_ffmpeg.count_frames_and_secs(str(movie))==(875,35.0)
print(movie, movie.stat().st_size)
