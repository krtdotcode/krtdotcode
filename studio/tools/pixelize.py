"""Pre-pixelize vector icons onto a coarse grid (dev-time tool, needs a local Chrome).

The profile draws every icon as pixel boxes so all of them share one pixel density. Rasterizing
arbitrary SVG paths needs a real renderer, so this runs once in headless Chrome (canvas, non-zero
fill, the same as browsers) and stores the result in assets/pixel-icons.json. The daily build only
reads that JSON, so CI never needs a browser.

    python studio/tools/pixelize.py            # after adding an icon to STACK_ICONS or GLYPHS
"""
import json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
OUT = os.path.join(ASSETS, "pixel-icons.json")

# Simple Icons (24x24 fill paths) pixelized on an 18x18 grid: the 05 stack section
STACK_ICONS = ["python", "numpy", "pandas", "scikitlearn", "tensorflow", "pytorch", "jupyter", "googlecolab"]

# Hand-drawn 32x32 stroke glyphs pixelized on a 16x16 grid: the research pipeline
GLYPHS = {
    "doc": '<path d="M9 4h10l6 6v18H9z"/><path d="M19 4v6h6"/><path d="M12 22c2-4 3-4 4-1.5s2 2 3-1 2-2.5 3.5-.5"/>',
    "detect": '<path d="M4 11V4h7M21 4h7v7M28 21v7h-7M11 28H4v-7"/><path d="M10 18c2-4 3-4 4-1.5s2 2 3-1 2-2.5 3.5-.5"/>',
    "denoise": '<path d="M16 4v24"/><path d="M6 8h2M10 12h2M5 16h2M9 20h2M6 24h2M11 6h1"/><path d="M19 18c1.5-3.5 2.5-3.5 3.5-1.2s1.5 1.8 2.5-.8"/>',
    "caps": '<rect x="3" y="10" width="11" height="12"/><rect x="18" y="10" width="11" height="12"/><path d="M14 16h4M8 16l3-3M23 16l3-3"/>',
    "chain": '<rect x="2" y="11" width="8" height="10"/><rect x="12" y="11" width="8" height="10"/><rect x="22" y="11" width="8" height="10"/>',
    "qr": '<rect x="4" y="4" width="10" height="10"/><rect x="18" y="4" width="10" height="10"/><rect x="4" y="18" width="10" height="10"/><path d="M18 23l3 3 6-6"/>',
}

JS = r"""
function px(n, draw){const cv=document.createElement('canvas');cv.width=cv.height=n;const x=cv.getContext('2d');draw(x,n);
 const d=x.getImageData(0,0,n,n).data;const rows=[];for(let j=0;j<n;j++){let r='';for(let i=0;i<n;i++)r+=d[(j*n+i)*4+3]>110?'1':'0';rows.push(r)}return rows}
const out={};
for(const [k,p] of Object.entries(FILLS)) out[k]={n:18,px:px(18,(x,n)=>{x.scale(n/24,n/24);x.fill(new Path2D(p))})};
for(const [k,s] of Object.entries(STROKES)) out[k]={n:16,px:px(16,(x,n)=>{const v=new DOMParser().parseFromString('<svg xmlns="http://www.w3.org/2000/svg">'+s+'</svg>','image/svg+xml');
 x.scale(n/32,n/32);x.lineWidth=2.6;x.lineJoin='miter';v.documentElement.querySelectorAll('*').forEach(e=>{let p;
 if(e.tagName=='rect'){p=new Path2D();p.rect(+e.getAttribute('x'),+e.getAttribute('y'),+e.getAttribute('width'),+e.getAttribute('height'))}else p=new Path2D(e.getAttribute('d'));x.stroke(p)})})};
document.getElementById('out').textContent=JSON.stringify(out);
"""

def chrome():
    for c in (os.environ.get("CHROME"), shutil.which("chrome"), shutil.which("google-chrome"),
              r"C:\Program Files\Google\Chrome\Application\chrome.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if c and os.path.exists(c): return c
    sys.exit("Chrome not found; set CHROME=/path/to/chrome")

def main():
    fills = {}
    for k in STACK_ICONS:
        svg = open(os.path.join(ASSETS, "icons", f"{k}.svg"), encoding="utf-8").read()
        fills[k] = re.search(r'<path d="([^"]+)"', svg).group(1)
    page = ("<!doctype html><meta charset=utf-8><pre id=out></pre><script>"
            f"const FILLS={json.dumps(fills)},STROKES={json.dumps(GLYPHS)};{JS}</script>")
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, "p.html"); open(f, "w", encoding="utf-8").write(page)
        dom = subprocess.run([chrome(), "--headless=new", "--disable-gpu", f"--user-data-dir={os.path.join(tmp, 'prof')}",
                              "--dump-dom", "file:///" + f.replace("\\", "/")], capture_output=True, text=True, encoding="utf-8").stdout
    data = json.loads(re.search(r'<pre id="out">(.*?)</pre>', dom, re.S).group(1).replace("&quot;", '"'))
    json.dump(data, open(OUT, "w"), indent=0, sort_keys=True)
    print(f"wrote {len(data)} icons -> {os.path.relpath(OUT)}")

if __name__ == "__main__":
    main()
