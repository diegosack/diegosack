from datetime import datetime,timezone,timedelta
from collections import Counter
import os,json,urllib.request
def api(path):
    req=urllib.request.Request('https://api.github.com/'+path,headers={'Authorization':'Bearer '+os.environ['GH_TOKEN']})
    return json.load(urllib.request.urlopen(req,timeout=30))
def render(times,repos):
    days=Counter(datetime.fromisoformat(x.replace('Z','+00:00')).astimezone(timezone.utc).date() for x in times)
    def write(name,h,s):
        open('assets/'+name+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" font-family="DejaVu Sans,sans-serif" font-weight="bold" fill="white"><rect width="900" height="{h}" rx="19" fill="#100c32"/>'+s+'</svg>')
    s='<text x="30" y="37" font-size="21" fill="#a3ffff">MATCH REPORT   /   @diegosack</text>'
    for i,(v,l,c) in enumerate([(len(times),'КОММИТЫ ≤ 100','#70faff'),(len(days),'ДНЕЙ','#ff8af9'),(repos,'РЕПО','#ffe466')]):
        s+=f'<g transform="translate({30+i*289} 53)"><path fill="{c}" d="M12 0H268L256 98H0Z"/><text x="134" y="55" font-size="50" text-anchor="middle" fill="#140d38">{v}</text><text x="134" y="83" font-size="20" text-anchor="middle" fill="#140d38">{l}</text></g>'
    write('wrapped',178,s)
    end=max(days, default=datetime.now(timezone.utc).date())
    visible=sum(end-timedelta(days=83)<=d<=end for d in days)
    pts=[]
    s=''
    for i in range(84):
        d=end-timedelta(days=83-i)
        x=40+41*(i%21 if i//21%2==0 else 20-i%21)
        y=36+i//21*41
        n=days[d]
        color='#272451' if not n else '#00fadb' if n<4 else '#ff5af5'
        if n:pts.append((x,y))
        s+=f'<rect x="{x-15}" y="{y-15}" width="30" height="30" rx="6" fill="{color}"><title>{d} · {n}</title>'
        if n:s+=f'<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;{len(pts)/(visible+2):.5f};{(len(pts)+.18)/(visible+2):.5f};.98;1" dur="12s" repeatCount="indefinite"/>'
        s+='</rect>'
    path=';'.join(f'{x} {y}' for x,y in [(-20,36)]+pts+[(930,159),(950,159)])
    for i in range(6,-1,-1):
        s+=f'<g transform="translate(-30 0)"><animateTransform attributeName="transform" type="translate" values="{path}" dur="12s" begin="{i*.085}s" repeatCount="indefinite"/><circle r="{17-i}" fill="{["#ffe861","#ffbc49","#ff8f61","#ff6084","#ef48cf","#b556ff","#744bff"][i]}"/>'
        if not i:s+='<path stroke="#110927" stroke-width="5" d="M-6 -7v8M6 -7v8"/>'
        s+='</g>'
    write('snake',196,s)
if __name__=='__main__':
    items=api('search/commits?q=author:diegosack+user:diegosack&sort=author-date&order=desc&per_page=100')['items']
    if not items:
        raise RuntimeError("Empty commit search. Keeping previous results.")
    render([x['commit']['author']['date'] for x in items if not x["repository"]["private"]],api('users/diegosack')['public_repos'])
