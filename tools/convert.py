import re, sys, pathlib
from urllib.parse import quote
def enc(u):                                                       # spaces and non-ASCII (e.g. the section sign in LowOnFire's file name)
    return quote(u, safe="/:%?&=+@!$'()*,;~-._")
src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
n = 0
for f in sorted(src.glob('*.pw.toml')):
    out = []
    skipping = False                                              # inside a multi-line Prism-only array
    for line in f.read_text().splitlines():
        if skipping:
            skipping = ']' not in line
            continue
        if line.startswith('x-prismlauncher-'):                   # Prism-only keys (may span several lines)
            skipping = '[' in line and ']' not in line
            continue
        if re.match(r"side\s*=", line): line = "side = 'both'"    # Modrinth side flags are unreliable here
        if re.match(r"url\s*=\s*''", line): continue              # empty url on CurseForge metadata entries
        if line.startswith('url = '): line = re.sub(r"(url = ')(.*)(')", lambda m: m.group(1) + enc(m.group(2)) + m.group(3), line)
        out.append(line)
    (dst / f.name).write_text('\n'.join(out) + '\n'); n += 1
print(n, 'metafiles written')
