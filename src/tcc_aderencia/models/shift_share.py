"""Shift-share (Bartik) diagnostics (spec 03/04, ADR-0005).

The instrument itself is built in `index.aderencia.shift_share`; 2SLS is `models.fe.fit_iv`.
Here: Rotemberg weights (Goldsmith-Pinkham, Sorkin & Swift 2020), which show which subclasses
drive the identification.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def rotemberg_weights(components: pd.DataFrame, x_tilde: pd.Series, w: pd.Series,
                      top: int = 10) -> pd.DataFrame:
    """α_k = Σ_i w_i z_ik g_ik x̃_i / Σ_i w_i B_i x̃_i, with B_i = Σ_k z_ik g_ik.

    components: row id `i` (index of x_tilde/w), `cnae_subclasse`, `z` (share), `g` (shock).
    x_tilde: the endogenous regressor S after partialling out FE and controls.
    The α_k sum to 1; negative weights flag subclasses that push the 2SLS estimate the other way.
    """
    c = components.copy()
    c["num"] = c.z * c.g * c.i.map(x_tilde) * c.i.map(w)
    total = c.num.sum()
    out = c.groupby("cnae_subclasse", as_index=False).agg(
        num=("num", "sum"), g_medio=("g", "mean"), z_medio=("z", "mean")
    )
    out["alpha"] = out.num / total
    out = out.drop(columns="num").sort_values("alpha", key=np.abs, ascending=False)
    return out.head(top).reset_index(drop=True) if top else out.reset_index(drop=True)


def _shock_frame(components: pd.DataFrame, w: pd.Series, cols: dict[str, pd.Series]):
    """Exposure-weighted shock-level averages (Borusyak, Hull & Jaravel 2022).

    A shock k is a subclass in a period (t0 → t1) when `components` has t0 and t1 (cycles differ
    in their years), otherwise a subclass. s_k = Σ_i w_i z_ik; for each column v:
    v̄_k = Σ_i w_i z_ik v_i / s_k; g_k is the exposure-weighted mean of g_ik (the leave-one-out
    shocks differ slightly across territories).
    """
    keys = [k for k in ("cnae_subclasse", "t0", "t1") if k in components]  # shock = subclass × period
    c = components[["i", *keys, "z", "g"]].copy()
    c["e"] = c.z * c.i.map(w)
    agg = {"s": ("e", "sum")}
    c["eg"] = c.e * c.g
    agg["g"] = ("eg", "sum")
    for name, series in cols.items():
        c[f"e_{name}"] = c.e * c.i.map(series)
        agg[name] = (f"e_{name}", "sum")
    k = c.groupby(keys).agg(**agg)
    for col in ["g", *cols]:
        k[col] = k[col] / k.s
    k = k[k.s > 0]
    k["g"] = k.g - np.average(k.g, weights=k.s)   # shock-level intercept (complete shares)
    return k


def shock_level_iv(components: pd.DataFrame, y_tilde: pd.Series, x_tilde: pd.Series,
                   w: pd.Series) -> dict:
    """Shock-level IV equivalent to the Bartik 2SLS, with exposure-robust SE (BHJ 2022, eq. 7).

    y_tilde, x_tilde: outcome and endogenous regressor after partialling out FE and controls.
    """
    k = _shock_frame(components, w, {"y": y_tilde, "x": x_tilde})
    den = float((k.s * k.g * k.x).sum())
    beta = float((k.s * k.g * k.y).sum()) / den
    eps = k.y - beta * k.x
    se = float(np.sqrt(((k.s * k.g * eps) ** 2).sum())) / abs(den)
    return {"beta": beta, "se": se, "choques": len(k)}


def shock_diagnostics(components: pd.DataFrame, w: pd.Series,
                      covariates: dict[str, pd.Series]) -> dict:
    """Effective number of shocks and shock balance (BHJ 2022, section 4).

    Balance: weighted (s_k) regression of g_k on each shock-level covariate average; a
    significant slope means shocks correlate with pre-determined characteristics.
    """
    k = _shock_frame(components, w, covariates)
    s = k.s / k.s.sum()
    out = {"choques": len(k), "numero_efetivo": float(1 / (s ** 2).sum()),
           "maior_peso": float(s.max()), "balanco": {}}
    for name in covariates:
        x = k[name] - np.average(k[name], weights=k.s)
        sw = k.s.to_numpy()
        bx = float((sw * x * k.g).sum() / (sw * x * x).sum())
        e = k.g - bx * x
        n = len(k)
        se = float(np.sqrt((sw ** 2 * x ** 2 * e ** 2).sum() * n / (n - 2)) / (sw * x * x).sum())
        out["balanco"][name] = {"coef": bx, "se": se, "t": bx / se if se else float("nan")}
    return out
