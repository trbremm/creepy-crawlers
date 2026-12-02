import json,sys
for l in sys.stdin:
    d=json.loads(l); print(d["mode"],"hard",d.get("hard"),"gate",d.get("gate"),"noise",d.get("noise"),"seed",d["seed"],d["secs"]); [print(" ",k,{t:(round(v["random"],2),round(v.get("bit",0),4),round(v["chain"],2)) for t,v in d[k].items()}) for k in d if k[0]=="n" and k[1:].isdigit()]
