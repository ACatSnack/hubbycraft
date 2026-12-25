import re, pathlib
p = pathlib.Path('index.toml'); t = p.read_text()
keep = ('config/xaero/', 'config/e4mc/', 'config/jei/', 'config/inventoryprofilesnext/', 'config/jade/')
blocks = re.split(r'(?m)^(?=\[\[files\]\])', t)
out, n = [], 0
for b in blocks:
    m = re.search(r'file = "([^"]+)"', b)
    if m and m.group(1).startswith(keep) and 'preserve' not in b:
        b = b.rstrip('\n') + '\npreserve = true\n\n'; n += 1
    out.append(b)
p.write_text(''.join(out)); print(n, 'files marked preserve')
