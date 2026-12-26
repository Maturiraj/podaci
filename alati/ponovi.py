from preuzmi import *
os.environ['IZVORNI_HTTP']='1'
todo=[u for u in urls if not p.Path('indeks',code(u)+'.json').exists() and u.startswith('http://dokumenti.')]
with cf.ThreadPoolExecutor(12) as pool:
 fs={pool.submit(get,u):u for u in todo}
 for f in cf.as_completed(fs):print(f.result(),fs[f],flush=True)
