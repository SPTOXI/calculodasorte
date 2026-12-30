"""Executa a camada experimental nas nove modalidades usando os JSONs do repositório.

A execução é coberta pelo workflow validar_covariancia.yml.

Uso: python scripts/avaliar_covariancia_todas_loterias.py
Gera relatorios/covariancia_todas_loterias.json. Não altera jogos nem geradores.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from matriz_covariancia_loterias import (
    analyze_binary_draws, analyze_positional_draws,
    analyze_categorical_series, load_draws_json,
)

CONFIG = {
    "mega_sena": ("data/mega_sena_historico.json", 60, 6, "array"),
    "quina": ("data/quina_historico_completo.json", 80, 5, "object"),
    "lotofacil": ("data/lotofacil_historico_completo.json", 25, 15, "object"),
    "timemania": ("data/timemania_historico_completo.json", 80, 7, "object"),
    "lotomania": ("data/lotomania_historico_completo.json", 100, 20, "object"),
    "mais_milionaria": ("data/mais_milionaria_historico_completo.json", 50, 6, "object"),
    "dia_de_sorte": ("data/dia_de_sorte_historico_completo.json", 31, 7, "object"),
    "dupla_sena": ("data/dupla_sena_historico_completo.json", 50, 6, "dupla"),
    "super_sete": ("data/super_sete_historico_completo.json", 10, 7, "positional"),
}


def read_json(relative_path: str):
    with (ROOT / relative_path).open(encoding="utf-8") as f:
        return json.load(f)


def analyze_one(name: str, config: tuple) -> dict:
    relative_path, universe_size, picks, kind = config
    payload = read_json(relative_path)
    if kind == "array":
        draws = load_draws_json(payload)
    elif kind == "object":
        draws = load_draws_json(payload, "dezenas")
    elif kind == "dupla":
        draws1 = load_draws_json(payload, "dezenas")
        draws2 = load_draws_json(payload, "dezenas_segundo_sorteio")
        return {
            "arquivo": relative_path,
            "sorteios_primeiro": len(draws1),
            "sorteios_segundo": len(draws2),
            "primeiro_sorteio": analyze_binary_draws(draws1, range(1, universe_size + 1), picks),
            "segundo_sorteio": analyze_binary_draws(draws2, range(1, universe_size + 1), picks),
        }
    else:
        positional = load_draws_json(payload, "dezenas")
        report = analyze_positional_draws(positional, [range(10) for _ in range(7)])
        return {"arquivo": relative_path, "sorteios": len(positional), "posicional": report}

    report = {
        "arquivo": relative_path,
        "sorteios": len(draws),
        "associacao_dezenas": analyze_binary_draws(
            draws, range(0 if name == "lotomania" else 1, universe_size if name == "lotomania" else universe_size + 1),
            picks
        ),
    }

    if name == "mais_milionaria":
        report["trevos"] = analyze_binary_draws(
            load_draws_json(payload, "trevos"), range(1, 7), 2
        )
    elif name == "dia_de_sorte":
        report["mes_da_sorte"] = analyze_categorical_series([x["mes"] for x in payload])
    elif name == "timemania":
        report["time_do_coracao"] = analyze_categorical_series([x["time_coracao"] for x in payload])

    return report


def main() -> None:
    results = {}
    for name, config in CONFIG.items():
        try:
            results[name] = analyze_one(name, config)
            print(f"{name}: processado")
        except Exception as exc:
            results[name] = {"erro": str(exc)}
            print(f"{name}: ERRO — {exc}")
    out_dir = ROOT / "relatorios"
    out_dir.mkdir(exist_ok=True)
    output = out_dir / "covariancia_todas_loterias.json"
    output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Relatório salvo em: {output.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
