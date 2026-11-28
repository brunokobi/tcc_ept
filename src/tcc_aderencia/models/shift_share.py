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
