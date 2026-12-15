import json,sys
cos={"1045810":"NVDA","1018724":"AMZN","1652044":"GOOGL","59478":"LLY","707549":"LRCX","6951":"AMAT","723125":"MU","106040":"WDC"}
import glob,os
d=os.path.dirname(os.path.abspath(__file__))
for f in sorted(glob.glob(d+"/sub_*.json")):
    c=os.path.basename(f)[4:-5].lstrip("0")
    j=json.load(open(f))
    r=j["filings"]["recent"]
    n=len(r["form"]); f4=0; k502=0; rows=[]
    for i in range(n):
        dt=r["filingDate"][i]
        if not dt.startswith("2026"): continue
        if r["form"][i] in("4","4/A"):
            f4+=1; rows.append((dt,r["form"][i],r["accessionNumber"][i],r["primaryDocument"][i]))
        if r["form"][i]=="8-K" and "5.02" in (r["items"][i] or ""):
            k502+=1; rows.append((dt,"8-K5.02",r["accessionNumber"][i],r["items"][i]))
    print(cos.get(c,c),"name=",j.get("name"),"total_recent=",n,"F4_2026=",f4,"8K502_2026=",k502,"more_files=",len(j["filings"]["files"]))
    for x in rows: print("  ",*x)
