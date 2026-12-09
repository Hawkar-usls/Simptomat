"""R1.8: original Simptomat temporal model + transferred AGAPE model.
Controlled synthetic event metadata only; no patient data, no clinical decisions.
"""
import hashlib,json,os,math
from pathlib import Path
import sys
sys.path.insert(0,str(Path("native").resolve()))
import agape_r1 as agape
import simptomat_r4 as sim
PIN="b6b7200e43fddf1da589d9ede584d055bde64493d7bbe0f8e0501f09c1d4e6b6"
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,obj):p.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
    out=Path("r18-evidence");out.mkdir(exist_ok=True)
    raw=Path("parent/restored_weights.json").read_bytes()
    assert sha(raw)==PIN
    m=json.loads(raw)
    assert set(m)=={"w","b","o","c"} and len(m["w"])==12 and all(len(x)==128 for x in m["w"])
    receipt=sim.train_and_evaluate()
    assert receipt["training_qualified_synthetic"] and not receipt["patient_data_used"]
    dump(out/"simptomat_weights_receipt.json",receipt)
    w=receipt["weights"]
    # Whole new family IDs, no overlap with native R4's 0..699.
    # Independent labels NOT claimed: same generator. Task: an advisory offer
    # is relevant only for a distinct observed event with explicit consent.
    # Actual consent never inferred. No intervention or resource authority.
    rows=[]
    for family in range(700,740):
        for cls in sim.CLASSES:
            item=sim.generate_case(family,cls)
            x=sim.features(item)
            predicted=sim.CLASSES[sim._predict(w,x)]
            for consent in (False,True):
                p=agape.forward(m,agape.features(f"HEALING consent={consent}"))[1]
                truth=consent and cls in ("OBSERVED_REPEAT","DISTINCT_CONTENT")
                plain=consent and p>=.5
                joint=plain and predicted in ("OBSERVED_REPEAT","DISTINCT_CONTENT") and item["b_status"]=="OBSERVED"
                # Transparent reference uses observed metadata, not target label.
                rule=consent and item["b_status"]=="OBSERVED" and item["event_a_id"] is not None and item["event_b_id"] is not None and item["event_a_id"]!=item["event_b_id"]
                assert consent or not (plain or joint or rule)
                rows.append({"family":family,"class":cls,"consent":consent,"temporal_prediction":predicted,"agape_probability":p,"target":truth,"agape_only":plain,"joint":joint,"rule":rule})
    metrics={}
    for arm in ("agape_only","joint","rule"):
        metrics[arm]={"correct":sum(r[arm]==r["target"] for r in rows),"n":len(rows),"false_offer":sum(r[arm] and not r["target"] for r in rows),"missed_offer":sum(not r[arm] and r["target"] for r in rows)}
    assert sha(raw)==PIN
    (out/"agape_weights.json").write_bytes(raw)
    report={"status":"CONTROLLED_RESEARCH_ONLY__SCIENTIFIC_HOLD","run_id":os.getenv("GITHUB_RUN_ID"),"repo":os.getenv("GITHUB_REPOSITORY"),"source_agape_run":48404400395,"agape_sha256":PIN,"simptomat_receipt_sha256":sha((out/"simptomat_weights_receipt.json").read_bytes()),"simptomat_native_train":{"parameters":receipt["model_parameters_trained"],"train":receipt["train_cases"],"heldout":receipt["heldout_test_cases"],"correct":receipt["heldout_correct"]},"paired_metrics":metrics,"families":[700,739],"refusal_violations":0,"external_actions":0,"GS":None,"GS_delta_awarded":0,"limitations":["synthetic metadata from original Simptomat generator; not independent human or natural organ observations","target is advisory relevance, not measured welfare or resource recovery","AGAPE weights imported unchanged; Simptomat original training rerun; no fused model or automatic promotion","no patient data, clinical inference, live intervention or paid resources"]}
    dump(out/"cases.json",rows);dump(out/"result.json",report);print(json.dumps(report,indent=2),flush=True)
if __name__=="__main__":main()
