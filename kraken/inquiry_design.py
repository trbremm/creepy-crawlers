"""Cross-fit predictive contacts on the separate all-port survey."""
from inquiry_screen import data, folder, np, json, rows


def margin(train, test, targets, ports):
    train,test=[a[np.isin(a[:,0],targets)] for a in (train,test)]
    if len(ports)==4:
        ix=np.array(ports)+[1,1,9,9]
        def signals(a):return a[:,ix]
        grid=np.arange(0,320,5)
    else:
        grid=np.arange(-200,201,8)
        ix=np.array(ports[:2])+1
        def signals(a):
            u,v,w,z=ports[2:]
            return np.column_stack([a[:,ix],a[:,9+u]-a[:,9+v],a[:,9+w]-a[:,9+z]])
    x=signals(test)
    costs=[]
    means=[]
    variances=[]
    for target in targets:
        group=signals(train[train[:,0]==target])
        center=group.mean(0)
        cov=np.cov(group.T)+4*np.eye(4)
        inv=np.linalg.inv(cov[:2,:2])
        dx=x[:,:2]-center[:2]
        costs.append((dx@inv*dx).sum(1)-np.log(np.linalg.det(inv)))
        means.append(center[2:]+dx@inv@cov[:2,2:])
        variances.append((cov[2:,2:]-cov[2:,:2]@inv@cov[:2,2:]).diagonal())
    d=np.array(costs).T
    m=np.stack(means,1)
    v=np.array(variances)
    mass=np.exp((d.min(1,keepdims=True)-d)/2)
    mass/=mass.sum(1,keepdims=True)
    # Coarser quadrature for layout screening only.
    z=-.5*(grid-m[...,None])**2/v[...,None]
    bins=np.exp(z-z.max(3,keepdims=True))
    bins/=bins.sum(3,keepdims=True)
    values=(mass[:,:,None,None]*bins).max(1).sum(2)-mass.max(1,keepdims=True)-.1
    choices=values.argmax(1)
    buy=values.max(1)>0
    labels=np.searchsorted(targets,test[:,0])
    before=(d.argmin(1)==labels)
    after=(d[:,:,None]+(x[:,None,2:]-m)**2/v+np.log(v)).argmin(1)==labels[:,None]
    def score(ask,j):
        return float(np.mean(np.where(ask,after[np.arange(len(x)),j],before)-.1*ask))
    s=score(buy,choices)
    controls=[before.mean(),score(buy,1-choices)]+[score(a,j) for a in (True,buy) for j in (0,1)]
    expected=float(values.max(1).clip(min=0).mean()-values.clip(min=0).mean(0).max())
    return float(s-max(controls)),expected


a,b=np.split(data,2)
if __name__=="__main__":
    for r in rows:
        r['cross'],r['predicted']=zip(*(margin(x,y,r['targets'],r['ports']) for x,y in ((a,b),(b,a))))
    rows.sort(key=lambda r:-min(r['cross']))
    (folder/'design.json').write_text(json.dumps(rows,indent=2)+'\n')
    for r in rows[:4]:print(r['targets'],r['ports'],r['cross'])
