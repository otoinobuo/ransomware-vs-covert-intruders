import sys, json, glob, random, os, re
ROOT="/Users/otoinobuo/work/ransom-actors-paper"
sys.path.insert(0, ROOT+"/r1")
from build_chunks import clean, CUT
SEED=20261204
# ---- A
idx=json.load(open(ROOT+"/r1/chunks/index.json"))
byid={x['id']:x for x in idx}
coded={}
for f in sorted(glob.glob(ROOT+"/r1/coded/out_*.jsonl")):
    for l in open(f,encoding="utf-8"):
        r=json.loads(l); coded[r['id']]=r
print("coded ids",len(coded),"not in index",len(set(coded)-set(byid)),"index not coded",len(set(byid)-set(coded)))
blocks={}
for c in sorted({x['chunk'] for x in idx}):
    lines=open(f"{ROOT}/r1/chunks/chunk_{c:03d}.txt",encoding="utf-8").read().split("\n")
    i=0
    while i<len(lines):
        m=re.match(r"### ID (\d+) \|",lines[i])
        if m:
            assert lines[i+1].startswith("TITLE: ") and lines[i+2].startswith("BODY: ") and lines[i+3]==""
            blocks[int(m.group(1))]="\n".join(lines[i:i+3])+"\n\n"; i+=4
        else: i+=1
assert set(blocks)==set(byid), (len(blocks))
def elig(r):
    return r and r.get('in_scope')=="yes" and any(p.get('scope')=="in" for p in r.get('persons') or [])
rng=random.Random(SEED)
sel=[]; counts={}
for g in "ABC":
    pool=sorted(i for i,x in byid.items() if x['group']==g and elig(coded.get(i)))
    k=min(60,len(pool)); counts[g]=(len(pool),k)
    sel+=rng.sample(pool,k)
print("A eligible/selected",counts)
r2=random.Random(SEED); r2.shuffle(sel)
D=ROOT+"/r2/extra/shuffle"; ai=[]; sizes=[]
nb=8; per=-(-len(sel)//nb)
for b in range(nb):
    part=sel[b*per:(b+1)*per]
    txt="".join(blocks[i] for i in part)
    open(f"{D}/chunk_x{b+1}.txt","w",encoding="utf-8").write(txt); sizes.append(len(txt))
    for p,i in enumerate(part,1):
        ai.append(dict(id=i,orig_chunk=byid[i]['chunk'],group=byid[i]['group'],new_chunk=b+1,pos=p))
json.dump(ai,open(D+"/index.json","w",encoding="utf-8"),ensure_ascii=False,indent=0)
print("A chunks",nb,sizes)
# ---- B
rows=[]; seen=set()
for f in ("releases.jsonl","releases2.jsonl"):
    for l in open(f"{ROOT}/r0/raw/doj/{f}",encoding="utf-8"):
        r=json.loads(l)
        if r['uuid'] in seen: continue
        seen.add(r['uuid']); rows.append(r)
readurls={x['url'] for x in idx}
readuuid={r['uuid'] for r in rows if r['url'] in readurls}
pool=[r for r in rows if r['url'] not in readurls and r['uuid'] not in readuuid]
print("corpus",len(rows),"read matched",len(rows)-len(pool),"unread",len(pool))
pool.sort(key=lambda r:r['uuid'])
samp=random.Random(SEED).sample(pool,300)
D=ROOT+"/r2/extra/unread"; bi=[]; sizes=[]
per=43
for b in range(7):
    part=samp[b*per:(b+1)*per]; txt=""
    for j,r in enumerate(part):
        n=40001+b*per+j
        body=clean(r['body'])
        if len(body)>CUT: body=body[:CUT]+" [TRUNCATED]"
        title=clean(r['title'])
        txt+=f"### ID {n} | {r['date']} | {r['url']}\nTITLE: {title}\nBODY: {body}\n\n"
        bi.append(dict(id=n,uuid=r['uuid'],date=r['date'],url=r['url'],title=title,term=r['term'],chunk=b+1))
    open(f"{D}/chunk_u{b+1}.txt","w",encoding="utf-8").write(txt); sizes.append(len(txt))
json.dump(bi,open(D+"/index.json","w",encoding="utf-8"),ensure_ascii=False,indent=0)
print("B chunks",sizes,"n",len(bi))
# ---- D
assert len({i['id'] for i in ai})==len(ai)==len(sel) and len({i['id'] for i in bi})==300
assert all(i['id'] in blocks for i in ai)
assert not ({i['url'] for i in bi}&readurls) and not ({i['uuid'] for i in bi}&readuuid)
for d,pat in ((ROOT+"/r2/extra/shuffle","x"),(ROOT+"/r2/extra/unread","u")):
    for f in glob.glob(f"{d}/chunk_{pat}*.txt"):
        t=open(f,encoding="utf-8").read(); assert t.count("### ID ")<=45
print("max chars",max(sizes+[]),"checks ok")
json.dump(dict(unread=len(pool),corpus=len(rows),A=counts,sizesA=sizes if False else None),open("/private/tmp/claude-501/s/373824551267/scratchpad/s.json","w"))
