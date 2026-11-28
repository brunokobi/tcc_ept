"""Analysis sample, robustness variants and the pre-registered specifications (plano-osf.md).

H1a / H2: Λ(β₁q + β₃q×EaD + γX + δ_campus×t + η_curso×t)        (fractional logit + LPM mirror)
H1b:      Λ(β₂S + β₄S×Subsequente + γX + α_oferta + τ_t)          (2SLS with B, LPM reduced form)

q is Q standardized (sd = 1) in the analytic sample; t = start year of the cycle.
Controls X: ln(enrollments) and planned duration in years.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from tcc_aderencia.models import fe as fe_mod
from tcc_aderencia.models import fractional

CONTROLS = ["ln_mat", "duracao"]
FE_H1A = [("campus", "t"), ("curso", "t")]
FE_H1B = [("oferta_id",), ("t",)]
MIN_ENROLL = 5
UF_2019 = {"53", "28"}  # DF and SE: RAIS 2019 incomplete in public administration (P16)


def analysis_sample(idx: pd.DataFrame, min_enroll: int = MIN_ENROLL) -> pd.DataFrame:
    """Inclusion rules (plano-osf.md §3) and derived columns. Q may be NaN here; each model
    drops the rows it cannot use."""
    d = idx[idx.matriculas >= min_enroll].copy()
    d["t"] = d.t0
    d["ln_mat"] = np.log(d.matriculas)
    d["duracao"] = d.t1 - d.t0
    d["ead"] = d.ead.astype(float)
    d["subsequente"] = (d.tipo_oferta == "Subsequente").astype(float)
    d["uf"] = d.territorio.astype(str).str[:2]
    return d.reset_index(drop=True)


def standardize(s: pd.Series) -> pd.Series:
    return (s - s.mean()) / s.std()


def q_zero(d: pd.DataFrame) -> pd.DataFrame:
    """R-zero: ln(QL + ε) with ε = smallest positive QL of the course in the base year, plus a
    dummy for L = 0 (ADR-0005)."""
    out = d.copy()
    eps = out[out.QL > 0].groupby(["curso", "t_base"]).QL.min().rename("eps")
    out = out.merge(eps, on=["curso", "t_base"], how="left")
    zero = (out.L == 0) & out.eps.notna()
    out["L_zero"] = zero.astype(float)
    out["Q_zero"] = np.where(zero, np.log(out.eps), out.Q)
    return out.drop(columns="eps")


def variant(d: pd.DataFrame, name: str) -> tuple[pd.DataFrame, list[str]]:
    """Panel with column `q` for a robustness variant, plus extra controls."""
    out, extra = d.copy(), []
    col = {"principal": "Q", "R1": "R1", "R2": "R2", "R3": "R3", "R5": "R5",
           "R-conf": "Q_conf", "R-T1": "Q_T1"}.get(name, "Q")
    if name == "R-zero":
        out = q_zero(out)
        col, extra = "Q_zero", ["L_zero"]
    if name == "R-2019":
        hit = out.uf.isin(UF_2019) & ((out.t_base == 2019) | (out.t0 == 2019) | (out.t1 == 2019))
        out = out[~hit]
    if col not in out:
        raise KeyError(f"variant {name}: column {col} missing (rebuild indices)")
    out = out[out[col].notna() & np.isfinite(out[col])].copy()
    out["q"] = standardize(out[col])
    out["q_ead"] = out.q * out.ead
    return out, extra


def fit_h1a_h2(d: pd.DataFrame, outcome: str, extra: list[str] | None = None,
               model: str = "logit"):
    x = ["q", "q_ead", *CONTROLS, *(extra or [])]
    if model == "logit":
        return fractional.fit(d, outcome, x, FE_H1A)
    return fe_mod.fit_linear(d, outcome, x, FE_H1A)


def h1b_frame(d: pd.DataFrame) -> pd.DataFrame:
    out = d[d.S.notna() & d.B.notna() & np.isfinite(d.S) & np.isfinite(d.B)].copy()
    out["s_sub"] = out.S * out.subsequente
    out["b_sub"] = out.B * out.subsequente
    return out


def fit_h1b(d: pd.DataFrame, outcome: str):
    """2SLS: S and S×Subsequente instrumented by B and B×Subsequente; plus reduced form."""
    f = h1b_frame(d)
    iv = fe_mod.fit_iv(f, outcome, ["S", "s_sub"], ["B", "b_sub"], CONTROLS, FE_H1B)
    rf = fe_mod.fit_linear(f, outcome, ["B", "b_sub", *CONTROLS], FE_H1B)
    return iv, rf


HETEROGENEITY = {"eixo": "eixo", "regiao": "regiao", "tipo_oferta": "tipo_oferta"}
REGIONS = {"1": "Norte", "2": "Nordeste", "3": "Sudeste", "4": "Sul", "5": "Centro-Oeste"}


def fit_heterogeneity(d: pd.DataFrame, outcome: str, dim: str, min_cycles: int = 200):
    """Exploratory (plano-osf.md §10): slope of q by group, Λ(Σ_g β_g·q·1[g] + β₃·q×EaD + ...).

    Groups with fewer than `min_cycles` cycles are pooled into "outros"."""
    v, extra = variant(d, "principal")
    if dim == "regiao":
        v["regiao"] = v.territorio.astype(str).str[0].map(REGIONS)
    g = v[dim].astype(str)
    small = g.map(g.value_counts()) < min_cycles
    g = g.where(~small, "outros")
    cols = []
    for level in sorted(g.unique()):
        name = f"q|{level}"
        v[name] = v.q * (g == level)
        cols.append(name)
    x = [*cols, "q_ead", *CONTROLS, *extra]
    return fractional.fit(v, outcome, x, FE_H1A), cols
