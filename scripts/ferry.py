"""Draw a night ferry crossing the public GitHub contribution calendar."""
import json
import os
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount contributionLevel}}}}}}"""
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]


def calendar():
    request = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": os.environ["OWNER"]}}).encode(),
        headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"], "Content-Type": "application/json"},
    )
    with urlopen(request, timeout=30) as response:
        return json.load(response)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def render(data):
    weeks = [w["contributionDays"] for w in data["weeks"]]
    if not 51 <= len(weeks) <= 54:
        raise ValueError("Incomplete calendar")
    total = data["totalContributions"]
    width = 16 * len(weeks) + 96
    parts = [f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 248" role="img">
<title>{total} contributions in the last year · Night ferry</title>
<defs>
  <linearGradient id="sky" x2="0" y2="1">
    <stop stop-color="#0a1530"/><stop offset=".4" stop-color="#264568"/>
    <stop offset=".401" stop-color="#102e50"/><stop offset="1" stop-color="#081b37"/>
  </linearGradient>
  <radialGradient id="glow"><stop stop-color="#ffe29a" stop-opacity=".6"/><stop offset="1" stop-color="#ffe29a" stop-opacity="0"/></radialGradient>
</defs>
<rect width="100%" height="100%" rx="14" fill="url(#sky)"/>
<g fill="#b3d9ec">"""]
    add = parts.append
    for i in range(52):
        x, y = 340 + (i * 137 % 570), 8 + (i * 73 % 56)
        add(f'<rect x="{x}" y="{y}" width="2" height="2" opacity="{.3 + i % 4 * .2:.1f}"/>')
    add(f"""</g>
<g font-family="monospace">
<text x="33" y="36" fill="#ffdf9a" font-size="13" letter-spacing="3">NIGHT FERRY</text>
<text x="32" y="65" fill="#e8f7ff" font-size="20">{total} contributions · 1 year</text>
</g>
<circle cx="713" cy="43" r="43" fill="url(#glow)"/>
<circle cx="713" cy="43" r="17" fill="#ffe8ad"/>
<path fill="#183352" d="M0 99v-9h90v-5h55v5h50v4h143v-6h27v-5h42v-8h47v5h39v7h35v6h68v6Z"/>
<path fill="#102a47" d="M0 100v-5h250v-4h26v-6h35v5h51v5h96v5ZM755 100v-7h31v-6h48v-9h54v5h56v17Z"/>
<g transform="translate(861 38)">
<path fill="#ffdc89" opacity=".15" d="M0 9L-120 29V10Z"/>
<circle cy="9" r="26" fill="url(#glow)"/>
<path fill="#e1f2eb" d="M-5 15h10l4 36H-9Z"/>
<path fill="#ee8866" d="M-6 24H6l1 9H-7ZM-9 4L0-3L9 4Z"/>
<path fill="#ffda78" d="M-5 5H5V13H-5Z"/>
<path stroke="#081d38" stroke-width="3" d="M-9 15H9M-8 4H8"/>
</g>
<g font-family="monospace" font-size="12" fill="#a8c6dc">""")
    times = [0]
    for days in weeks:
        times.append(times[-1] + 1 + sum(d["contributionCount"] > 0 for d in days))
    frames = ["0%{transform:translate(-40px,166px)}"]
    lights = []
    last_label = -5
    for i, days in enumerate(weeks):
        x = 48 + i * 16
        t = 4 + 88 * times[i] / times[-1]
        peak = max(days, key=lambda d: d["contributionCount"])
        row = peak["weekday"] if peak["contributionCount"] else [3, 3, 2, 2, 2, 3, 3, 4, 4, 4][i % 10]
        frames.append(f"{t:.3f}%{{transform:translate({x}px,{119 + row * 16}px)}}")
        for day in days:
            y = 119 + day["weekday"] * 16
            level = LEVELS.index(day["contributionLevel"])
            if (i == 0 or day["date"].endswith("-01")) and i - last_label >= 3:
                month = date.fromisoformat(day["date"]).strftime("%b")
                add(f'<text x="{x-6}" y="237">{month}</text>')
                last_label = i
            add(f'<rect x="{x-6}" y="{y-6}" width="12" height="12" rx="2" class="l{level}"><title>{day["date"]}: {day["contributionCount"]}</title></rect>')
            if level:
                lights.append(f'<g transform="translate({x} {y})"><path class="spark" style="animation-delay:{t * .20:.3f}s" d="M0-9L2-2L7 0L2 2L0 9L-2 2L-7 0L-2-2Z"/></g>')
    frames.append(f"96%,100%{{transform:translate({width+45}px,166px)}}")
    add('</g><style>')
    add('@keyframes sail{' + ''.join(frames) + '}')
    add(""" .l0{fill:#1b3d5d}.l1{fill:#3da9aa}.l2{fill:#55dbbd}.l3{fill:#c5ef96}.l4{fill:#ffcd68}
#boat{animation:sail 20s linear infinite}
.spark{fill:#ffe49b;opacity:0;animation:light 20s ease-out infinite}
@keyframes light{0%,100%{opacity:0}1%{opacity:1;transform:translateY(0)}8%,99%{opacity:0;transform:translateY(-34px)}}
@media(prefers-reduced-motion:reduce){#boat,.spark{animation:none}}
</style>
<g id="boat" transform="translate(420 165)">
<path stroke="#a3f7ef" stroke-width="2" d="M-44 9h21m-10 4h24m-42 1h9"/>
<path stroke="#071c37" stroke-width="3" fill="#f1faf4" d="M-18 3V-8h7v-9H7v9h9V3Z"/>
<path stroke="#f27f59" stroke-width="3" d="M-5-18v-6h7"/>
<path stroke="#124063" stroke-width="4" stroke-dasharray="4 3" d="M-15-3H14M-8-12H6"/>
<path fill="#ffcc73" d="M0-14h5v4H0Z"/>
<path fill="#f4835d" stroke="#071c37" stroke-width="2" d="M-23 1H24L15 10H-17Z"/>
<path stroke="#fff4c8" stroke-width="2" d="M-17 4H17"/>
</g>""")
    parts.extend(lights)
    add('</svg>')
    return '\n'.join(parts)


if __name__ == "__main__":
    Path("ferry.svg").write_text(render(calendar()), encoding="utf-8")
