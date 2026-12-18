import json, urllib.request, urllib.parse, sys
BASE="https://clinicaltrials.gov/api/v2/studies"
def fetch(status, out):
    q={"query.cond":"cancer","filter.overallStatus":status,
       "query.term":"AREA[StudyType]INTERVENTIONAL AND AREA[StartDate]RANGE[2010-01-01,2019-12-31] AND AREA[LocationCountry]United States",
       "fields":"NCTId,WhyStopped,Phase,EnrollmentCount,EnrollmentType,StartDate,PrimaryCompletionDate,LeadSponsorClass,OverallStatus",
       "pageSize":"1000","countTotal":"true"}
    studies=[];tok=None
    while True:
        if tok: q["pageToken"]=tok
        d=json.load(urllib.request.urlopen(BASE+"?"+urllib.parse.urlencode(q)))
        studies+=d["studies"]; tok=d.get("nextPageToken")
        if not tok: break
    json.dump(studies,open(out,"w")); print(status,len(studies),d.get("totalCount"))
for s in ["TERMINATED","COMPLETED"]: fetch(s,str(__import__("pathlib").Path(__file__).resolve().parents[1])+f"/data/{s.lower()}.json")
