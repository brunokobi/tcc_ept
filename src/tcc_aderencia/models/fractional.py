"""Fractional logit with high-dimensional fixed effects (spec 04, H1a and H2).

Quasi-likelihood of Papke & Wooldridge (1996): E[y | X] = Λ(Xβ + FE), y ∈ [0, 1], weights =
enrollments. Estimated by IRLS where each weighted least-squares step absorbs the fixed effects
by alternating projections (same idea as ppmlhdfe). Standard errors are cluster-robust sandwich
(CR1) built from the partialled-out regressors of the last IRLS step. Singletons and observations
in fixed-effect groups with the outcome all 0 or all 1 are dropped first (separation).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.special import expit

from tcc_aderencia.models.fe import FEResult, compact, cr1_vcov, demean, fe_codes, separation_mask

EPS = 1e-8


def fit(df: pd.DataFrame, y: str, x: list[str], fe: list[tuple[str, ...]],
        weight: str = "matriculas", cluster: str = "territorio", tol: float = 1e-9,
        maxiter: int = 200) -> FEResult:
    ok = df[[y, *x, weight]].notna().all(axis=1).to_numpy().copy()
    for spec in fe:
        ok &= df[list(spec)].notna().all(axis=1).to_numpy()
    d = df.loc[ok]
    codes = fe_codes(d, fe)
    keep = separation_mask(codes, d[y].to_numpy(float))
    n_separated = int((~keep).sum())
    d = d.loc[keep]
    codes = compact(codes, keep)
    yv = d[y].to_numpy(float)
    X = d[x].to_numpy(float)
    m = d[weight].to_numpy(float)
    clusters = pd.factorize(d[cluster])[0].astype(np.int64)

    mu = np.clip((yv + np.average(yv, weights=m)) / 2, 0.01, 0.99)
    eta = np.log(mu / (1 - mu))
    beta = np.zeros(len(x))
    for it in range(maxiter):
        v = np.clip(mu * (1 - mu), EPS, None)
        z = eta + (yv - mu) / v
        wt = m * v
        dm = demean(np.column_stack([z, X]), codes, wt)
        zt, xt = dm[:, 0], dm[:, 1:]
        sw = np.sqrt(wt)
        new = np.linalg.lstsq(xt * sw[:, None], zt * sw, rcond=None)[0]
        eta = z - (zt - xt @ new)
        mu = np.clip(expit(eta), EPS, 1 - EPS)
        if np.max(np.abs(new - beta)) < tol * (1 + np.max(np.abs(new))):
            beta = new
            break
        beta = new
    converged = it < maxiter - 1

    v = mu * (1 - mu)
    wt = m * v
    xt = demean(X, codes, wt)
    if xt.ndim == 1:
        xt = xt[:, None]
    bread = np.linalg.inv(xt.T @ (xt * wt[:, None]))
    vc = cr1_vcov(bread, xt * (m * (yv - mu))[:, None], clusters, len(yv), len(x))
    res = FEResult(
        pd.Series(beta, x), pd.Series(np.sqrt(np.diag(vc)), x), pd.DataFrame(vc, x, x),
        len(yv), int(clusters.max() + 1),
        {"mu": mu, "weights": m, "iterations": it + 1, "converged": converged, "dropped": n_separated,
         "frame": d.reset_index(drop=True)},
    )
    return res


def average_marginal_effect(res: FEResult, term: str, interaction: str | None = None,
                            moderator: str | None = None, at: float | None = None) -> dict:
    """Enrollment-weighted average marginal effect of `term` on the outcome scale.

    With an interaction (e.g. term='q', interaction='q_ead', moderator='ead'), the slope is
    β_term + β_interaction·moderator; `at` fixes the moderator (0 = in-person, 1 = EaD) and
    averages over the rows with that value. SE by the delta method holding μ fixed.
    """
    mu, m = res.extra["mu"], res.extra["weights"]
    frame = res.extra["frame"]
    rows = np.ones(len(mu), dtype=bool)
    grad = np.zeros(len(res.params))
    names = list(res.params.index)
    if interaction is not None and at is not None:
        rows = frame[moderator].to_numpy(float) == at
    dens = float(np.average(mu[rows] * (1 - mu[rows]), weights=m[rows]))
    slope = res.params[term]
    grad[names.index(term)] = dens
    if interaction is not None and at:
        slope = slope + at * res.params[interaction]
        grad[names.index(interaction)] = at * dens
    se = float(np.sqrt(grad @ res.vcov.to_numpy() @ grad))
    return {"ame": float(dens * slope), "se": se, "n": int(rows.sum())}
