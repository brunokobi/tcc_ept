"""Linear models with high-dimensional fixed effects (spec 04).

Fixed effects are absorbed by weighted alternating projections (method of alternating
projections, Guimarães & Portugal 2010; Correia 2016). After absorption, OLS/2SLS on the demeaned
data give the FE estimates (Frisch–Waugh–Lovell). Standard errors are cluster-robust (CR1).

The demeaned matrices are kept in the results so that the wild cluster bootstrap and the
randomization inference (models/inference.py) can reuse them.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd


def fe_codes(df: pd.DataFrame, specs: list[tuple[str, ...]]) -> list[np.ndarray]:
    """Integer codes for each fixed effect; a spec with several columns is their interaction."""
    out = []
    for spec in specs:
        key = df[list(spec)].astype(str).agg("|".join, axis=1) if len(spec) > 1 else df[spec[0]]
        out.append(pd.factorize(key)[0].astype(np.int64))
    return out


def singleton_mask(codes: list[np.ndarray]) -> np.ndarray:
    """Iteratively drop observations alone in some fixed-effect group (they are fit perfectly
    and only inflate the degrees of freedom)."""
    n = len(codes[0]) if codes else 0
    keep = np.ones(n, dtype=bool)
    changed = True
    while changed and codes:
        changed = False
        for c in codes:
            counts = np.bincount(c[keep], minlength=c.max() + 1)
            bad = keep & (counts[c] == 1)
            if bad.any():
                keep &= ~bad
                changed = True
    return keep


def separation_mask(codes: list[np.ndarray], y: np.ndarray) -> np.ndarray:
    """Iteratively drop singletons and observations in a fixed-effect group whose outcome is all
    0 or all 1. For a logit-type model these groups have an infinite fixed effect and carry no
    information on the slopes (same rule as fixest and ppmlhdfe); keeping them prevents IRLS
    from converging."""
    keep = np.ones(len(y), dtype=bool)
    changed = True
    while changed and codes:
        changed = False
        idx = np.flatnonzero(keep)
        sub = singleton_mask([c[keep] for c in codes])
        if not sub.all():
            keep[idx[~sub]] = False
            changed = True
        for c in codes:
            ck, yk = c[keep], y[keep]
            n = np.bincount(ck, minlength=c.max() + 1)
            lo = np.bincount(ck, (yk <= 0).astype(float), minlength=c.max() + 1)
            hi = np.bincount(ck, (yk >= 1).astype(float), minlength=c.max() + 1)
            bad = keep & ((lo[c] == n[c]) | (hi[c] == n[c]))
            if bad.any():
                keep &= ~bad
                changed = True
    return keep


def compact(codes: list[np.ndarray], mask: np.ndarray) -> list[np.ndarray]:
    return [pd.factorize(c[mask])[0].astype(np.int64) for c in codes]


def demean(x: np.ndarray, codes: list[np.ndarray], w: np.ndarray, tol: float = 1e-10,
           maxiter: int = 10_000) -> np.ndarray:
    """Weighted residuals of each column of `x` on all fixed effects in `codes`."""
    x = np.array(x, dtype=float, copy=True)
    one = x.ndim == 1
    if one:
        x = x[:, None]
    if not codes:
        return x[:, 0] if one else x
    wsum = [np.bincount(c, w) for c in codes]
    scale = max(1.0, float(np.abs(x).max()))
    for _ in range(maxiter):
        step = 0.0
        for c, ws in zip(codes, wsum, strict=True):
            for j in range(x.shape[1]):
                m = np.bincount(c, w * x[:, j], minlength=len(ws)) / ws
                x[:, j] -= m[c]
                step = max(step, float(np.abs(m).max()))
        if len(codes) == 1 or step < tol * scale:
            break
    return x[:, 0] if one else x


def cluster_sums(scores: np.ndarray, clusters: np.ndarray) -> np.ndarray:
    """Sum rows of `scores` (n × k) within clusters → (G × k)."""
    g = clusters.max() + 1
    return np.column_stack([np.bincount(clusters, scores[:, j], minlength=g)
                            for j in range(scores.shape[1])])


def cr1_vcov(bread: np.ndarray, scores: np.ndarray, clusters: np.ndarray, n: int, k: int):
    s = cluster_sums(scores, clusters)
    g = s.shape[0]
    c = g / (g - 1) * (n - 1) / (n - k)
    return c * bread @ (s.T @ s) @ bread


@dataclass
class FEResult:
    params: pd.Series
    se: pd.Series
    vcov: pd.DataFrame
    nobs: int
    nclusters: int
    extra: dict = field(default_factory=dict)

    def tstat(self, name: str) -> float:
        return float(self.params[name] / self.se[name])

    def summary(self) -> pd.DataFrame:
        from scipy import stats

        t = self.params / self.se
        p = 2 * stats.t.sf(np.abs(t), df=self.nclusters - 1)
        return pd.DataFrame({"coef": self.params, "se": self.se, "t": t, "p": p})


@dataclass
class Design:
    """Data after singleton removal and fixed-effect absorption."""

    y: np.ndarray          # demeaned outcome
    X: np.ndarray          # demeaned regressors (n × k)
    w: np.ndarray
    clusters: np.ndarray   # 0..G-1
    codes: list[np.ndarray]
    names: list[str]
    mask: np.ndarray       # rows of the input frame kept


def prepare(df: pd.DataFrame, y: str, x: list[str], fe: list[tuple[str, ...]], weight: str,
            cluster: str) -> Design:
    ok = df[[y, *x, weight]].notna().all(axis=1).to_numpy().copy()
    for spec in fe:
        ok &= df[list(spec)].notna().all(axis=1).to_numpy()
    d = df.loc[ok]
    codes = fe_codes(d, fe)
    keep = singleton_mask(codes)
    d = d.loc[keep]
    codes = compact(codes, keep)
    w = d[weight].to_numpy(float)
    m = demean(d[[y, *x]].to_numpy(float), codes, w)
    clusters = pd.factorize(d[cluster])[0].astype(np.int64)
    mask = np.zeros(len(df), dtype=bool)
    mask[np.flatnonzero(ok)[keep]] = True
    return Design(m[:, 0], m[:, 1:], w, clusters, codes, list(x), mask)


def wls(des: Design, y: np.ndarray | None = None, X: np.ndarray | None = None,
        names: list[str] | None = None) -> FEResult:
    y = des.y if y is None else y
    X = des.X if X is None else X
    names = des.names if names is None else names
    sw = np.sqrt(des.w)
    beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    e = y - X @ beta
    bread = np.linalg.inv(X.T @ (X * des.w[:, None]))
    v = cr1_vcov(bread, X * (des.w * e)[:, None], des.clusters, len(y), X.shape[1])
    return FEResult(
        pd.Series(beta, names), pd.Series(np.sqrt(np.diag(v)), names),
        pd.DataFrame(v, names, names), len(y), int(des.clusters.max() + 1),
        {"resid": e, "bread": bread},
    )


def fit_linear(df: pd.DataFrame, y: str, x: list[str], fe: list[tuple[str, ...]],
               weight: str = "matriculas", cluster: str = "territorio") -> FEResult:
    des = prepare(df, y, x, fe, weight, cluster)
    res = wls(des)
    res.extra["design"] = des
    return res


def fit_iv(df: pd.DataFrame, y: str, endog: list[str], instruments: list[str],
           exog: list[str], fe: list[tuple[str, ...]], weight: str = "matriculas",
           cluster: str = "territorio") -> FEResult:
    """2SLS with absorbed fixed effects. `extra['first_stage']` has, per endogenous variable, the
    cluster-robust Wald F of the excluded instruments (with one instrument this is the
    Montiel Olea–Pflueger effective F)."""
    cols = [*endog, *exog, *instruments]
    des = prepare(df, y, cols, fe, weight, cluster)
    k_en, k_ex = len(endog), len(exog)
    X = des.X[:, : k_en + k_ex]
    Z = np.column_stack([des.X[:, k_en + k_ex:], des.X[:, k_en: k_en + k_ex]])
    w, sw = des.w, np.sqrt(des.w)
    pi = np.linalg.lstsq(Z * sw[:, None], X * sw[:, None], rcond=None)[0]
    xhat = Z @ pi
    beta = np.linalg.solve(xhat.T @ (X * w[:, None]), xhat.T @ (des.y * w))
    u = des.y - X @ beta
    bread = np.linalg.inv(xhat.T @ (xhat * w[:, None]))
    names = [*endog, *exog]
    v = cr1_vcov(bread, xhat * (w * u)[:, None], des.clusters, len(u), X.shape[1])

    first = {}
    zn = [*instruments, *exog]
    q = len(instruments)
    for j, en in enumerate(endog):
        fs = wls(des, y=X[:, j], X=Z, names=zn)
        b = fs.params[instruments].to_numpy()
        vb = fs.vcov.loc[instruments, instruments].to_numpy()
        first[en] = float(b @ np.linalg.solve(vb, b) / q)
    return FEResult(
        pd.Series(beta, names), pd.Series(np.sqrt(np.diag(v)), names),
        pd.DataFrame(v, names, names), len(u), int(des.clusters.max() + 1),
        {"first_stage_F": first, "design": des},
    )
