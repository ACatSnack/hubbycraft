import re, pathlib
# Files under KEEP are copied once and never overwritten on a player's machine.
# Files in SYNCED are inside a KEEP folder but are deliberately shared: the host's value is delivered
# to everyone (they hold only global technical settings; per-player visual settings live in profiles/).
KEEP = ('config/xaero/', 'config/e4mc/', 'config/jei/', 'config/inventoryprofilesnext/', 'config/jade/')
SYNCED = ('config/xaero/minimap/client.cfg', 'config/xaero/world-map/client.cfg')
p = pathlib.Path('index.toml'); t = p.read_text()
blocks = re.split(r'(?m)^(?=\[\[files\]\])', t)
out, added, removed = [], 0, 0
for b in blocks:
    m = re.search(r'file = "([^"]+)"', b)
    if m:
        path = m.group(1)
        want = path.startswith(KEEP) and path not in SYNCED
        has = 'preserve = true' in b
        if want and not has: b = b.rstrip('\n') + '\npreserve = true\n\n'; added += 1
        if has and not want: b = re.sub(r'(?m)^preserve = true\n', '', b); removed += 1
    out.append(b)
p.write_text(''.join(out)); print(f'preserve: +{added} -{removed}')
