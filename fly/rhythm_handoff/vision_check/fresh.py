import concurrent.futures, subprocess, sys
def run(seed):
    subprocess.run([sys.executable,'run.py','fresh',str(seed)],check=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    list(pool.map(run,[1,2,3]))
