#!/usr/bin/env python3
"""Build assets/stats-{dark,light}.svg from live GitHub data.

No token needed: reads the public contribution calendar page and the REST API.
Run by .github/workflows/profile.yml on a schedule so the numbers stay real.
"""
import os, re, json, datetime, urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(HERE, "assets")
USER = os.environ.get("GH_USER", "oghost2250")

THEMES = {
    "dark": dict(bg="#0d1117", l0="#161b22", l1="#4c1d95", l2="#6d28d9", l3="#a855f7",
                 l4="#e9d5ff", text="#c9d1d9", muted="#8b949e", accent="#a855f7",
                 panel="#161b22", border="#30363d"),
    "light": dict(bg="#ffffff", l0="#ebedf0", l1="#ddd6fe", l2="#c4b5fd", l3="#a855f7",
                  l4="#6d28d9", text="#1f2328", muted="#59636e", accent="#7c3aed",
                  panel="#f6f8fa", border="#d0d7de"),
}
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"
UA = {"User-Agent": "profile-readme-builder"}


def get(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def contributions():
    html = get("https://github.com/users/%s/contributions" % USER)
    days = {}
    for m in re.finditer(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html):
        days[m.group(1)] = int(m.group(2))
    counts = {}
    for m in re.finditer(r'for="contribution-day-component-\d+-\d+"[^>]*>([^<]+)</tool-tip>', html):
        txt = m.group(1)
        n = 0 if txt.startswith("No contributions") else int(re.match(r"(\d+)", txt).group(1))
        dm = re.search(r"on ([A-Z][a-z]+ \d+)(?:st|nd|rd|th)?\.", txt)
        counts.setdefault("_list", []).append(n)
    total = sum(counts.get("_list", []))
    if not total:
        m = re.search(r"([\d,]+)\s+contributions", html)
        total = int(m.group(1).replace(",", "")) if m else 0
    return days, total


def repo_stats():
    u = json.loads(get("https://api.github.com/users/%s" % USER))
    repos = json.loads(get("https://api.github.com/users/%s/repos?per_page=100&sort=updated" % USER))
    own = [r for r in repos if not r.get("fork")]
    stars = sum(r.get("stargazers_count", 0) for r in own)
    langs = {}
    for r in own:
        if r.get("language"):
            langs[r["language"]] = langs.get(r["language"], 0) + 1
    return dict(repos=u.get("public_repos", len(repos)), stars=stars,
                followers=u.get("followers", 0), langs=langs)


def svg(theme, days, total, st):
    c = THEMES[theme]
    W = 880
    cw, gap = 12, 3
    cols = 53
    x0 = 0
    head_y = 18
    nums_y = 40
    y0 = 58
    grid_h = 7 * (cw + gap)
    bars_y = y0 + grid_h + 46
    bars_h = 64
    H = bars_y + bars_h + 30
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="GitHub stats">' % (W, H, W, H),
             '<rect width="%d" height="%d" fill="%s"/>' % (W, H, c["bg"]),
             '<style>text{font-family:%s}'
             '.h{opacity:0;animation:hfade .4s ease-out both}'
             '.g{opacity:0;animation:grow .6s ease-out both;transform-box:fill-box;transform-origin:bottom}'
             '.t{opacity:0;animation:fade .5s ease-out both}'
             '.cur{animation:blink 1.1s steps(1,end) infinite}'
             '@keyframes hfade{from{opacity:0}to{opacity:1}}'
             '@keyframes grow{from{opacity:0;transform:scaleY(.02)}to{opacity:1;transform:scaleY(1)}}'
             '@keyframes fade{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:translateY(0)}}'
             
             '@keyframes blink{0%%,49%%{opacity:1}50%%,100%%{opacity:0}}'
             '</style>' % MONO,
             '<text class="t" x="0" y="%d" font-size="14" fill="%s" style="animation-delay:.05s">omar@shadowlabs ~ %% stats</text>' % (head_y, c["accent"]),
             '<rect class="cur" x="%d" y="%d" width="9" height="15" fill="%s"/>' % (int(len("omar@shadowlabs ~ % stats") * 8.4) + 6, head_y - 11, c["accent"]),
             '<text class="t" x="0" y="%d" font-size="14" fill="%s" style="animation-delay:.3s">%d contributions in the last year &#183; %d public repos &#183; %d stars &#183; %d followers</text>'
             % (nums_y, c["text"], total, st["repos"], st["stars"], st["followers"]),
             '<text x="%d" y="%d" font-size="12" fill="%s" text-anchor="end">updated %s</text>'
             % (W - 8, nums_y, c["muted"], datetime.date.today().strftime("%d %b %Y"))]
    dates = sorted(days)
    if dates:
        first = datetime.date.fromisoformat(dates[0])
        for d in dates:
            day = datetime.date.fromisoformat(d)
            col = (day - first).days // 7
            row = day.weekday()
            if col >= cols:
                continue
            parts.append('<rect class="h" x="%d" y="%d" width="%d" height="%d" rx="2" fill="%s" style="animation-delay:%.2fs"/>'
                         % (x0 + col * (cw + gap), y0 + row * (cw + gap), cw, cw, c["l%d" % days[d]],
                            0.35 + col * 0.014 + row * 0.006))
    per_month = {}
    for d in days:
        per_month.setdefault(d[:7], 0)
    months = sorted(per_month)[-12:]
    vals = st.get("month_counts") or {}
    mx = max([vals.get(m, 0) for m in months] + [1])
    bw = 44
    step = 60
    for i, m in enumerate(months):
        v = vals.get(m, 0)
        h = int(bars_h * v / mx) if v else 2
        bx = x0 + i * step
        parts.append('<rect class="g" x="%d" y="%d" width="%d" height="%d" rx="3" fill="%s" style="animation-delay:%.2fs"/>'
                     % (bx, bars_y + bars_h - h, bw, h, c["l3"] if v else c["l0"], 1.05 + i * 0.05))
        parts.append('<text class="t" x="%d" y="%d" font-size="11" fill="%s" style="animation-delay:%.2fs">%s</text>'
                     % (bx, bars_y + bars_h + 15, c["muted"], 1.1 + i * 0.05, m[5:] + "/" + m[2:4]))
        if v:
            parts.append('<text x="%d" y="%d" font-size="11" fill="%s">%d</text>'
                         % (bx, bars_y + bars_h - h - 5, c["muted"], v))
    parts.append("</svg>")
    return "\n".join(parts)


def main():
    days, total = contributions()
    st = repo_stats()
    # per-month contribution counts from the tooltips
    html = get("https://github.com/users/%s/contributions" % USER)
    month_counts = {}
    for m in re.finditer(r'for="contribution-day-component-(\d+)-(\d+)"[^>]*>([^<]+)</tool-tip>', html):
        txt = m.group(3)
        n = 0 if txt.startswith("No contributions") else int(re.match(r"(\d+)", txt).group(1))
        dm = re.search(r"on ([A-Z][a-z]+) (\d+)(?:st|nd|rd|th)?\.", txt)
        if not dm:
            continue
        mon = datetime.datetime.strptime(dm.group(1), "%B").month
        year = datetime.date.today().year
        if mon == 12 and datetime.date.today().month == 1:
            year -= 1
        key = "%04d-%02d" % (year, mon)
        month_counts[key] = month_counts.get(key, 0) + n
    st["month_counts"] = month_counts
    os.makedirs(ASSETS, exist_ok=True)
    for theme in ("dark", "light"):
        open(os.path.join(ASSETS, "stats-%s.svg" % theme), "w").write(svg(theme, days, total, st))
    print("stats:", total, "contributions;", st)


if __name__ == "__main__":
    main()
