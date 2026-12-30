"""Testes estatísticos adicionais para a camada de covariância.

Inclui p-valores hipergeométricos condicionais às marginais, correção BH,
estabilidade temporal e backtest walk-forward descritivo de pares.
"""
from __future__ import annotations
from math import comb, sqrt
try:
    from scipy.stats import hypergeom as _scipy_hypergeom
except Exception:
    _scipy_hypergeom = None
from itertools import combinations
from typing import Sequence


def hypergeom_upper_tail(population: int, successes: int, draws: int, observed: int) -> float:
    lo=max(0, draws-(population-successes))
    hi=min(draws, successes)
    if observed <= lo:
        return 1.0
    if _scipy_hypergeom is not None:
        return float(_scipy_hypergeom.sf(observed-1, population, successes, draws))
    den=comb(population, draws)
    return min(1.0, sum(comb(successes,x)*comb(population-successes,draws-x)
                        for x in range(max(lo,observed),hi+1))/den)


def benjamini_hochberg(p_values: Sequence[float]) -> list[float]:
    m=len(p_values)
    if not m:
        return []
    order=sorted(range(m), key=lambda i:p_values[i])
    adjusted=[1.0]*m
    running=1.0
    for rank_idx in range(m-1,-1,-1):
        i=order[rank_idx]
        rank=rank_idx+1
        running=min(running, p_values[i]*m/rank)
        adjusted[i]=min(1.0,running)
    return adjusted


def pair_statistics(draws: Sequence[Sequence[int]], universe: Sequence[int]) -> list[dict]:
    n=len(draws)
    counts={v:sum(v in row for row in draws) for v in universe}
    out=[]
    for a,b in combinations(universe,2):
        observed=sum(a in row and b in row for row in draws)
        p=hypergeom_upper_tail(n,counts[a],counts[b],observed)
        expected=counts[a]*counts[b]/n if n else 0.0
        out.append({"a":a,"b":b,"count_a":counts[a],"count_b":counts[b],
                    "observed":observed,"expected_conditional":expected,
                    "lift_conditional":observed/expected if expected else 0.0,
                    "p_value":p})
    q=benjamini_hochberg([x["p_value"] for x in out])
    for row,adj in zip(out,q):
        row["q_value_bh"]=adj
        row["significant_bh_05"]=adj<0.05
    return sorted(out,key=lambda x:(x["q_value_bh"],-x["lift_conditional"]))


def temporal_stability(draws: Sequence[Sequence[int]], universe: Sequence[int], top_k:int=20) -> dict:
    n=len(draws)
    cuts=[draws[:n//3],draws[n//3:2*n//3],draws[2*n//3:]]
    sets=[]
    for block in cuts:
        if len(block)<2:
            sets.append(set()); continue
        stats=pair_statistics(block,universe)
        sets.append({(r["a"],r["b"]) for r in stats[:top_k]})
    overlaps=[]
    for i,j in ((0,1),(0,2),(1,2)):
        union=sets[i]|sets[j]
        overlaps.append({"blocks":[i+1,j+1],"intersection":len(sets[i]&sets[j]),
                         "union":len(union),"jaccard":len(sets[i]&sets[j])/len(union) if union else 0.0})
    return {"block_sizes":[len(x) for x in cuts],"top_k":top_k,"overlap":overlaps}


def walk_forward_pairs(draws: Sequence[Sequence[int]], universe: Sequence[int],
                       train_min:int=100, top_k:int=10) -> dict:
    """Walk-forward incremental: ranking por lift condicional, sem recomputar testes exatos."""
    from collections import Counter
    n_universe=len(universe)
    if len(draws)<=train_min:
        return {"targets":0,"status":"insufficient_history"}
    single=Counter(x for row in draws[:train_min] for x in row)
    pair=Counter()
    for row in draws[:train_min]:
        pair.update(tuple(sorted(x)) for x in combinations(row,2))
    n_train=train_min
    observations=[]
    all_pairs=list(combinations(universe,2))
    for target in range(train_min,len(draws)):
        ranked=sorted(all_pairs,key=lambda ab:(
            -(pair[tuple(sorted(ab))] / (single[ab[0]]*single[ab[1]]/n_train)
              if single[ab[0]] and single[ab[1]] else 0.0),
            -pair[tuple(sorted(ab))],ab))
        chosen=ranked[:top_k]
        actual=set(draws[target])
        hits=sum(a in actual and b in actual for a,b in chosen)
        k=len(actual)
        null_p=k*(k-1)/(n_universe*(n_universe-1))
        observations.append((hits,top_k*null_p))
        row=draws[target]
        single.update(row)
        pair.update(tuple(sorted(x)) for x in combinations(row,2))
        n_train+=1
    actual_mean=sum(x[0] for x in observations)/len(observations)
    expected_mean=sum(x[1] for x in observations)/len(observations)
    vals=[x[0]-x[1] for x in observations]
    mean=sum(vals)/len(vals)
    se=(sum((x-mean)**2 for x in vals)/(len(vals)-1))**0.5/(len(vals)**0.5) if len(vals)>1 else 0.0
    return {"targets":len(observations),"training_min":train_min,"top_k":top_k,
            "mean_pair_hits":actual_mean,"null_expected_pair_hits":expected_mean,
            "mean_excess":actual_mean-expected_mean,"standard_error_excess":se,
            "descriptive_z":(actual_mean-expected_mean)/se if se else None,
            "warning":"Diagnóstico exploratório; pares selecionados são dependentes e este z não é teste confirmatório."}
