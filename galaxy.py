import json, math, os, random, urllib.request
from collections import Counter
from html import escape

USER = os.getenv("GH_USER") or "rohit9797"
COLORS = {"HTML": "#e34c26", "CSS": "#8e4ec6", "JavaScript": "#f1e05a", "Python": "#3b8ec2",
          "TypeScript": "#3178c6", "Java": "#b07219", "PHP": "#777bb4"}

def get_repos():
    headers = {"User-Agent": "galaxy"}
    if os.getenv("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    url = f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed"
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=headers)))

def build(repos):
    random.seed(7)
    color = lambda lang: COLORS.get(lang, "#9aa4c7")
    langs = Counter(r["language"] for r in repos if r["language"])
    total = sum(langs.values()) or 1
    top = langs.most_common(4)
    stars = sum(r["stargazers_count"] for r in repos)
    cx, cy, tilt, spin = 600, 200, 0.6, 80
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="400" viewBox="0 0 880 400" font-family="Segoe UI,Arial,sans-serif">',
         '<style>.t{animation:t 3s ease-in-out infinite}@keyframes t{50%{opacity:.15}}</style>',
         '<rect width="880" height="400" rx="20" fill="#070b1d" stroke="#4c56a8"/>']
    for _ in range(90):  # twinkling background
        o.append(f'<circle class="t" style="animation-delay:-{random.random()*3:.1f}s" cx="{random.randint(10,870)}" cy="{random.randint(10,390)}" r="{random.choice([.6,.9,1.3])}" fill="#aab4ff"/>')
    # spiral arms: one per language, rotating
    o.append(f'<g transform="translate({cx} {cy}) scale(1 {tilt})"><g>')
    arms = [l for l, _ in top] or ["Other"]
    while len(arms) < 4:
        arms.append(arms[0])
    for a, lang in enumerate(arms):
        for i in range(75):
            d = 25 + i * 3.1
            ang = a * math.tau / 4 + i * 0.045 + random.uniform(-.12, .12)
            o.append(f'<circle cx="{d*math.cos(ang):.1f}" cy="{d*math.sin(ang):.1f}" r="{random.uniform(1,2.6):.1f}" fill="{color(lang)}" opacity="{.85-i/150:.2f}"/>')
    o.append(f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{spin}s" repeatCount="indefinite"/></g></g>')
    o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="42" ry="24" fill="#7d8cff" opacity=".2"/><circle class="t" cx="{cx}" cy="{cy}" r="5" fill="#fff"/>')
    # repositories orbit the centre; names stay upright
    shown = sorted(repos, key=lambda r: -r["stargazers_count"])[:8]
    for i, r in enumerate(shown):
        rx = 60 + i * 20
        ry = rx * tilt
        path = f"M{cx+rx} {cy}a{rx} {ry} 0 1 1 {-2*rx} 0a{rx} {ry} 0 1 1 {2*rx} 0"
        size = 4 + min(r["stargazers_count"], 6)
        c = color(r["language"])
        o.append(f'<g><circle r="{size+4}" fill="{c}" opacity=".3"/><circle r="{size}" fill="{c}"/><circle r="1.5" fill="#fff"/>'
                 f'<text x="{size+6}" y="4" font-size="11" font-weight="600" fill="#e6e9ff">{escape(r["name"][:16])} ★ {r["stargazers_count"]}</text>'
                 f'<animateMotion path="{path}" dur="{spin}s" begin="-{spin*((i*0.618)%1):.1f}s" repeatCount="indefinite"/></g>')
    o.append(f'<text x="35" y="55" font-size="11" letter-spacing="3" fill="#7d8cff">REPO GALAXY</text>'
             f'<text x="35" y="90" font-size="28" font-weight="800" fill="#fff">@{escape(USER)}</text>'
             f'<text x="35" y="118" font-size="13" fill="#aab4ff">{stars} stars · {len(repos)} repositories</text>')
    for i, (lang, n) in enumerate(top):
        y = 260 + i * 24
        o.append(f'<circle cx="40" cy="{y-4}" r="5" fill="{color(lang)}"/><text x="53" y="{y}" font-size="12" font-weight="600" fill="#fff">{escape(lang)}</text>'
                 f'<text x="200" y="{y}" font-size="11" text-anchor="end" fill="#aab4ff">{n*100/total:.0f}%</text>')
    return "".join(o) + "</svg>"

if __name__ == "__main__":
    with open("galaxy.svg", "w", encoding="utf-8") as f:
        f.write(build(get_repos()))
