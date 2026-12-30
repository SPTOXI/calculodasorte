"""Auditoria e validação estatística das nove modalidades, sem alterar geradores."""
from __future__ import annotations
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from validacao_estatistica_covariancia import pair_statistics,temporal_stability,walk_forward_pairs

CONFIG={
"mega_sena":("data/mega_sena_historico.json",list(range(1,61)),6,"array"),
"quina":("data/quina_historico_completo.json",list(range(1,81)),5,"object"),
"lotofacil":("data/lotofacil_historico_completo.json",list(range(1,26)),15,"object"),
"timemania":("data/timemania_historico_completo.json",list(range(1,81)),7,"object"),
"lotomania":("data/lotomania_historico_completo.json",list(range(100)),20,"object"),
"mais_milionaria":("data/mais_milionaria_historico_completo.json",list(range(1,51)),6,"object"),
"dia_de_sorte":("data/dia_de_sorte_historico_completo.json",list(range(1,32)),7,"object"),
"dupla_sena":("data/dupla_sena_historico_completo.json",list(range(1,51)),6,"dupla"),
}
def records(payload):
    if isinstance(payload,dict):
        return payload.get("sorteios",payload.get("concursos",[]))
    return payload
def validate_rows(rows,universe,k):
    errors=[]; clean=[]
    for i,row in enumerate(rows):
        vals=[int(x) for x in row]
        if len(vals)!=k: errors.append(f"linha {i}: quantidade {len(vals)} != {k}"); continue
        if len(set(vals))!=k: errors.append(f"linha {i}: repetição"); continue
        if not set(vals).issubset(set(universe)): errors.append(f"linha {i}: fora do universo"); continue
        clean.append(vals)
    return clean,errors
def analyze_draws(name,rows,universe,k):
    clean,errors=validate_rows(rows,universe,k)
    if len(clean)<2: return {"n_valid":len(clean),"errors":errors[:20],"status":"insufficient"}
    stats=pair_statistics(clean,universe)
    sig=[x for x in stats if x["significant_bh_05"]]
    return {"n_valid":len(clean),"n_invalid":len(errors),"errors_sample":errors[:10],
      "pairs_tested":len(stats),"significant_pairs_bh_05":len(sig),
      "top_pairs":stats[:15],"temporal_stability":temporal_stability(clean,universe),
      "walk_forward":walk_forward_pairs(clean,universe,train_min=min(100,max(20,len(clean)//2))),
      "status":"computed"}
def main():
    out={"method":"conditional hypergeometric pair test + Benjamini-Hochberg; temporal top-20 overlap; expanding walk-forward top-10 pair diagnostic","modalities":{}}
    for name,(path,universe,k,kind) in CONFIG.items():
        try:
            payload=json.loads((ROOT/path).read_text(encoding="utf-8"))
            rec=records(payload)
            if kind=="array": rows=rec
            elif kind=="dupla":
                r1=[x["dezenas"] for x in rec]; r2=[x["dezenas_segundo_sorteio"] for x in rec]
                out["modalities"][name]={"file":path,"first_draw":analyze_draws(name,r1,universe,k),
                                         "second_draw":analyze_draws(name,r2,universe,k)}
                continue
            else: rows=[x["dezenas"] for x in rec]
            out["modalities"][name]={"file":path,"audit":{"records":len(rows)},"analysis":analyze_draws(name,rows,universe,k)}
            if name=="mais_milionaria":
                trevos=[x["trevos"] for x in rec]
                out["modalities"][name]["trevos"]=analyze_draws(name,trevos,list(range(1,7)),2)
        except Exception as exc:
            out["modalities"][name]={"status":"error","error":str(exc)}
    # Super Sete: pair indicators across distinct columns, using a categorical pair test.
    try:
        p=json.loads((ROOT/"data/super_sete_historico_completo.json").read_text(encoding="utf-8"))
        rows=[x["dezenas"] for x in records(p)]
        valid=[r for r in rows if len(r)==7 and all(0<=int(v)<=9 for v in r)]
        pairs=[]
        for c1 in range(7):
          for c2 in range(c1+1,7):
            for a in range(10):
              for b in range(10):
                ca=sum(r[c1]==a for r in valid); cb=sum(r[c2]==b for r in valid)
                obs=sum(r[c1]==a and r[c2]==b for r in valid)
                from validacao_estatistica_covariancia import hypergeom_upper_tail
                pairs.append({"col_a":c1+1,"digit_a":a,"col_b":c2+1,"digit_b":b,
                  "observed":obs,"expected_conditional":ca*cb/len(valid),
                  "p_value":hypergeom_upper_tail(len(valid),ca,cb,obs)})
        from validacao_estatistica_covariancia import benjamini_hochberg
        q=benjamini_hochberg([x["p_value"] for x in pairs])
        for x,v in zip(pairs,q): x["q_value_bh"]=v
        pairs.sort(key=lambda x:x["q_value_bh"])
        out["modalities"]["super_sete"]={"n_valid":len(valid),"pairs_tested":len(pairs),
          "significant_pairs_bh_05":sum(x["q_value_bh"]<.05 for x in pairs),"top_pairs":pairs[:15]}
    except Exception as exc: out["modalities"]["super_sete"]={"status":"error","error":str(exc)}
    dest=ROOT/"relatorios/validacao_estatistica_covariancia.json"; dest.parent.mkdir(exist_ok=True)
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:{"status":v.get("status","computed"),"n":v.get("n_valid")} for k,v in out["modalities"].items()},ensure_ascii=False))
    print(f"Relatório: {dest.relative_to(ROOT)}")
if __name__=="__main__": main()
