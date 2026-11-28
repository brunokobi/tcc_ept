"""Placebos (spec 04, plano-osf.md §9).

- `territory_placebo`: Q taken from a random territory in another state (one draw).
- `axis_placebo`: Q of a random course from another technological axis, same territory.
- `lead_shock`: S of the next cycle of the same offer (pre-trend test).

All return a copy of the panel with the placebo index in column `q_placebo` (NaN where the
lookup has no value). `q_table`: territorio, curso, t_base, Q for every territory × course × year.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def _lookup(panel: pd.DataFrame, q_table: pd.DataFrame, terr: pd.Series, course: pd.Series):
    key = pd.DataFrame({"territorio": terr.to_numpy(), "curso": course.to_numpy(),
                        "t_base": panel.t_base.to_numpy()})
    return key.merge(q_table[["territorio", "curso", "t_base", "Q"]], how="left")["Q"].to_numpy()


def territory_placebo(panel: pd.DataFrame, q_table: pd.DataFrame, rng: np.random.Generator,
                      uf: str = "uf") -> pd.DataFrame:
    """Each territory is mapped to one random territory of a different state."""
    terr = q_table[["territorio"]].drop_duplicates()
    terr["uf"] = terr.territorio.astype(str).str[:2]
    pool = terr.territorio.to_numpy()
    pool_uf = terr.uf.to_numpy()
    mapping = {}
    for t in panel.territorio.unique():
        cand = pool[pool_uf != str(t)[:2]]
        mapping[t] = cand[rng.integers(len(cand))]
    out = panel.copy()
    out["q_placebo"] = _lookup(out, q_table, out.territorio.map(mapping), out.curso)
    return out


def axis_placebo(panel: pd.DataFrame, q_table: pd.DataFrame, course_axis: pd.DataFrame,
                 rng: np.random.Generator) -> pd.DataFrame:
    """Each course is mapped to one random course of another axis (course_axis: curso, eixo)."""
    ca = course_axis.drop_duplicates("curso")
    axis = dict(zip(ca.curso, ca.eixo, strict=True))
    courses = ca.curso.to_numpy()
    axes = ca.eixo.to_numpy()
    mapping = {}
    for c in panel.curso.unique():
        cand = courses[axes != axis.get(c)]
        mapping[c] = cand[rng.integers(len(cand))]
    out = panel.copy()
    out["q_placebo"] = _lookup(out, q_table, out.territorio, out.curso.map(mapping))
    return out


def lead_shock(panel: pd.DataFrame, s: str = "S") -> pd.DataFrame:
    """S of the next cycle (by start year) of the same offer; NaN for the last cycle."""
    out = panel.copy()
    nxt = (out[["oferta_id", "t0", s]].groupby(["oferta_id", "t0"], as_index=False)[s].mean()
           .sort_values(["oferta_id", "t0"]))
    nxt["s_lead"] = nxt.groupby("oferta_id")[s].shift(-1)
    return out.merge(nxt[["oferta_id", "t0", "s_lead"]], on=["oferta_id", "t0"], how="left")
