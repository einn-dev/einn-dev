import json, os, sys, urllib.request

def fetch(user):
    q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{contributionLevel weekday}}}}}}'
    req = urllib.request.Request('https://api.github.com/graphql',
        data=json.dumps({'query': q, 'variables': {'u': user}}).encode(),
        headers={'Authorization': 'bearer ' + os.environ['GITHUB_TOKEN']})
    data = json.load(urllib.request.urlopen(req))
    return data['data']['user']['contributionsCollection']['contributionCalendar']['weeks']

LEVEL = {'NONE':'#2e2a5e','FIRST_QUARTILE':'#1d4ed8','SECOND_QUARTILE':'#3b82f6',
         'THIRD_QUARTILE':'#8b5cf6','FOURTH_QUARTILE':'#c4b5fd'}

def draw(weeks):
    step, dur = 15, 30
    cells = []  # in the order the cat visits them
    for x, week in enumerate(weeks):
        days = week['contributionDays']
        for d in (days if x % 2 == 0 else days[::-1]):
            cells.append((20 + x*step, 30 + d['weekday']*step, LEVEL[d['contributionLevel']]))
    n = len(cells)
    w, h = 40 + len(weeks)*step, 150
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           f'<rect width="{w}" height="{h}" rx="12" fill="#14122b"/>']
    for i, (x, y, color) in enumerate(cells):
        t = max(i/n*0.95, 0.001)
        out.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="2" fill="{color}">'
                   f'<animate attributeName="fill" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" '
                   f'values="{color};#2e2a5e" keyTimes="0;{t:.4f}"/></rect>')
    path = 'M' + ' L'.join(f'{x+5} {y+5}' for x, y, _ in cells)
    out.append(f'''<g>
<path d="M-9 5Q-22 4 -18 -10" stroke="#a855f7" stroke-width="4" fill="none" stroke-linecap="round"/>
<path d="M-11 -3L-10 -15L-2 -9ZM11 -3L10 -15L2 -9Z" fill="#a855f7"/>
<ellipse rx="12" ry="10" fill="#a855f7"/>
<circle cx="-4" cy="-2" r="2" fill="#fff"/><circle cx="4" cy="-2" r="2" fill="#fff"/>
<path d="M-2 3L0 5L2 3Z" fill="#f9a8d4"/>
<path d="M-6 3L-16 1M-6 5L-16 7M6 3L16 1M6 5L16 7" stroke="#e9d5ff" stroke-width=".8"/>
<animateMotion dur="{dur}s" repeatCount="indefinite" path="{path}" keyPoints="0;1;1" keyTimes="0;0.95;1" calcMode="linear"/>
</g></svg>''')
    return '\n'.join(out)

os.makedirs('dist', exist_ok=True)
open('dist/cat.svg', 'w').write(draw(fetch(sys.argv[1])))
