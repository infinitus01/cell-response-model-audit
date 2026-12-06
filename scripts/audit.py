"""CPU-only artifact QA and scoring on already decoded, matched inputs."""
import argparse,csv,hashlib,json,math,re,sys
from pathlib import Path

def need(condition,message):
    if not condition:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def canonical_ids(ids):
    need(isinstance(ids,list) and all(type(n) is int and n>=0 for n in ids),
         "token IDs must be non-negative integers")
    return json.dumps(ids,separators=(",",":")).encode("utf-8")

def stop_status(ids,cap,eos,pad):
    canonical_ids(ids)
    need(type(cap) is int and cap>0, "invalid cap")
    need(isinstance(eos,list) and eos and all(type(t) is int and t>=0 for t in eos)
         and len(eos)==len(set(eos)) and type(pad) is int and pad>=0 and pad not in eos,
         "invalid special tokens")
    if not ids or len(ids)>cap:
        return "invalid"
    idx=next((i for i,t in enumerate(ids) if t in eos),None)
    body=ids if idx is None else ids[:idx]
    if not body or pad in body or (idx is not None and any(t!=pad for t in ids[idx+1:])):
        return "invalid"
    if idx is not None:
        return "natural"
    return "truncated" if len(ids)==cap else "invalid"

def parse_signed(text,vocab,policy):
    need(policy in {"reject","keep_first","keep_last"},"unknown duplicate policy")
    retained={}
    duplicates=0
    for term in text.split():
        need(re.fullmatch(r"[+-][A-Z][A-Z0-9_]*",term) and term[1:] in vocab,"unknown or malformed entry")
        key,sign=term[1:],term[0]
        if key in retained:
            duplicates+=1
            need(retained[key]==sign,"conflicting duplicate")
            need(policy!="reject","duplicate found")
            if policy=="keep_first":
                continue
            del retained[key]
        retained[key]=sign
    need(bool(retained),"nothing parsed")
    return dict(order=[sign+key for key,sign in retained.items()],duplicates=duplicates)

def score(rows):
    cols=["feature","target","prior","model"]
    need(bool(rows),"no scoring rows")
    need(all(list(row)==cols for row in rows),"unexpected scoring columns")
    features=[r["feature"] for r in rows]
    need(all(features) and len(features)==len(set(features)),"duplicate or missing feature")
    vals=[[float(r[c]) for c in cols[1:]] for r in rows]
    need(all(math.isfinite(v) for r in vals for v in r),"non-finite value")
    errors=[[abs(t),abs(p-t),abs(m-t)] for t,p,m in vals]
    return {k:math.fsum(x)/len(rows) for k,x in zip(("no_change_mae","prior_mae","model_mae"),zip(*errors))}

def flat(root,name):
    need(isinstance(name,str) and Path(name).name==name and name not in {"",".",".."}, "fixture path must be a basename")
    p=root/name
    need(p.is_file() and not p.is_symlink(),"missing fixture or symlink")
    return p.read_bytes()

def replay(root):
    spec=json.loads(flat(root,"contract.json"))
    need(spec["synthetic"] is True,"this demo runner accepts only synthetic contracts")
    raw=flat(root,"prompt.txt")
    need(sha(raw)==spec["prompt_sha256"],"prompt SHA-256 mismatch")
    inputs=json.loads(flat(root,"input_ids.json"))
    need(sha(canonical_ids(inputs))==spec["input_ids_sha256"], "input IDs SHA-256 mismatch")
    generation=flat(root,"generation.json")
    need(sha(generation)==spec["generation_sha256"],"generation SHA-256 mismatch")
    ids=json.loads(generation)
    stops={k:stop_status(v,spec["max_new_tokens"],spec["eos_ids"],spec["pad_id"]) for k,v in ids.items()}
    need(stops==spec["expected_stop"],"stop classes differ")
    parsed={k:parse_signed(spec["signed_fixture"],set(spec["vocabulary"]),k)
            for k in ("keep_first","keep_last")}
    data=flat(root,"decoded_scores.csv")
    need(sha(data)==spec["decoded_scores_sha256"],"score table SHA-256 mismatch")
    return dict(synthetic=True,scope="preflight, stop classification, parser QA, post-decoder scoring",stop=stops,parser_demo=parsed,score=score(list(csv.DictReader(data.decode("utf-8").splitlines()))))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("fixture_dir",type=Path);args=p.parse_args()
    try:
        print(json.dumps(replay(args.fixture_dir),indent=2,allow_nan=False))
        return 0
    except (ValueError,KeyError,OSError,TypeError) as e:
        print(f"HOLD: {e}",file=sys.stderr)
        return 2

if __name__=="__main__":
    sys.exit(main())
