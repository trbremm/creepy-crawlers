import concurrent.futures, subprocess, sys
def run(arm):
    subprocess.run([sys.executable,'run.py','live',arm,'middle'],check=True)
if __name__=='__main__':
    arms=['straight','geometric']+[f'{arm}-{i}' for arm in ('constant','divide','pascal4','ring4','sphere4','equal4') for i in (1,2,3)]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        list(pool.map(run,arms))
