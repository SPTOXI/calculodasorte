import pytest

from matriz_covariancia_loterias import (
    analyze_binary_draws, analyze_positional_draws, analyze_categorical_series,
    load_draws_json,
)


def test_binary_draws_matches_hypergeometric_reference():
    draws = [[1, 2], [1, 3], [2, 3], [1, 2]]
    result = analyze_binary_draws(draws, range(1, 5), 2)
    assert result["n_draws"] == 4
    assert result["universe_size"] == 4
    assert result["expected_pair_probability"] == pytest.approx(1 / 6)
    assert len(result["pairs"]) == 6
    pair12 = next(p for p in result["pairs"] if (p["a"], p["b"]) == (1, 2))
    assert pair12["cooccurrences"] == 2
    assert pair12["lift_vs_uniform"] == pytest.approx(3.0)


def test_binary_draws_rejects_duplicates_and_wrong_size():
    with pytest.raises(ValueError):
        analyze_binary_draws([[1, 1], [2, 3]], range(1, 5), 2)
    with pytest.raises(ValueError):
        analyze_binary_draws([[1], [2, 3]], range(1, 5), 2)


def test_positional_draws_only_cross_position_pairs():
    result = analyze_positional_draws(
        [[0, 1, 2], [0, 2, 2], [1, 1, 3]],
        [range(10), range(10), range(10)],
    )
    assert result["positions"] == 3
    assert all(p["position_a"] != p["position_b"] for p in result["pairs"])


def test_categorical_series():
    result = analyze_categorical_series(["Jan", "Fev", "Jan"])
    assert result["frequencies"][0]["category"] == "Jan"
    assert result["frequencies"][0]["count"] == 2


def test_load_draws_json_formats():
    assert load_draws_json([[1, 2], [2, 3]]) == [[1, 2], [2, 3]]
    assert load_draws_json({"sorteios": [{"dezenas": [1, 2]}]}) == [[1, 2]]
