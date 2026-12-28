"""Camada experimental de covariância e associação para modalidades lotéricas.

Este módulo é isolado dos geradores canônicos. Para sorteios de k elementos sem
reposição, calcula covariância/correlação de indicadores binários e compara a
coocorrência observada com a expectativa hipergeométrica. Para modalidades
posicionais (Super Sete), calcula associações entre categorias de colunas
distintas, sem misturar posições incompatíveis.
"""
from __future__ import annotations

from collections import Counter
from itertools import combinations
from math import sqrt
from typing import Any, Iterable, Sequence


def _validate_draws(draws: Sequence[Sequence[int]], universe: Iterable[int],
                    picks_per_draw: int) -> tuple[list[list[int]], list[int]]:
    values = list(universe)
    if not values or len(set(values)) != len(values):
        raise ValueError("O universo deve conter valores únicos.")
    allowed = set(values)
    clean: list[list[int]] = []
    for index, draw in enumerate(draws):
        row = [int(x) for x in draw]
        if len(row) != picks_per_draw:
            raise ValueError(f"Sorteio {index}: esperado {picks_per_draw} valores.")
        if len(set(row)) != len(row):
            raise ValueError(f"Sorteio {index}: valores repetidos.")
        if not set(row).issubset(allowed):
            raise ValueError(f"Sorteio {index}: valor fora do universo.")
        clean.append(row)
    if len(clean) < 2:
        raise ValueError("São necessários pelo menos dois sorteios.")
    return clean, values


def analyze_binary_draws(draws: Sequence[Sequence[int]], universe: Iterable[int],
                         picks_per_draw: int) -> dict[str, Any]:
    """Matriz de associação para sorteios uniformes de k elementos sem reposição.

    A matriz contém covariância amostral, correlação amostral, coocorrência,
    expectativa hipergeométrica, lift e z-score aproximado por par.
    O z-score é diagnóstico exploratório; a correção por múltiplos testes e
    a validação temporal são necessárias antes de qualquer conclusão.
    """
    clean, values = _validate_draws(draws, universe, picks_per_draw)
    n_draws, n, k = len(clean), len(values), picks_per_draw
    index = {v: i for i, v in enumerate(values)}
    counts = Counter(x for draw in clean for x in draw)
    pair_counts: Counter[tuple[int, int]] = Counter()
    for draw in clean:
        pair_counts.update(tuple(sorted((a, b), key=index.get)) for a, b in combinations(draw, 2))

    p = k / n
    expected_pair_probability = k * (k - 1) / (n * (n - 1))
    theoretical_covariance = expected_pair_probability - p * p
    rows = []
    for a, b in combinations(values, 2):
        ca, cb = counts[a], counts[b]
        joint = pair_counts[tuple(sorted((a, b), key=index.get))]
        pa, pb, pab = ca / n_draws, cb / n_draws, joint / n_draws
        covariance = pab - pa * pb
        denom = sqrt(max(pa * (1 - pa) * pb * (1 - pb), 0.0))
        correlation = covariance / denom if denom else 0.0
        expected = n_draws * expected_pair_probability
        variance = n_draws * expected_pair_probability * (1 - expected_pair_probability)
        z_score = (joint - expected) / sqrt(variance) if variance > 0 else 0.0
        rows.append({
            "a": a, "b": b, "count_a": ca, "count_b": cb,
            "cooccurrences": joint, "expected_cooccurrences": expected,
            "covariance": covariance, "theoretical_covariance": theoretical_covariance,
            "excess_covariance": covariance - theoretical_covariance,
            "correlation": correlation,
            "lift_vs_uniform": (pab / expected_pair_probability) if expected_pair_probability else 0.0,
            "z_approx": z_score,
        })
    rows.sort(key=lambda r: (abs(r["excess_covariance"]), abs(r["z_approx"])), reverse=True)
    return {
        "n_draws": n_draws, "universe_size": n, "picks_per_draw": k,
        "expected_single_frequency": p,
        "expected_pair_probability": expected_pair_probability,
        "theoretical_pair_covariance": theoretical_covariance,
        "pairs": rows,
        "warning": "Associação histórica não implica causalidade nem previsão; z aproximado não corrige múltiplas comparações."
    }


