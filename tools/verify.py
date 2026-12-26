import hashlib, pathlib, re, sys, urllib.request, concurrent.futures as cf
DIRS = [(pathlib.Path('mods'), pathlib.Path('..') / 'mods'), (pathlib.Path('resourcepacks'), pathlib.Path('..') / 'resourcepacks')]
bad, skipped, urls = [], [], []
import tomllib
METAFILES = [(f, JARS) for P, JARS in DIRS for f in sorted(P.glob('*.pw.toml'))]
for f, JARS in METAFILES:
    t = f.read_text()
    try: tomllib.loads(t)                      # the installer is strict: one malformed entry stops the whole sync
    except Exception as e: bad.append((f.name, 'INVALID TOML: ' + str(e))); continue
    fn =re.search(r"filename = ['\"](.*)['\"]\s*$", t, re.M).group(1)
    h = re.search(r"^hash = ['\"]([0-9a-f]+)['\"]", t, re.M).group(1)
    fmt = re.search(r"hash-format = ['\"](\w+)['\"]", t).group(1)
    jar = JARS / fn
    if not jar.exists(): bad.append((f.name, 'jar missing: ' + fn)); continue
    d = hashlib.new(fmt, jar.read_bytes()).hexdigest()
    if d != h: bad.append((f.name, 'HASH MISMATCH')); continue
    m = re.search(r"^url = ['\"](.+)['\"]", t, re.M)
    if m: urls.append((f.name, m.group(1)))
    else: skipped.append(f.name)
print(f"hash OK for {len(METAFILES) - len(bad)} of {len(METAFILES)} metafiles; problems: {bad}")
if bad: sys.exit('stopping: fix the problems above before publishing')
print("no direct URL (CurseForge metadata):", [s.replace('.pw.toml','') for s in skipped])
def head(x):
    name, u = x
    try:
        r = urllib.request.Request(u, method='HEAD', headers={'User-Agent': 'modpack-check'})
        return name, urllib.request.urlopen(r, timeout=20).status
    except Exception as e: return name, str(e)[:60]
with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(head, urls))
fails = [r for r in res if r[1] != 200]
print(f"URLs reachable: {len(res) - len(fails)} of {len(res)}; failures: {fails}")
