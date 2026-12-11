"""Direct AGAPE–Simptomat read-only TETHER. Shared versioned public source bundle.
No execution of downloaded payloads, personal/clinical data, provider calls or writes to peer.
"""
import base64,hashlib,json,os,re,time,urllib.request,urllib.error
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
# Independently read AGAPE run 48616434502 job 149402500856; exact historical manifest only.
DONOR_MANIFEST = "4625cee9aaa1c23a86ac664bdaae2a650dc9090bfea25fe76feffda17d5d976c"
DONOR_PAYLOAD = "f029e8d6d57b53154482b11e3dde6b082884fbf6f1df2fbc7f3770b6a80b9c72"


def immunity_prior(repo, acquire=False):
    result = {"schema": "janus.tether.immunity.r12.v1",
              "source_repository": "Hawkar-usls/Janus-Demiurge",
              "source_commit": OEI_COMMIT, "source_blob": OEI_BLOB,
              "recipient": repo, "source_verified": False, "source_read_attempts": 0,
              "status": "HOLD_SOURCE_UNAVAILABLE", "prevention_proven": False,
              "training_admission": False, "repair_authorized": False, "gs_delta": 0}
    if repo != "Hawkar-usls/Simptomat" or not acquire:
        result["status"] = "NOT_REQUESTED_SELECTIVE_POLICY"
        return result
    try:
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *args, **kwargs):
                return None
        url = "https://raw.githubusercontent.com/Hawkar-usls/Janus-Demiurge/" + OEI_COMMIT + "/" + OEI_PATH
        req = urllib.request.Request(url, headers={"User-Agent": "JANUS-OEI-evidence-reader"})
        result["source_read_attempts"] = 1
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
                and r["mechanism"] == "SCOPED_AUTHENTICATED_READ_NO_REDIRECT_NO_RETRY"
                and r["source_pair_payload_sha256"] == DONOR_PAYLOAD):
            raise ValueError("OEI_LESSON_SCOPE")
        donor = [x for x in r["rows"] if x["repository"] == "Hawkar-usls/Janus-AGAPE"]
        if len(donor) != 1 or donor[0]["before_run"] != 48568981462 or donor[0]["after_run"] != 48616434502 or donor[0]["before_conclusion"] != "failure" or donor[0]["after_conclusion"] != "success":
            raise ValueError("OEI_DONOR")
        result.update({"source_verified": True, "source_seal": OEI_SEAL,
                       "source_run": obj["run_id"], "donor_repository": donor[0]["repository"],
                       "donor_failure_run": donor[0]["before_run"],
                       "donor_success_run": donor[0]["after_run"],
                       "lesson": "SCOPED_AUTHENTICATED_READ_NO_REDIRECT_NO_RETRY",
                       "donor_manifest_sha256": DONOR_MANIFEST,
                       "donor_payload_sha256": DONOR_PAYLOAD,
                       "status": "SOURCE_READ_AFTER_NATIVE_FAILURE_FOR_DIAGNOSIS",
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


def immunity_comparison(prior, report, prior_ns, native_ns, native_reads):
    """Actual shared native task and incremental advisory check, never a fabricated A/B."""
    start = time.monotonic_ns()
    native_status = report["status"]
    comparable = (prior["source_verified"] is True
                  and native_status == "PAIR_REPLICA_VERIFIED"
                  and report["manifest_sha256"] == prior.get("donor_manifest_sha256"))
    if comparable:
        matches = report["payload_sha256"] == prior["donor_payload_sha256"]
        advisory = "EXACT_HISTORICAL_PAYLOAD_MATCH" if matches else "HOLD_HISTORICAL_PAYLOAD_MISMATCH"
    else:
        matches = None
        advisory = "HOLD_UNSEEN_MANIFEST_OR_UNAVAILABLE"
    comparison_ns = time.monotonic_ns() - start
    row = {"schema": "janus.tether.immunity.r13.v1",
           "run_id": os.getenv("GITHUB_RUN_ID"), "head": os.getenv("GITHUB_SHA"),
           "manifest_sha256": report["manifest_sha256"],
           "prior_receipt_sha256": report["eternal_immunity_r12"]["sha256"],
           "baseline_native": {"status": native_status, "read_attempts": native_reads,
                               "elapsed_ns": native_ns},
           "advisory": {"status": advisory, "historical_payload_match": matches,
                        "additional_source_read_attempts": prior["source_read_attempts"],
                        "policy_and_source_read_elapsed_ns": prior_ns, "comparison_elapsed_ns": comparison_ns},
           "same_native_execution": True, "native_route_changed": False,
           "net_native_read_savings": 0 if native_status == "PAIR_REPLICA_VERIFIED" else None,
           "novel_task_transfer_proven": False, "repeat_failure_reduction": None,
           "prevention_proven": False, "independent_ego_snap": False, "nimb_ack": None,
           "training_admission": False, "repair_authorized": False, "gs_delta": 0,
           "status": "MEASURED_ADVISORY_OVERHEAD_NOT_CAUSAL" if prior["source_read_attempts"] else "SELECTIVE_NO_ADVISORY_READ"}
    row["sha256"] = sha(json.dumps(row, sort_keys=True, separators=(",", ":"),
                                    allow_nan=False).encode())
    return row


# R1.3 actual negative result, frozen before R1.4 execution. No extra fetch
# merely to retrieve this cost: the exact Meta Registry record is pinned here.
R13_REGISTRY_COMMIT = "183570b7d7cf7c123f350b1c2f6c549b5dc7cc80"
R13_RECEIPT = "a6e49ae63a9d07bb3776965709382266b04f1c5f3e8e73747640f5b231779334"
R13_ADDITIONAL_NS = 350928042


def selective_immunity(report, failure=None):
    """Choose only optional evidence reads; never change the mandatory verifier."""
    start = time.monotonic_ns()
    repo = report["repo"]
    same_manifest = report["manifest_sha256"] == DONOR_MANIFEST
    rate_limit_observed = (isinstance(failure, urllib.error.HTTPError)
                           and (failure.code == 429 or
                                (failure.code == 403 and failure.headers is not None
                                 and failure.headers.get("X-RateLimit-Remaining") == "0")))
    if repo != "Hawkar-usls/Simptomat":
        decision = "ABSTAIN_RECIPIENT_OUT_OF_SCOPE"
    elif not same_manifest:
        decision = "ABSTAIN_UNSEEN_MANIFEST"
    elif report["status"] == "PAIR_REPLICA_VERIFIED":
        decision = "SKIP_REDUNDANT_HISTORY_AFTER_NATIVE_SUCCESS"
    elif rate_limit_observed:
        decision = "READ_ONE_PINNED_LESSON_FOR_DIAGNOSIS_ONLY"
    else:
        decision = "ABSTAIN_CAUSE_UNMATCHED"
    prior = immunity_prior(repo, decision == "READ_ONE_PINNED_LESSON_FOR_DIAGNOSIS_ONLY")
    elapsed = time.monotonic_ns() - start
    # No retry, new authority, inferred prevention or changed native outcome.
    receipt = {"schema": "janus.tether.immunity.r14.v1",
               "run_id": os.getenv("GITHUB_RUN_ID"), "head": os.getenv("GITHUB_SHA"),
               "manifest_sha256": report["manifest_sha256"], "decision": decision,
               "same_historical_manifest": same_manifest, "native_status": report["status"],
               "rate_limit_observed": rate_limit_observed,
               "prior_registry_commit": R13_REGISTRY_COMMIT,
               "prior_measurement_sha256": R13_RECEIPT,
               "historical_optional_overhead_ns": R13_ADDITIONAL_NS,
               "optional_source_read_attempts": prior["source_read_attempts"],
               "policy_and_optional_read_elapsed_ns": elapsed,
               "optional_read_avoided_vs_always_read": int(repo == "Hawkar-usls/Simptomat" and prior["source_read_attempts"] == 0),
               "native_verification_changed": False, "native_outcome_changed": False,
               "learned_policy": False, "forecast_calibrated": False,
               "novel_task_transfer_proven": False, "prevention_proven": False,
               "independent_ego_snap": False, "nimb_ack": None,
               "training_admission": False, "repair_authorized": False, "gs_delta": 0}
    receipt["sha256"] = sha(json.dumps(receipt, sort_keys=True, separators=(",", ":"),
                                        allow_nan=False).encode())
    return prior, elapsed, receipt


# R1.5: prospectively record features before the native verification or
# optional acquisition. Historical overhead is a single observation, not a
# neural forecast. Do not label skipped acquisition as zero causal utility.
R14_REGISTRY_COMMIT = "777a5521677ce41db748b31b9d2fe19c89912e90"
R14_RECEIPT = "7326150b5296c3282ebb961b72f76873453cfe84962730f85b03cd6326bcd0be"


def prediction_seal(row):
    return dict(row, sha256=sha(json.dumps(row, sort_keys=True,
               separators=(",", ":"), allow_nan=False).encode()))


def immunity_prediction_plan(repo, raw, manifest):
    entries = manifest["cache"]["entries"]
    if not isinstance(entries, list) or not 0 < len(entries) <= 64:
        return prediction_seal({"schema": "janus.tether.immunity.r15.plan.v1",
                "run_id": os.getenv("GITHUB_RUN_ID"), "head": os.getenv("GITHUB_SHA"),
                "manifest_sha256": sha(raw), "status": "HOLD_FEATURE_BOUND",
                "features": None, "predicted_net_utility_ns": None,
                "predicted_prevention_probability": None, "neural_prediction": False,
                "training_admission": False})
    same = sha(raw) == DONOR_MANIFEST
    # Local metadata only, no new reads, no outcome or future labels.
    count = 0
    for entry in entries:
        name = entry["name"]
        if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9-]+\.py", name):
            continue
        p = CACHE / name
        count += int(not p.is_symlink() and p.is_file())
    return prediction_seal({
        "schema": "janus.tether.immunity.r15.plan.v1",
        "run_id": os.getenv("GITHUB_RUN_ID"), "head": os.getenv("GITHUB_SHA"),
        "manifest_sha256": sha(raw), "recipient": repo,
        "features": {"same_historical_manifest": same, "manifest_entry_count": len(entries),
                     "local_files_present_count": count, "local_presence_not_integrity": True},
        "source_r13_receipt": R13_RECEIPT, "source_r14_receipt": R14_RECEIPT,
        "source_r14_registry_commit": R14_REGISTRY_COMMIT,
        "conditional_cost_reference_ns": R13_ADDITIONAL_NS if same and repo == "Hawkar-usls/Simptomat" else None,
        "cost_reference_scope": "ONE_HISTORICAL_READ_NOT_CALIBRATED",
        "predicted_net_utility_ns": None, "predicted_prevention_probability": None,
        "neural_prediction": False, "status": "HOLD_NO_ADMITTED_CAUSAL_UTILITY_LABELS",
        "training_admission": False, "repair_authorized": False, "gs_delta": 0})


def immunity_prediction_outcome(plan, selection, comparison):
    body = {k: v for k, v in plan.items() if k != "sha256"}
    if (prediction_seal(body) != plan
            or plan["run_id"] != selection["run_id"]
            or plan["run_id"] != comparison["run_id"]
            or plan["head"] != selection["head"] or plan["head"] != comparison["head"]
            or plan["manifest_sha256"] != selection["manifest_sha256"]
            or plan["manifest_sha256"] != comparison["manifest_sha256"]):
        raise ValueError("IMMUNITY_PLAN_BINDING")
    return prediction_seal({
        "schema": "janus.tether.immunity.r15.outcome.v1",
        "plan_sha256": plan["sha256"], "run_id": plan["run_id"], "head": plan["head"],
        "selection_sha256": selection["sha256"], "comparison_sha256": comparison["sha256"],
        "observed_native_status": selection["native_status"],
        "observed_optional_read_attempts": selection["optional_source_read_attempts"],
        "observed_policy_and_optional_read_ns": selection["policy_and_optional_read_elapsed_ns"],
        "causal_utility_label_ns": None, "counterfactual_observed": False,
        "novel_task_transfer_proven": False, "prediction_scored": False,
        "eligible_training_rows": 0, "independent_ego_snap": False, "nimb_ack": None,
        "training_admission": False, "gs_delta": 0,
        "status": "OBSERVED_OUTCOME_NO_CAUSAL_LABEL"})


def immunity_pair_trial(plan, report, raw, manifest):
    """One bounded, read-only paired diagnostic on the real verified cache.
    Both arms rerun identical integrity checks; no cache writes or fault injection.
    Endpoint timing is noisy; labels remain candidate-only until independent review.
    """
    if (report["repo"] != "Hawkar-usls/Simptomat"
            or report["status"] != "PAIR_REPLICA_VERIFIED"
            or plan["features"] is None or len(manifest["cache"]["entries"]) > 16
            or report["manifest_sha256"] != DONOR_MANIFEST):
        return prediction_seal({"schema":"janus.tether.immunity.r16.pair.v1",
            "run_id":plan["run_id"],"plan_sha256":plan["sha256"],
            "status":"HOLD_TASK_OUTSIDE_PAIR_SCOPE","candidate_label_ns":None,
            "training_admission":False,"independent_ego_snap":False,"gs_delta":0})
    order = ["native", "with_history"] if int(plan["run_id"]) % 2 else ["with_history", "native"]
    frozen = prediction_seal({"schema":"janus.tether.immunity.r16.pair_plan.v1",
        "run_id":plan["run_id"],"head":plan["head"],"pretask_sha256":plan["sha256"],
        "manifest_sha256":sha(raw),"expected_native_payload_sha256":report["payload_sha256"],
        "order":order,"scope":"KNOWN_HEALTHY_MANIFEST_ROUTINE_INTEGRITY_ONLY",
        "metric":"native_elapsed_minus_with_history_elapsed_ns",
        "max_remote_reads":3,"training_admission":False,"repair_authorized":False})
    print("ETERNAL_IMMUNITY_R16_PAIR_PLAN",json.dumps(frozen,sort_keys=True),flush=True)
    arms = {}
    for mode in order:
        start=time.monotonic_ns()
        reads=0
        optional=0
        try:
            history=immunity_prior(report["repo"],True) if mode=="with_history" else None
            if history is not None:
                optional=history["source_read_attempts"]
                if history["source_verified"] is not True:
                    raise ValueError("PAIR_HISTORY_UNKNOWN")
            reads+=1
            peerraw,peerblob=get(report["peer"],LINK,"main")
            if raw!=peerraw or peerblob!=report["peer_link_blob"]:
                raise ValueError("PAIR_PEER_DRIFT")
            entries=[]
            for e in manifest["cache"]["entries"]:
                name=e["name"]
                if not re.fullmatch(r"[a-z0-9-]+\.py",name):
                    raise ValueError("PAIR_NAME")
                p=CACHE/name
                if p.is_symlink() or not p.is_file() or not 0<p.stat().st_size<=manifest["cache"]["max_bytes"]:
                    raise ValueError("PAIR_FILE")
                b=p.read_bytes()
                verify(b,e["blob"])
                entries.append({"name":name,"sha256":sha(b),"bytes":len(b)})
            if (sum(e["bytes"] for e in entries)>manifest["cache"]["max_bytes"]
                    or set(p.name for p in CACHE.iterdir())!={e["name"] for e in entries}):
                raise ValueError("PAIR_LAYOUT")
            fingerprint=sha(json.dumps(entries,sort_keys=True,separators=(",",":")).encode())
            if fingerprint!=report["payload_sha256"] or (history is not None and
                    (history["donor_manifest_sha256"]!=sha(raw) or history["donor_payload_sha256"]!=fingerprint)):
                raise ValueError("PAIR_OUTPUT_MISMATCH")
            arm={"status":"VERIFIED","payload_sha256":fingerprint,"peer_blob":peerblob,
                 "history_verified":history is not None}
        except (OSError,ValueError,KeyError,TypeError) as e:
            arm={"status":"HOLD","reason":type(e).__name__}
        arm.update(elapsed_ns=time.monotonic_ns()-start,native_read_attempts=reads,
                   optional_read_attempts=optional)
        arms[mode]=arm
    a,b=arms["native"],arms["with_history"]
    comparable=(a["status"]==b["status"]=="VERIFIED" and
                a["payload_sha256"]==b["payload_sha256"] and a["peer_blob"]==b["peer_blob"])
    return prediction_seal({"schema":"janus.tether.immunity.r16.pair.v1",
        "run_id":plan["run_id"],"head":plan["head"],"plan_sha256":plan["sha256"],
        "frozen_pair_plan":frozen,"arms":arms,"output_parity":comparable,
        "candidate_label_ns":a["elapsed_ns"]-b["elapsed_ns"] if comparable else None,
        "candidate_native_read_delta":a["native_read_attempts"]-b["native_read_attempts"] if comparable else None,
        "candidate_total_read_delta":a["native_read_attempts"]+a["optional_read_attempts"]-b["native_read_attempts"]-b["optional_read_attempts"] if comparable else None,
        "scope":"LOCAL_PAIRED_COST_ON_KNOWN_ROUTINE_TASK_NOT_PREVENTION",
        "independent_ego_snap":False,"nimb_ack":None,"training_admission":False,
        "eligible_training_rows":0,"novel_task_transfer_proven":False,
        "prevention_proven":False,"repair_authorized":False,"gs_delta":0,
        "status":"LOCAL_PAIRED_COST_CANDIDATE" if comparable else "HOLD_PAIR_INCOMPLETE"})

def main():
    OUT.mkdir(exist_ok=True);CACHE.mkdir(exist_ok=True)
    repo=os.environ["GITHUB_REPOSITORY"];assert repo in PAIR
    raw=Path(LINK).read_bytes();m=json.loads(raw)
    assert m["schema"]=="janus.tether.direct.shared_cache.v1" and set(m["members"])==PAIR
    assert all(x is False for x in m["authority"].values())
    peer=next(x for x in PAIR if x!=repo)
    prediction_plan=immunity_prediction_plan(repo,raw,m)
    print("ETERNAL_IMMUNITY_R15_PRETASK",json.dumps(prediction_plan,sort_keys=True),flush=True)
    native_start=time.monotonic_ns()
    native_reads=0
    try:
        native_reads+=1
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
                native_reads+=1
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
        native_ns=time.monotonic_ns()-native_start
        prior,prior_ns,selection=selective_immunity(report,e)
        report["eternal_immunity_r14"]=selection
        report["eternal_immunity_r12"]=immunity_receipt(prior,report)
        report["eternal_immunity_r13"]=immunity_comparison(prior,report,prior_ns,native_ns,native_reads)
        report["eternal_immunity_r15_plan"]=prediction_plan
        report["eternal_immunity_r15_outcome"]=immunity_prediction_outcome(prediction_plan,selection,report["eternal_immunity_r13"])
        (OUT/"result.json").write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True);raise
    native_ns=time.monotonic_ns()-native_start
    prior,prior_ns,selection=selective_immunity(report)
    report["eternal_immunity_r14"]=selection
    report["eternal_immunity_r12"]=immunity_receipt(prior,report)
    report["eternal_immunity_r13"]=immunity_comparison(prior,report,prior_ns,native_ns,native_reads)
    report["eternal_immunity_r15_plan"]=prediction_plan
    report["eternal_immunity_r15_outcome"]=immunity_prediction_outcome(prediction_plan,selection,report["eternal_immunity_r13"])
    report["eternal_immunity_r16_pair"]=immunity_pair_trial(prediction_plan,report,raw,m)
    (OUT/"result.json").write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2),flush=True)
if __name__=="__main__":main()