def analyze_positional_draws(draws: Sequence[Sequence[int]],
                             categories: Sequence[Iterable[int]]) -> dict[str, Any]:
    """Associação categórica entre colunas/posições distintas (ex.: Super Sete).

    Cada linha contém exatamente um valor por posição. Pares dentro da mesma
    posição não são calculados porque são mutuamente exclusivos por construção.
    """
    if len(draws) < 2 or not categories:
        raise ValueError("Informe ao menos dois sorteios e uma posição.")
    allowed = [set(c) for c in categories]
    if any(not c for c in allowed):
        raise ValueError("Cada posição precisa ter categorias válidas.")
    clean = []
    for i, draw in enumerate(draws):
        row = [int(x) for x in draw]
        if len(row) != len(allowed):
            raise ValueError(f"Sorteio {i}: quantidade de posições incorreta.")
        for col, value in enumerate(row):
            if value not in allowed[col]:
                raise ValueError(f"Sorteio {i}: valor inválido na posição {col}.")
        clean.append(row)

    n_draws = len(clean)
    result = []
    for c1 in range(len(allowed)):
        for c2 in range(c1 + 1, len(allowed)):
            for a in sorted(allowed[c1]):
                for b in sorted(allowed[c2]):
                    xa = [row[c1] == a for row in clean]
                    xb = [row[c2] == b for row in clean]
                    pa = sum(xa) / n_draws
                    pb = sum(xb) / n_draws
                    pab = sum(x and y for x, y in zip(xa, xb)) / n_draws
                    cov = pab - pa * pb
                    den = sqrt(max(pa * (1 - pa) * pb * (1 - pb), 0.0))
                    result.append({
                        "position_a": c1 + 1, "value_a": a,
                        "position_b": c2 + 1, "value_b": b,
                        "count_a": sum(xa), "count_b": sum(xb),
                        "cooccurrences": sum(x and y for x, y in zip(xa, xb)),
                        "covariance": cov,
                        "correlation": cov / den if den else 0.0,
                        "lift": pab / (pa * pb) if pa * pb else 0.0,
                    })
    result.sort(key=lambda r: abs(r["covariance"]), reverse=True)
    return {"n_draws": n_draws, "positions": len(allowed), "pairs": result}


def analyze_categorical_series(series: Sequence[Any]) -> dict[str, Any]:
    """Matriz de associação entre categorias de uma variável por concurso.

    Útil para mês da sorte ou Time do Coração; uma variável isolada não possui
    pares simultâneos dentro do mesmo concurso, então retorna apenas frequências.
    """
    if len(series) < 2:
        raise ValueError("São necessários ao menos dois registros.")
    counts = Counter(series)
    total = len(series)
    return {
        "n_draws": total,
        "frequencies": [
            {"category": str(value), "count": count, "frequency": count / total}
            for value, count in counts.most_common()
        ],
        "note": "Uma única categoria por concurso permite análise de frequência; associação exige outra variável observada no mesmo concurso."
    }


def load_draws_json(payload: Any, field: str = "dezenas") -> list[list[int]]:
    """Normaliza formatos históricos comuns do repositório."""
    if isinstance(payload, dict):
        payload = payload.get("sorteios", payload.get("concursos", payload))
    if not isinstance(payload, list):
        raise ValueError("Formato histórico não reconhecido.")
    draws = []
    for item in payload:
        if isinstance(item, list):
            draws.append([int(x) for x in item])
        elif isinstance(item, dict) and field in item:
            draws.append([int(x) for x in item[field]])
        else:
            raise ValueError(f"Registro sem campo {field!r}.")
    return draws
