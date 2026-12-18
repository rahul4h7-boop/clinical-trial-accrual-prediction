import json, re, collections
def get(s,path,default=None):
    cur=s.get("protocolSection",{})
    for p in path:
        if isinstance(cur,dict) and p in cur: cur=cur[p]
        else: return default
    return cur
T=json.load(open(str(__import__("pathlib").Path(__file__).resolve().parents[1])+"/data/terminated.json")); C=json.load(open(str(__import__("pathlib").Path(__file__).resolve().parents[1])+"/data/completed.json"))
pat=re.compile(r"accru|enrol|recruit|slow|insufficient (patient|subject|participant)|low (patient|subject|participant)|lack of (patient|subject|participant)",re.I)
n=len(T); why=[get(s,["statusModule","whyStopped"],"") or "" for s in T]
acc=[bool(pat.search(w)) for w in why]
print("terminated",n,"with reason",sum(1 for w in why if w.strip()),"accrual-related",sum(acc),f"{sum(acc)/n:.1%}")
tot=n+len(C); print("total terminated+completed",tot,"share of all ended trials stopped for accrual",f"{sum(acc)/tot:.1%}")
# by phase
def ph(s): 
    p=get(s,["designModule","phases"],[]) or []; return "/".join(p) if p else "NA"
byp=collections.Counter(); bypa=collections.Counter()
for s,a in zip(T,acc): byp[ph(s)]+=1; bypa[ph(s)]+=a
for k,v in byp.most_common(8): print(k,v,bypa[k],f"{bypa[k]/v:.0%}")
bys=collections.Counter(); bysa=collections.Counter()
for s,a in zip(T,acc):
    k=get(s,["sponsorCollaboratorsModule","leadSponsor","class"],"NA"); bys[k]+=1; bysa[k]+=a
for k,v in bys.most_common(): print("sponsor",k,v,bysa[k],f"{bysa[k]/v:.0%}")
# enrollment of accrual-terminated
import statistics
e=[get(s,["designModule","enrollmentInfo","count"]) for s,a in zip(T,acc) if a]
e=[x for x in e if isinstance(x,int)]
print("median actual enrollment accrual-terminated",statistics.median(e), "zero enrolled",sum(1 for x in e if x==0))
ec=[get(s,["designModule","enrollmentInfo","count"]) for s in C]; ec=[x for x in ec if isinstance(x,int)]
print("median enrollment completed",statistics.median(ec))
