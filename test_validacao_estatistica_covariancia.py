import pytest
from validacao_estatistica_covariancia import hypergeom_upper_tail, benjamini_hochberg, pair_statistics, walk_forward_pairs

def test_hypergeom_tail_known_case():
    # N=10, K=4, n=3, P(X>=2) = 1/3
    assert hypergeom_upper_tail(10,4,3,2) == pytest.approx(1/3)

def test_bh_monotone_and_bounded():
    q=benjamini_hochberg([0.01,0.04,0.03,0.8])
    assert q == pytest.approx([0.04,0.0533333333,0.0533333333,0.8])

def test_pair_stats_conditional_and_bh():
    rows=pair_statistics([[1,2],[1,3],[1,2],[2,3]], [1,2,3,4])
    pair=next(x for x in rows if (x["a"],x["b"])==(1,2))
    assert pair["observed"]==2
    assert 0 <= pair["q_value_bh"] <= 1

def test_walkforward_requires_minimum():
    assert walk_forward_pairs([[1,2],[1,3]], [1,2,3,4])["targets"]==0
