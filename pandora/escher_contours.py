"""Freeze four performances from the existing pen for the contour composer."""
import json
from .escher_atelier import HOME, DIR, perform, read

if __name__=="__main__":
    names = ("line","bow","loop","wave")
    marks = perform(read(DIR/"11.json"),[dict(cue=i) for i in range(len(names))])
    data = dict(zip(names,marks,strict=True))
    target = HOME.parent/"docs/escher/marks.js"
    target.write_text("// python -m pandora.escher_contours\nconst penMarks="+
                      json.dumps(data,separators=(",",":"))+";\n",encoding="utf8",newline="\n")
