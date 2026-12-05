"""Pre-registered effect models (plano-osf.md, spec 04).

LOCKED until the OSF registration: the script refuses to run on the real outcomes while the
"Link OSF" line of docs/pre-registro/plano-osf.md is empty. Before that, `--simulado` runs the
whole pipeline on the real panel structure (offers, territories, Q, S, B) with SIMULATED outcomes
from a known data-generating process; the real `evasao` and `conclusao` columns are dropped on
load and never read.

Usage:
    python scripts/run_models.py --simulado [--rapido]   # pipeline check, outcomes simulated
    python scripts/run_models.py                        # after OSF registration only
Outputs: reports/modelos/resultados{_simulado}.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time

import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import expit

from tcc_aderencia.config import PROCESSED, ROOT, SEED
from tcc_aderencia.models import fe, fractional, inference, panel, placebo
from tcc_aderencia.models.shift_share import rotemberg_weights, shock_diagnostics, shock_level_iv

PLAN = ROOT / "docs" / "pre-registro" / "plano-osf.md"
OUT = ROOT / "reports" / "modelos"
OUTCOMES = ("evasao", "conclusao")
VARIANTS = ("R1", "R2", "R3", "R5", "R-zero", "R-2019", "R-conf", "R-T1")
SIM_TRUTH = {"evasao": {"q": -0.10, "q_ead": 0.05, "S": 0.30},
             "conclusao": {"q": 0.08, "q_ead": -0.04, "S": -0.25}}


def osf_link() -> str | None:
    m = re.search(r"Link OSF:\s*(\S+)", PLAN.read_text(encoding="utf-8"))
    return m.group(1) if m and m.group(1).startswith("http") else None


def load(simulated: bool) -> pd.DataFrame:
    idx = pd.read_parquet(PROCESSED / "indices.parquet")
    if simulated:
        idx = idx.drop(columns=list(OUTCOMES))           # never touch real outcomes
    return idx


def simulate_outcomes(d: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """Binomial cycle outcomes from a fractional logit with campus×t and course×t effects and the
    SIM_TRUTH slopes on standardized Q, Q×EaD and S."""
    out = d.copy()
    q = panel.standardize(out.Q).fillna(0.0)
    s = out.S.fillna(0.0).clip(-1, 1)
    ct = pd.factorize(out.campus.astype(str) + "|" + out.t0.astype(str))[0]
    kt = pd.factorize(out.curso.astype(str) + "|" + out.t0.astype(str))[0]
    a = rng.normal(0, 0.5, ct.max() + 1)[ct] + rng.normal(0, 0.5, kt.max() + 1)[kt]
    for y, base in (("evasao", -0.4), ("conclusao", 0.2)):
        b = SIM_TRUTH[y]
        eta = base + a + b["q"] * q + b["q_ead"] * q * out.ead.astype(float) + b["S"] * s
        out[y] = rng.binomial(out.matriculas.to_numpy(), expit(eta)) / out.matriculas
    return out


def coef_table(res: fe.FEResult) -> dict:
    s = res.summary()
    return {k: {c: float(s.loc[k, c]) for c in ("coef", "se", "p")} for k in s.index}


def h1a_h2(d: pd.DataFrame, y: str, reps: int, draws: int) -> dict:
    v, extra = panel.variant(d, "principal")
    logit = panel.fit_h1a_h2(v, y, extra, "logit")
    lpm = panel.fit_h1a_h2(v, y, extra, "lpm")
    des = lpm.extra["design"]
    boot = inference.wild_cluster_bootstrap(des, "q_ead", reps=reps)
    ri = inference.randomization_ead(v, des, "q_ead", draws=draws)
    return {
        "n": logit.nobs, "clusters": logit.nclusters, "converged": logit.extra["converged"],
        "iteracoes": logit.extra["iterations"], "removidos_separacao": logit.extra["dropped"],
        "logit": coef_table(logit),
        "ame_q_presencial": fractional.average_marginal_effect(logit, "q", "q_ead", "ead", 0),
        "ame_q_ead": fractional.average_marginal_effect(logit, "q", "q_ead", "ead", 1),
        "lpm": coef_table(lpm),
        "h2_bootstrap_lpm": boot,
        "h2_randomizacao_lpm": ri,
    }


def subsequent_total(iv, sd_s: float) -> dict:
    """Effect of S in subsequent courses (β2 + β4), with its cluster-robust SE, and per 1 sd of S
    in percentage points. Part of H1b ("stronger in subsequent courses")."""
    v = iv.vcov
    b = float(iv.params["S"] + iv.params["s_sub"])
    se = float(np.sqrt(v.loc["S", "S"] + v.loc["s_sub", "s_sub"] + 2 * v.loc["S", "s_sub"]))
    p = float(2 * stats.t.sf(abs(b / se), iv.nclusters - 1))
    return {"coef": b, "se": se, "p": p, "dp_S": float(sd_s), "pp_por_dp": 100 * b * sd_s,
            "pp_por_dp_se": 100 * se * sd_s}


def h1b(d: pd.DataFrame, y: str) -> dict:
    iv, rf = panel.fit_h1b(d, y)
    out = {"n": iv.nobs, "clusters": iv.nclusters, "iv": coef_table(iv), "forma_reduzida":
           coef_table(rf), "F_primeiro_estagio": iv.extra["first_stage_F"],
           "subsequente_total": subsequent_total(iv, panel.h1b_frame(d).S.std())}
    comp_path = PROCESSED / "bartik_componentes.parquet"
    if comp_path.exists():
        des = iv.extra["design"]
        f = panel.h1b_frame(d).loc[des.mask].reset_index(drop=True)
        k = len(["S", "s_sub"])
        ctrl = des.X[:, k: k + len(panel.CONTROLS)]
        sw = np.sqrt(des.w)[:, None]

        def resid(v: np.ndarray) -> np.ndarray:   # weighted partialling-out of the controls
            return v - ctrl @ np.linalg.lstsq(ctrl * sw, v * sw[:, 0], rcond=None)[0]

        s_t, y_t = resid(des.X[:, 0]), resid(des.y)
        w = pd.Series(des.w)
        comp = pd.read_parquet(comp_path)
        key = f[["territorio", "curso", "t0", "t1"]].reset_index().rename(columns={"index": "i"})
        comp = comp.merge(key, on=["territorio", "curso", "t0", "t1"])
        out["rotemberg_top10"] = rotemberg_weights(comp, pd.Series(s_t), w).to_dict(orient="records")
        out["bhj_iv_nivel_choque_S_agregado"] = shock_level_iv(comp, pd.Series(y_t), pd.Series(s_t), w)
        covs = {c: f[c].astype(float) for c in ("Q", "ln_mat", "duracao", "ead", "subsequente")}
        out["bhj_diagnosticos"] = shock_diagnostics(comp, w, covs)
    return out


def heterogeneity(d: pd.DataFrame, y: str) -> dict:
    """EXPLORATORY: slope of q by axis, region and offer type, BH-adjusted across all groups."""
    rows, pvals = {}, {}
    for dim in panel.HETEROGENEITY:
        res, cols = panel.fit_heterogeneity(d, y, dim)
        tab = coef_table(res)
        for c in cols:
            key = f"{dim}:{c.split('|', 1)[1]}"
            rows[key] = tab[c]
            pvals[key] = tab[c]["p"]
    bh = inference.benjamini_hochberg(pvals)
    return {"rotulo": "exploratório", "grupos": {k: {**v, "p_bh": bh[k]} for k, v in rows.items()}}


def robustness(d: pd.DataFrame, y: str) -> dict:
    out = {}
    for name in VARIANTS:
        try:
            v, extra = panel.variant(d, name)
        except KeyError as e:
            out[name] = {"erro": str(e)}
            continue
        r = panel.fit_h1a_h2(v, y, extra, "logit")
        out[name] = {"n": r.nobs, **{k: coef_table(r)[k] for k in ("q", "q_ead")}}
    return out


def placebos(d: pd.DataFrame, y: str, n_terr: int, n_axis: int) -> dict:
    rng = np.random.default_rng(SEED)
    q_table = pd.read_parquet(PROCESSED / "q_tabela.parquet")
    base, extra = panel.variant(d, "principal")

    def slope(frame: pd.DataFrame) -> float:
        f = frame[frame.q_placebo.notna() & np.isfinite(frame.q_placebo)].copy()
        f["q"] = panel.standardize(f.q_placebo)
        f["q_ead"] = f.q * f.ead
        return float(panel.fit_h1a_h2(f, y, extra, "lpm").params["q"])

    real = float(panel.fit_h1a_h2(base, y, extra, "lpm").params["q"])
    terr = np.array([slope(placebo.territory_placebo(base, q_table, rng)) for _ in range(n_terr)])
    course_axis = base[["curso", "eixo"]].drop_duplicates("curso")
    axis = np.array([slope(placebo.axis_placebo(base, q_table, course_axis, rng))
                     for _ in range(n_axis)])
    lead = placebo.lead_shock(panel.h1b_frame(d))
    pre = fe.fit_linear(lead, y, ["S", "s_lead", *panel.CONTROLS], panel.FE_H1B)
    return {
        "lpm_q_real": real,
        "territorio": {"draws": n_terr, "media": float(terr.mean()), "dp": float(terr.std()),
                       "p_empirico": float((1 + (np.abs(terr) >= abs(real)).sum()) / (n_terr + 1))},
        "eixo": {"draws": n_axis, "media": float(axis.mean()), "dp": float(axis.std())},
        "pre_tendencia_S_seguinte": coef_table(pre)["s_lead"],
    }


def offer_selection(d: pd.DataFrame) -> dict:
    """Descriptive: Q of territory × course cells with and without an offer, by axis."""
    q_table = pd.read_parquet(PROCESSED / "q_tabela.parquet")
    yr = 2018
    cells = q_table[q_table.t_base == yr]
    offered = d[["territorio", "curso"]].drop_duplicates().assign(ofertado=True)
    cells = cells.merge(offered, how="left").fillna({"ofertado": False})
    axis = d[["curso", "eixo"]].drop_duplicates("curso")
    cells = cells.merge(axis, on="curso")
    g = cells.groupby(["eixo", "ofertado"]).Q.median().unstack()
    return {e: {"sem_oferta": float(r[False]), "com_oferta": float(r[True])}
            for e, r in g.iterrows() if r.notna().all()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--simulado", action="store_true", help="simulated outcomes (pipeline check)")
    ap.add_argument("--rapido", action="store_true", help="few bootstrap/placebo draws")
    a = ap.parse_args()
    link = osf_link()
    if not a.simulado and link is None:
        sys.exit("Bloqueado: preencha 'Link OSF:' em docs/pre-registro/plano-osf.md depois do "
                 "registro. Antes disso, use --simulado.")
    reps, draws, n_terr, n_axis = (199, 99, 20, 10) if a.rapido else (9999, 1000, 1000, 100)

    t0 = time.time()
    idx = load(a.simulado)
    d = panel.analysis_sample(idx)
    if a.simulado:
        d = simulate_outcomes(d, np.random.default_rng(SEED))

    res = {"modo": "simulado" if a.simulado else "real", "osf": link,
           "verdade_simulada": SIM_TRUTH if a.simulado else None, "resultados": {}}
    for y in OUTCOMES:
        r = {"H1a_H2": h1a_h2(d, y, reps, draws), "H1b": h1b(d, y)}
        p = {"H1a": r["H1a_H2"]["logit"]["q"]["p"],
             "H1b": r["H1b"]["iv"]["S"]["p"],
             "H2": r["H1a_H2"]["h2_bootstrap_lpm"]["p"]}
        r["holm"] = inference.holm(p)
        r["robustez"] = robustness(d, y)
        r["heterogeneidade_exploratoria"] = heterogeneity(d, y)
        r["placebos"] = placebos(d, y, n_terr, n_axis)
        res["resultados"][y] = r
        print(f"{y}: H1a q={r['H1a_H2']['logit']['q']['coef']:.4f}  "
              f"H2 q_ead={r['H1a_H2']['logit']['q_ead']['coef']:.4f}  "
              f"H1b S={r['H1b']['iv']['S']['coef']:.4f}  holm={r['holm']}")
    res["selecao_oferta_Q_mediano_2018"] = offer_selection(d)
    res["segundos"] = round(time.time() - t0, 1)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / ("resultados_simulado.json" if a.simulado else "resultados.json")
    path.write_text(json.dumps(res, ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    print("gravado em", path, f"({res['segundos']} s)")


if __name__ == "__main__":
    main()
