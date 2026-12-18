"""Check both views from the generated offline wing studio."""
import base64
import struct
import sys
import zlib
from playwright.sync_api import sync_playwright
from .escher_time import ROOT


def animation(frames):
    """Package intact browser PNG streams as a looping APNG."""
    def chunk(tag,data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data))
    header=frames[0][16:29]
    out=bytearray(frames[0][:8]+chunk(b"IHDR",header))
    out+=chunk(b"acTL",struct.pack(">II",len(frames),0))
    seq=0
    for i,frame in enumerate(frames):
        assert frame[16:29]==header
        ms=1200 if i==len(frames)-1 else 85
        out+=chunk(b"fcTL",struct.pack(">I",seq)+header[:8]+struct.pack(">IIHHBB",0,0,ms,1000,0,int(i>0)))
        seq+=1
        pos=8
        while pos<len(frame):
            n,tag=struct.unpack_from(">I4s",frame,pos)
            if tag==b"IDAT":
                data=frame[pos+8:pos+8+n]
                out+=chunk(b"fdAT",struct.pack(">I",seq)+data) if i else chunk(tag,data)
                seq+=int(i>0)
            pos+=12+n
    return out+chunk(b"IEND",b"")


def check(browser,width):
    page=browser.new_page(offline=True,viewport=dict(width=width,height=950))
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.set_default_timeout(40000)
    page.goto((ROOT/"docs/argiope/play.escher-wings.html").as_uri())
    assert not errors,errors
    assert "predicted ink cells" in page.inner_text("#reading") or "surviving evidence" in page.inner_text("#reading")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    def image():
        return page.locator("#journey").evaluate("c=>c.toDataURL()")
    def count(n):
        assert page.inner_text("#probes").endswith(f"{n} possible"),page.inner_text("#probes")
    count(1)
    first=image()
    page.select_option("#side",index=1)
    count(1)
    assert image()!=first
    page.select_option("#side",index=0)
    assert image()==first
    page.select_option("#loops",index=1)
    count(4)  # two indistinguishable pairs still fit these three probes
    assert page.is_disabled("#playPen")
    page.select_option("#shutter",index=1)
    count(1)
    page.select_option("#loops",index=0)
    page.select_option("#shutter",index=0)
    page.click("#playPen")
    page.wait_for_function("Number(document.querySelector('#tickPen').value)>19")
    page.click("#playPen")
    assert image()!=first
    page.locator("#tickPen").fill("18")
    assert image()==first and not errors,errors
    if width==1240:
        # Encode only changes from the previous canvas for phone playback.
        encoded=page.locator("#journey").evaluate("""c=>{
          const slider=document.getElementById('tickPen');
          const canvas=document.createElement('canvas');
          const w=canvas.width=c.width,h=canvas.height=c.height;
          const out=canvas.getContext('2d'), ctx=c.getContext('2d');
          let previous;
          return Array.from({length:Number(slider.max)+1},(_,t)=>{
            slider.value=t;slider.dispatchEvent(new Event('input'));
            const next=ctx.getImageData(0,0,w,h);
            const rgba=new Uint32Array(next.data.buffer), now=rgba.slice();
            if(previous)for(let k=0;k<rgba.length;k++)if(rgba[k]===previous[k])rgba[k]=0;
            previous=now;
            out.putImageData(next,0,0);
            return canvas.toDataURL().split(',')[1];
          });
        }""")
        frames=list(map(base64.b64decode,encoded))
        assert len(frames)==75
        (ROOT/"escher/time/proof.png").write_bytes(base64.b64decode(first.split(",")[1]))
        (ROOT/"escher/time/journey.png").write_bytes(animation(frames))
    page.close()
    print(width,"passed")


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser,width)
        browser.close()
