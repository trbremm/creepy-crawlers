"""Draw recorded physical ink. Overlay only the current gaze and nib positions."""
import base64
import sys
from playwright.sync_api import sync_playwright
from .gaze import HOME, load
from .sketch_plate import sheet


def render(browser):
    rows=load("roving-29")["rows"]
    row=rows[6]
    page=browser.new_page(offline=True)
    canvas=page.evaluate("""row=>{
      const c=document.createElement("canvas"),g=c.getContext("2d");
      c.width=820;c.height=984;
      g.fillStyle="#f2e3c5";g.fillRect(0,0,c.width,c.height);
      const text=(s,x,y,color,font)=>{g.fillStyle=color;g.font=font;g.fillText(s,x,y);};
      const ink="#342838",teal="#006966",red="#ab3b1b";
      text("The wandering eye",27,46,ink,"bold 34px Georgia");
      text("Pen tip",590,42,red,"bold 19px Arial");
      text("Eye",720,42,teal,"bold 19px Arial");
      const dot=(x,y)=>{g.beginPath();g.arc(x,y,7,0,Math.PI*2);g.fillStyle=red;g.fill();};
      dot(570,35);g.strokeStyle=teal;g.lineWidth=3;g.strokeRect(692,27,17,15);
      const titles=["Nine strokes down","The left side fades","Check the top","Find the gap","Return the pen","Finish the rock"];
      [8,9,10,11,12,17].forEach((t,j)=>{
        const e=row.events[t],x=20+397*(j%2),y=73+299*Math.floor(j/2);
        const last=row.events.slice(0,t+1).filter(a=>["ink","retry"].includes(a.kind)).at(-1);
        const nib=row.moves[last.index];
        g.fillStyle="#fff6e3";g.fillRect(x,y,383,282);
        g.save();g.translate(x+47,y+8);
        e.paper.forEach((v,i)=>{
          if(!v)return;
          g.fillStyle=v===1?"#302438":"#584b51";
          g.fillRect(i%24*12,Math.floor(i/24)*12,12,12);
        });
        if(e.kind==="look"){
          const m=row.moves[e.index];
          g.strokeStyle=teal;g.lineWidth=3;
          g.strokeRect(m.i%24*12-4,Math.floor(m.i/24)*12-4,12*(1+4*m.dx)+8,12*(1+4*m.dy)+8);
        }
        dot((nib.i%24+4*nib.dx+.5)*12,(Math.floor(nib.i/24)+4*nib.dy+.5)*12);
        g.restore();
        text(titles[j],x+16,y+241,ink,"bold 22px Georgia");
        text((17-e.left)+" of 17 spent",x+16,y+266,"#665046","17px Arial");
      });
      return c.toDataURL();
    }""",row)
    (HOME/"gaze-path.png").write_bytes(base64.b64decode(canvas.split(",")[1]))
    page.close()
    sheet(browser,[(name,rows[i]["paper"]) for name,i in
                   [("Tip only",9),("Returns swapped",7),("16 units",8),("17 units",6)]],"gaze-cost")
    sheet(browser,[(label,row["events"][j]["paper"]) for label,j in
                   [("Before",8),("Faded",9),("Repaired",12),("Finished",17)]],"gaze-ink")


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        render(browser)
        browser.close()
