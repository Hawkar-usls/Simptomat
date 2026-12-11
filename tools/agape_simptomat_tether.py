"""Direct AGAPE–Simptomat read-only TETHER. Shared versioned public source bundle.
No execution of downloaded payloads, personal/clinical data, provider calls or writes to peer.
"""
import base64,hashlib,json,os,re,urllib.request
from pathlib import Path
PAIR={"Hawkar-usls/Janus-AGAPE","Hawkar-usls/Simptomat"}
OUT=Path("tether-pair-evidence")
CACHE=Path(".tether-pair-cache")
LINK=".janus/AGAPE_SIMPTOMAT_TETHER.json"
def sha(b):return hashlib.sha256(b).hexdigest()
def get(repo,path,ref):
    if repo not in PAIR or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}|main",ref):raise ValueError("SCOPE")
    url=f"https://api.github.com/repos/{repo}/contents/{path}?ref={ref}"
    token=os.environ.get("GH_TOKEN")
    if not token or any(c in token for c in "\r\n"):raise ValueError("KEY_READ_CREDENTIAL_UNAVAILABLE")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*",path) or any(part in (".","..") for part in path.split("/")):raise ValueError("PATH_SCOPE")
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):return None
    req=urllib.request.Request(url,headers={"User-Agent":"JANUS-TETHER-pair-v1","Accept":"application/vnd.github+json","Authorization":"Bearer "+token})
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=30) as r: raw=r.read(2000001)
    if len(raw)>2000000:raise ValueError("API_SIZE")
    j=json.loads(raw); b=base64.b64decode(j["content"])
    verify(b,j["sha"]);return b,j["sha"]
def verify(b,blob):
    if len(blob) not in (40,64):raise ValueError("SHA")
    h=hashlib.sha1 if len(blob)==40 else hashlib.sha256
    if h(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()!=blob:raise ValueError("BLOB")

# Pinned historical OEI evidence: data only, no token or remote execution.
OEI_COMMIT = "16850b3dc70e4fccbe3423edf81973b3bdc1c6eb"
OEI_BLOB = "6a6dbb582bf7190893e506724e56cb8a8c6da1b0"
OEI_SEAL = "a17daba1c59753405e69ded23b3476980ba16b1327b82179d8889bad88d4ce3a"
OEI_PATH = "demiurge/conductor/state/RUBICON_ORGANIC_FAILURE_R13C.json"


def immunity_prior(repo):
    result = {"schema": "janus.tether.immunity.r12.v1",
              "source_repository": "Hawkar-usls/Janus-Demiurge",
              "source_commit": OEI_COMMIT, "source_blob": OEI_BLOB,
              "recipient": repo, "source_verified": False,
              "status": "HOLD_SOURCE_UNAVAILABLE", "prevention_proven": False,
              "training_admission": False, "repair_authorized": False, "gs_delta": 0}
    if repo != "Hawkar-usls/Simptomat":
        return result
    try:
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *args, **kwargs):
                return None
        url = "https://raw.githubusercontent.com/Hawkar-usls/Janus-Demiurge/" + OEI_COMMIT + "/" + OEI_PATH
        req = urllib.request.Request(url, headers={"User-Agent": "JANUS-OEI-evidence-reader"})
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=10) as response:
            raw = response.read(524289)
        if not 0 < len(raw) <= 524288:
            raise ValueError("OEI_SIZE")
        verify(raw, OEI_BLOB)
        obj = json.loads(raw)
        if not (obj["schema"] == "janus.rubicon.organic_failure.r13c.v1"
                and obj["sha256"] == OEI_SEAL
                and obj["production_authority"] is False
                and obj["training_eligible_count"] == 0):
            raise ValueError("OEI_SCOPE")
        r = obj["real_repair"]
        if not (r["status"] == "OPERATOR_ASSISTED_REAL_REPAIR_RUNS_REVERIFIED"
                and r["autonomous_repair"] is False and r["independent_snap"] is False
                and r["weight_training"] is False
                and r["cause"] == "HISTORIC_UNAUTHENTICATED_GITHUB_API_RATE_LIMIT"
                and r["mechanism"] == "SCOPED_AUTHENTICATED_READ_NO_REDIRECT_NO_RETRY"):
            raise ValueError("OEI_LESSON_SCOPE")
        donor = [x for x in r["rows"] if x["repository"] == "Hawkar-usls/Janus-AGAPE"]
        if len(donor) != 1 or donor[0]["before_run"] != 48568981462 or donor[0]["after_run"] != 48616434502 or donor[0]["before_conclusion"] != "failure" or donor[0]["after_conclusion"] != "success":
            raise ValueError("OEI_DONOR")
        result.update({"source_verified": True, "source_seal": OEI_SEAL,
                       "source_run": obj["run_id"], "donor_repository": donor[0]["repository"],
                       "donor_failure_run": donor[0]["before_run"],
                       "donor_success_run": donor[0]["after_run"],
                       "lesson": "SCOPED_AUTHENTICATED_READ_NO_REDIRECT_NO_RETRY",
                       "status": "SOURCE_READ_BEFORE_LOCAL_VERIFICATION",
                       "independent_snap": False})
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return result


