import concurrent.futures, subprocess, sys
def run(arm):
    subprocess.run([sys.executable,'run.py','live',str(arm)],check=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    list(pool.map(run,range(5)))
