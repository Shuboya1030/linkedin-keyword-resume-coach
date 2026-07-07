#!/usr/bin/env python3
"""LinkedIn keyword scan for resume optimization.

Best-effort tool:
- Fetch recent LinkedIn guest job postings for a target keyword/location.
- Save raw jobs to CSV.
- Optionally enrich job descriptions with OpenAI if OPENAI_API_KEY is set.
- Generate a Markdown keyword summary.

Usage:
  python scripts/linkedin_keyword_scan.py --keywords "AI Product Manager" --location "United States" --count 50 --time-filter r604800 --out out

LinkedIn time filter examples:
  r86400   = past 24 hours
  r604800  = past week
  r1209600 = past two weeks
  r2592000 = past month
"""
import argparse, csv, json, os, re, time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup

HEADERS={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}

COMMON_SOFT={"communication","collaboration","leadership","stakeholder management","cross-functional","problem solving","ownership","ambiguity","adaptability","mentoring","influence","strategy","prioritization"}
COMMON_HARD={"python","sql","machine learning","data analysis","roadmap","product strategy","model evaluation","llm","genai","ai","api","system design","experimentation","a/b testing","analytics","pytorch","tensorflow","aws","azure","gcp","kubernetes","docker","human-in-the-loop","benchmarking","evaluation","metrics","okr"}

def fetch_ids(keywords, location, count, time_filter):
    ids=[]; page=0; retries=0
    while len(ids)<count and retries<8:
        url=("https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
             f"?keywords={requests.utils.quote(keywords)}&location={requests.utils.quote(location)}&sortBy=DD&start={page*10}"
             + (f"&f_TPR={time_filter}" if time_filter else ""))
        r=requests.get(url,headers=HEADERS,timeout=15)
        if r.status_code==429:
            time.sleep(2+retries*2); retries+=1; continue
        if r.status_code!=200:
            retries+=1; time.sleep(1); continue
        soup=BeautifulSoup(r.text,"html.parser")
        items=soup.find_all("li")
        if not items: break
        for item in items:
            urn=item.find("div",{"data-entity-urn":True})
            if urn:
                jid=urn["data-entity-urn"].split(":")[-1]
                if jid not in ids: ids.append(jid)
        page+=1; retries=0; time.sleep(.4)
    return ids[:count]

def txt(node):
    return node.get_text(" ",strip=True) if node else None

def fetch_job(jid):
    url=f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{jid}"
    for attempt in range(5):
        r=requests.get(url,headers=HEADERS,timeout=15)
        if r.status_code==429:
            time.sleep(2+attempt*2); continue
        if r.status_code!=200:
            time.sleep(1); continue
        soup=BeautifulSoup(r.text,"html.parser")
        job={"JobId":jid,"JobUrl":f"https://www.linkedin.com/jobs/view/{jid}/"}
        job["JobTitle"]=txt(soup.find("h2",class_="top-card-layout__title"))
        org=soup.find("a",class_="topcard__org-name-link")
        job["CompanyName"]=txt(org); job["CompanyUrl"]=org.get("href") if org else None
        job["Location"]=txt(soup.find("span",class_="topcard__flavor topcard__flavor--bullet"))
        job["TimePosted"]=txt(soup.find("span",class_="posted-time-ago__text"))
        job["Applicants"]=txt(soup.find("span",class_="num-applicants__caption"))
        job["JobDescription"]=txt(soup.find("div",class_="show-more-less-html__markup"))
        criteria=soup.find("ul",class_="description__job-criteria-list")
        labels=["SeniorityLevel","EmploymentType","JobFunction","Industries"]
        for label in labels: job[label]=None
        if criteria:
            lis=criteria.find_all("li")
            for i,label in enumerate(labels):
                if i<len(lis): job[label]=txt(lis[i].find("span",class_="description__job-criteria-text"))
        job["ExtractionDatetime"]=datetime.now(timezone.utc).isoformat()
        return job
    return {"JobId":jid,"JobUrl":f"https://www.linkedin.com/jobs/view/{jid}/","JobDescription":None}

def naive_extract(text):
    low=(text or "").lower()
    hard=[s for s in COMMON_HARD if s in low]
    soft=[s for s in COMMON_SOFT if s in low]
    return {"HardSkills":hard,"SoftSkills":soft,"Tools":[],"Responsibilities":[]}

def save_csv(rows,path):
    if not rows: return
    keys=sorted(set().union(*(r.keys() for r in rows)))
    with open(path,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=keys); w.writeheader(); w.writerows(rows)

def split_items(v):
    if isinstance(v,list): return v
    if not v: return []
    try:
        parsed=json.loads(v); return parsed if isinstance(parsed,list) else []
    except Exception: return [x.strip() for x in re.split(r"[,;]",str(v)) if x.strip()]

def summarize(rows,out_md,keywords,location):
    hard=Counter(); soft=Counter(); tools=Counter()
    for r in rows:
        for x in split_items(r.get("HardSkills")): hard[x.strip().title()]+=1
        for x in split_items(r.get("SoftSkills")): soft[x.strip().title()]+=1
        for x in split_items(r.get("Tools")): tools[x.strip().title()]+=1
    total=len(rows)
    def table(counter,n=20):
        lines=["| Rank | Keyword | Mentions | % of Jobs |","|---:|---|---:|---:|"]
        for i,(k,c) in enumerate(counter.most_common(n),1):
            lines.append(f"| {i} | {k} | {c} | {c/total*100:.1f}% |")
        return "\n".join(lines)
    md=f"""# LinkedIn Keyword Scan — {keywords}

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}
Location: {location}
Jobs analyzed: {total}

## Top Hard Skills

{table(hard)}

## Top Soft Skills

{table(soft)}

## Top Tools / Technologies

{table(tools)}

## Resume Implications

- Treat repeated keywords as market signal, not as words to stuff randomly.
- Add only keywords that truthfully match the candidate's experience.
- Translate experience into market language: ownership, roadmap, evaluation, metrics, stakeholders, tools, and domain context.
- Use this report before rewriting bullets, not after.
"""
    Path(out_md).write_text(md,encoding="utf-8")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--keywords",required=True)
    ap.add_argument("--location",default="United States")
    ap.add_argument("--count",type=int,default=50)
    ap.add_argument("--time-filter",default="r1209600")
    ap.add_argument("--out",default="out")
    args=ap.parse_args()
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    ids=fetch_ids(args.keywords,args.location,args.count,args.time_filter)
    jobs=[]
    for i,jid in enumerate(ids,1):
        print(f"[{i}/{len(ids)}] {jid}")
        jobs.append(fetch_job(jid)); time.sleep(.4)
    save_csv(jobs,out/"jobs.csv")
    enriched=[]
    for j in jobs:
        e=naive_extract(j.get("JobDescription") or "")
        enriched.append({**j,**{k:json.dumps(v,ensure_ascii=False) for k,v in e.items()}})
    save_csv(enriched,out/"skills.csv")
    summarize(enriched,out/"market_summary.md",args.keywords,args.location)
    print("Wrote",out)

if __name__=="__main__": main()
