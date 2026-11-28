"""Descriptives promised by the pre-registration (plano-osf.md §3, §9, §11), without outcomes.

- Included × excluded cycles (Q undefined, < 5 enrollments): share EaD, offer type, region,
  axis, enrollments, start year.
- Offer selection: Q of territory × course cells with and without an offer of the course, by axis.

The outcome columns are dropped on load.
Usage: python scripts/describe_sample.py → docs/resultados/amostra.json
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from tcc_aderencia.config import PROCESSED, ROOT
from tcc_aderencia.models.panel import MIN_ENROLL

OUT = ROOT / "docs" / "resultados" / "amostra.json"
REGIONS = {"1": "Norte", "2": "Nordeste", "3": "Sudeste", "4": "Sul", "5": "Centro-Oeste"}


def profile(d: pd.DataFrame) -> dict:
    return {
        "ciclos": len(d),
        "matriculas_mediana": float(d.matriculas.median()),
        "ead": round(float(d.ead.mean()), 4),
        "tipo_oferta": d.tipo_oferta.value_counts(normalize=True).round(4).to_dict(),
        "regiao": d.territorio.astype(str).str[0].map(REGIONS).value_counts(normalize=True)
        .round(4).to_dict(),
        "eixo_top5": d.eixo.value_counts(normalize=True).head(5).round(4).to_dict(),
        "ano_inicio_mediano": float(d.t0.median()),
    }


def main() -> None:
    idx = pd.read_parquet(PROCESSED / "indices.parquet").drop(columns=["evasao", "conclusao"])
    small = idx.matriculas < MIN_ENROLL
    no_q = idx.Q.isna() | ~np.isfinite(idx.Q)
    out = {
        "incluidos": profile(idx[~small & ~no_q]),
        "excluidos_Q_indefinido": profile(idx[~small & no_q]),
        "excluidos_menos_de_5_matriculas": profile(idx[small]),
    }
    q = pd.read_parquet(PROCESSED / "q_tabela.parquet")
    axis = idx[["curso", "eixo"]].drop_duplicates("curso")
    sel = {}
    for yr in (2014, 2018):
        cells = q[q.t_base == yr].merge(axis, on="curso")
        offered = idx[idx.t_base == yr][["territorio", "curso"]].drop_duplicates()
        cells = cells.merge(offered.assign(ofertado=True), how="left")
        cells["ofertado"] = cells.ofertado.notna() & cells.ofertado.astype(bool)
        g = cells.groupby(["eixo", "ofertado"]).Q.agg(["median", "size"]).unstack()
        sel[str(yr)] = {
            e: {"Q_mediano_sem_oferta": round(float(r[("median", False)]), 3),
                "Q_mediano_com_oferta": round(float(r[("median", True)]), 3),
                "celulas_com_oferta": int(r[("size", True)])}
            for e, r in g.iterrows() if r.notna().all()
        }
    out["selecao_oferta"] = sel
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1)[:3000])


if __name__ == "__main__":
    main()
