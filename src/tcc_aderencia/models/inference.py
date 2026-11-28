"""Inference for the pre-registered tests (plano-osf.md §7).

- `holm`: Holm step-down adjustment; `benjamini_hochberg`: FDR for exploratory tests.
- `wild_cluster_bootstrap`: restricted wild cluster bootstrap (WCR) with Webb six-point weights
  for one coefficient of a linear FE model (the LPM mirror), Cameron, Gelbach & Miller (2008),
  Webb (2023). The null β_k = 0 is imposed.
- `randomization_ead`: randomization inference for H2, permuting the EaD label across the offers
  of the same campus (P15).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import sparse

from tcc_aderencia.config import SEED
from tcc_aderencia.models.fe import Design, demean

WEBB = np.array([-np.sqrt(1.5), -1.0, -np.sqrt(0.5), np.sqrt(0.5), 1.0, np.sqrt(1.5)])


def holm(pvalues: dict[str, float]) -> dict[str, float]:
    items = sorted(pvalues.items(), key=lambda kv: kv[1])
    m = len(items)
    out, running = {}, 0.0
    for i, (k, p) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p))
        out[k] = running
    return out


def benjamini_hochberg(pvalues: dict[str, float]) -> dict[str, float]:
    """BH-adjusted p-values (false discovery rate), for the exploratory heterogeneity tests."""
    items = sorted(pvalues.items(), key=lambda kv: kv[1])
    m = len(items)
    adj, running = {}, 1.0
    for rank in range(m, 0, -1):
        k, p = items[rank - 1]
        running = min(running, p * m / rank)
        adj[k] = running
    return {k: adj[k] for k in pvalues}


def wild_cluster_bootstrap(des: Design, term: str, reps: int = 9999, seed: int = SEED,
                           chunk: int = 500) -> dict:
    """Two-sided WCR bootstrap p-value of H0: β_term = 0 in the FE regression `des`.

    Bootstrap outcomes y* = ŷ_r + u_r·v_g (restricted fit, cluster weights v_g). Because the
    fixed effects are not nested in the clusters, u_r·v_g must be re-demeaned; by linearity
    demean(u_r·v) = Σ_g v_g·demean(u_r·1_g), so the G columns are demeaned once.
    """
    k = des.names.index(term)
    X, y, w, cl = des.X, des.y, des.w, des.clusters
    n, g = len(y), int(cl.max() + 1)
    sw = np.sqrt(w)
    xr = np.delete(X, k, axis=1)
    br = np.linalg.lstsq(xr * sw[:, None], y * sw, rcond=None)[0]
    ur = y - xr @ br
    base = y - ur                                     # demeaned restricted fit

    cols = sparse.csr_matrix((ur, (np.arange(n), cl)), shape=(n, g)).toarray()
    dmat = demean(cols, des.codes, w)                 # n × G

    bread = np.linalg.inv(X.T @ (X * w[:, None]))
    a = (X * w[:, None]) @ bread[:, k]                # β*_k = a' y*
    agg = sparse.csr_matrix((np.ones(n), (cl, np.arange(n))), shape=(g, n))
    c = g / (g - 1) * (n - 1) / (n - X.shape[1])

    def t_of(ystar: np.ndarray) -> np.ndarray:        # ystar: n × B
        b = np.linalg.lstsq(X * sw[:, None], ystar * sw[:, None], rcond=None)[0]
        e = ystar - X @ b
        s = agg @ (a[:, None] * e)                    # G × B
        return b[k] / np.sqrt(c * (s ** 2).sum(axis=0))

    t_obs = float(t_of(y[:, None])[0])
    rng = np.random.default_rng(seed)
    hits = 0
    done = 0
    while done < reps:
        b = min(chunk, reps - done)
        v = rng.choice(WEBB, size=(g, b))
        ystar = base[:, None] + dmat @ v
        hits += int((np.abs(t_of(ystar)) >= abs(t_obs)).sum())
        done += b
    return {"t": t_obs, "p": (hits + 1) / (reps + 1), "reps": reps, "clusters": g}


def randomization_ead(df: pd.DataFrame, des: Design, term: str, q: str = "q", ead: str = "ead",
                      offer: str = "oferta_id", campus: str = "campus", draws: int = 1000,
                      seed: int = SEED) -> dict:
    """Permutation p-value for the coefficient of `term` = q × EaD.

    Within each campus the EaD flags of its offers are shuffled (the number of EaD offers per
    campus is kept); `term` is rebuilt, re-demeaned and the coefficient re-estimated. `df` must
    be the frame `des` was prepared from (rows selected by `des.mask`).
    """
    d = df.loc[des.mask].reset_index(drop=True)
    k = des.names.index(term)
    sw = np.sqrt(des.w)
    others = np.delete(des.X, k, axis=1)

    def coef(col: np.ndarray) -> float:
        x = np.column_stack([others[:, :k], demean(col, des.codes, des.w), others[:, k:]])
        return float(np.linalg.lstsq(x * sw[:, None], des.y * sw, rcond=None)[0][k])

    obs = coef(d[q].to_numpy(float) * d[ead].to_numpy(float))
    offers = d[[offer, campus, ead]].drop_duplicates(offer)
    rng = np.random.default_rng(seed)
    stats = np.empty(draws)
    for i in range(draws):
        perm = offers.groupby(campus)[ead].transform(lambda s: rng.permutation(s.to_numpy()))
        flag = d[offer].map(dict(zip(offers[offer], perm, strict=True))).to_numpy(float)
        stats[i] = coef(d[q].to_numpy(float) * flag)
    p = (1 + (np.abs(stats) >= abs(obs)).sum()) / (draws + 1)
    return {"coef": obs, "p": float(p), "draws": draws}
