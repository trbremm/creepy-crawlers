from latch import *
with torch.no_grad():
 for n in (3,7,11):
    r=Ring(lib.load("relay_avg_s3"),n)
    print(n,[round(float(r.step(torch.tensor([.3 if t==2 else 0.]))[0,-1]),3) for t in range(24)])
