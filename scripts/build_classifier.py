"""Classifier T and path O (spec 02): every step before scripts/evaluate_test.py.

Steps (all by default, or pick with --etapas):
- baseline:   TF-IDF candidates and axes → map_t_baseline_{candidatos,eixos}.parquet
- embeddings: sentence-transformers candidates and axes → map_t_emb_{candidatos,eixos}.parquet
- caminho_o:  w_O from RAIS occupations (CBO) → map_w_o.parquet
- llm:        each LLM in llm.DEFAULT_MODELS on all 1,332 subclasses, with the TF-IDF candidates
              as hints → map_t_llm_<provider>.parquet; and on the dev split only →
              map_t_llm_dev_<provider>.parquet (used to fix the decision rule before the test).

The LLM step reads answers from the disk cache (.cache/llm) when the prompt is unchanged, so it
reproduces the published run without new API calls; a cache miss needs OPENROUTER_API_KEY.

Usage: python scripts/build_classifier.py [--etapas baseline embeddings caminho_o llm]
"""

from __future__ import annotations

import argparse

import pandas as pd

from tcc_aderencia.classifier import baseline, embeddings, llm, occupations
from tcc_aderencia.classifier.texts import comprises
from tcc_aderencia.config import DATA, PROCESSED, REFERENCE

STEPS = ("baseline", "embeddings", "caminho_o", "llm")


def save_rank(prefix: str, result) -> None:
    candidates, axes = result
    candidates.to_parquet(PROCESSED / f"map_t_{prefix}_candidatos.parquet")
    axes.to_parquet(PROCESSED / f"map_t_{prefix}_eixos.parquet")
    print(f"{prefix}: {axes.cnae_subclasse.nunique()} subclasses")


def run_llm() -> None:
    cnct = pd.read_csv(DATA / "external" / "cnct4_cursos.csv")
    cnae = pd.read_csv(DATA / "external" / "cnae_subclasses.csv", dtype=str)
    items = (cnae.assign(compreende=cnae.observacoes.map(comprises))
             [["cnae_subclasse", "descricao", "compreende"]].sort_values("cnae_subclasse"))
    cand = pd.read_parquet(PROCESSED / "map_t_baseline_candidatos.parquet")
    gold = pd.read_csv(REFERENCE / "gold_v1.csv", dtype=str)
    dev = items[items.cnae_subclasse.isin(gold[gold.split == "dev"].cnae_subclasse)]
    for model in llm.DEFAULT_MODELS:
        tag = model.split("/")[0]
        d = llm.classify(dev, cand, model, cnct)
        d.to_parquet(PROCESSED / f"map_t_llm_dev_{tag}.parquet")
        a = llm.classify(items, cand, model, cnct)
        a.to_parquet(PROCESSED / f"map_t_llm_{tag}.parquet")
        print(f"{model}: dev {len(d)}, todas {len(a)} ({a.eixo_pred.notna().mean():.3f} válidas)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--etapas", nargs="+", choices=STEPS, default=list(STEPS))
    steps = ap.parse_args().etapas
    if "baseline" in steps:
        save_rank("baseline", baseline.classify())
    if "embeddings" in steps:
        save_rank("emb", embeddings.rank_candidates())
    if "caminho_o" in steps:
        w = occupations.build_w_o(occupations.subclass_occupation(), occupations.course_cbo())
        w.to_parquet(PROCESSED / "map_w_o.parquet")
        print(f"caminho O: {len(w)} pares subclasse × curso")
    if "llm" in steps:
        run_llm()


if __name__ == "__main__":
    main()