def immunity_receipt(prior, report):
    receipt = dict(prior)
    receipt["recipient_run"] = report.get("run_id") or os.getenv("GITHUB_RUN_ID")
    receipt["recipient_head"] = os.getenv("GITHUB_SHA")
    receipt["local_verification_status"] = report["status"]
    receipt["local_payload_sha256"] = report.get("payload_sha256")
    receipt["local_manifest_sha256"] = report["manifest_sha256"]
    receipt["prior_read_as_advisory_only"] = prior["source_verified"]
    if prior["source_verified"] and report["status"] == "PAIR_REPLICA_VERIFIED":
        receipt["status"] = "DONOR_EVIDENCE_READ_AND_LOCAL_TASK_VERIFIED_NOT_CAUSAL"
    elif prior["source_verified"]:
        receipt["status"] = "HOLD_RECIPIENT_TASK_NOT_VERIFIED"
    receipt["sha256"] = sha(json.dumps(receipt, sort_keys=True, separators=(",", ":"),
                                       allow_nan=False).encode())
    return receipt

def main():
    OUT.mkdir(exist_ok=True);CACHE.mkdir(exist_ok=True)
    repo=os.environ["GITHUB_REPOSITORY"];assert repo in PAIR
    raw=Path(LINK).read_bytes();m=json.loads(raw)
    assert m["schema"]=="janus.tether.direct.shared_cache.v1" and set(m["members"])==PAIR
    assert all(x is False for x in m["authority"].values())
    peer=next(x for x in PAIR if x!=repo)
    prior=immunity_prior(repo)
    try:
        peerraw,peerblob=get(peer,LINK,"main")
        if raw!=peerraw:raise ValueError("PEER_GENERATION_MISMATCH")
        entries=[]
        for e in m["cache"]["entries"]:
            name=e["name"];assert re.fullmatch(r"[a-z0-9-]+\.py",name)
            p=CACHE/name
            if p.is_symlink():raise ValueError("SYMLINK")
            restored=False
            if p.is_file():
                try:verify(p.read_bytes(),e["blob"]);restored=True
                except ValueError:pass
            if not restored:
                b,blob=get("Hawkar-usls/"+e["repo"],e["path"],e["ref"])
                if blob!=e["blob"]:raise ValueError("PIN")
                p.write_bytes(b)
            b=p.read_bytes();verify(b,e["blob"])
            entries.append({"name":name,"sha256":sha(b),"bytes":len(b),"local_hit":restored})
        assert sum(e["bytes"] for e in entries)<=m["cache"]["max_bytes"]
        if set(p.name for p in CACHE.iterdir())!={e["name"] for e in entries}:raise ValueError("CACHE_LAYOUT")
        fingerprint=sha(json.dumps([{k:v for k,v in e.items() if k!="local_hit"} for e in entries],sort_keys=True,separators=(",",":")).encode())
        report={"status":"PAIR_REPLICA_VERIFIED","repo":repo,"peer":peer,"peer_link_blob":peerblob,"manifest_sha256":sha(raw),"payload_sha256":fingerprint,"entries":entries,"run_id":os.getenv("GITHUB_RUN_ID"),"external_actions":0,"GS_delta_awarded":0}
    except Exception as e:
        report={"status":"HOLD","repo":repo,"peer":peer,"reason":type(e).__name__,"manifest_sha256":sha(raw),"external_actions":0,"GS_delta_awarded":0}
        report["eternal_immunity_r12"]=immunity_receipt(prior,report)
        (OUT/"result.json").write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True);raise
    report["eternal_immunity_r12"]=immunity_receipt(prior,report)
    (OUT/"result.json").write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2),flush=True)
if __name__=="__main__":main()
