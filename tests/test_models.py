"""Effect models on simulated data only (pre-registration rule: no real outcomes)."""

import numpy as np
import pandas as pd
import pytest
from linearmodels.iv.absorbing import AbsorbingLS
from scipy.special import expit

from tcc_aderencia.models import fe, fractional, inference, panel, placebo


def sim_panel(n=3000, b_q=-0.3, b_qe=0.0, seed=0):
    rng = np.random.default_rng(seed)
    campus = rng.integers(0, 60, n)
    curso = rng.integers(0, 25, n)
    t = rng.integers(2015, 2019, n)
    terr = campus // 3
    ead = (rng.random(n) < 0.25).astype(float)
    q = rng.standard_normal(n) + 0.3 * (curso % 5)            # correlated with course
    a = rng.normal(0, 0.5, 60)[campus] + rng.normal(0, 0.5, 25)[curso]
    m = rng.integers(10, 60, n)
    mu = expit(-0.4 + b_q * q + b_qe * q * ead + a)
    y = rng.binomial(m, mu) / m
    return pd.DataFrame({"campus": campus, "curso": curso, "t": t, "territorio": terr,
                         "ead": ead, "q": q, "q_ead": q * ead, "matriculas": m, "y": y,
                         "oferta_id": [f"{c}|{k}|{int(e)}" for c, k, e in zip(campus, curso, ead,
                                                                             strict=True)]})


def test_demean_one_fe_is_group_mean():
    x = np.array([1.0, 3.0, 2.0, 6.0])
    codes = [np.array([0, 0, 1, 1])]
    np.testing.assert_allclose(fe.demean(x, codes, np.ones(4)), [-1, 1, -2, 2])


def test_demean_two_fe_orthogonal_to_dummies():
    rng = np.random.default_rng(0)
    codes = [rng.integers(0, 5, 200), rng.integers(0, 7, 200)]
    w = rng.uniform(1, 3, 200)
    r = fe.demean(rng.standard_normal(200), codes, w)
    for c in codes:
        assert np.abs(np.bincount(c, w * r)).max() < 1e-7


def test_singletons_dropped_iteratively():
    codes = [np.array([0, 0, 1, 2, 2]), np.array([0, 1, 1, 2, 2])]
    keep = fe.singleton_mask(codes)
    assert keep.tolist() == [False, False, False, True, True]


def test_separation_dropped_iteratively():
    codes = [np.array([0, 0, 1, 1, 2, 2, 2]), np.array([0, 1, 0, 1, 1, 0, 1])]
    y = np.array([0.0, 0.0, 0.3, 0.5, 0.2, 0.4, 0.6])
    keep = fe.separation_mask(codes, y)
    assert keep.tolist() == [False, False, True, True, True, True, True]
    y1 = np.array([1.0, 1.0, 1.0, 1.0, 0.2, 0.4, 0.6])     # FE-0 groups 0 and 1 all at 1
    # dropping them leaves obs 5 alone in its FE-1 group, so it goes as a singleton
    assert fe.separation_mask(codes, y1).tolist() == [False] * 4 + [True, False, True]


def test_fractional_logit_converges_with_separated_group():
    d = sim_panel(n=6000, b_q=-0.3, b_qe=0.2, seed=1)
    grp = d.campus.eq(d.campus.iloc[0]) & d.t.eq(d.t.iloc[0])
    d.loc[grp, "y"] = 0.0
    res = fractional.fit(d, "y", ["q", "q_ead"], [("campus", "t"), ("curso", "t")])
    assert res.extra["converged"] and res.extra["dropped"] >= grp.sum()
    assert res.params["q"] == pytest.approx(-0.3, abs=0.05)


def test_fit_linear_matches_linearmodels():
    d = sim_panel()
    res = fe.fit_linear(d, "y", ["q", "q_ead"], [("campus", "t"), ("curso", "t")],
                        weight="matriculas", cluster="territorio")
    des = res.extra["design"]
    dd = d.loc[des.mask]
    absorb = pd.DataFrame({
        "a": (dd.campus.astype(str) + dd.t.astype(str)).astype("category"),
        "b": (dd.curso.astype(str) + dd.t.astype(str)).astype("category")})
    ref = AbsorbingLS(dd.y, dd[["q", "q_ead"]], absorb=absorb, weights=dd.matriculas).fit(
        cov_type="clustered", clusters=pd.Categorical(dd.territorio).codes)
    np.testing.assert_allclose(res.params.values, ref.params.values, rtol=1e-6)
    np.testing.assert_allclose(res.se.values, ref.std_errors.values, rtol=0.1)


def test_fractional_logit_recovers_beta():
    d = sim_panel(n=6000, b_q=-0.3, b_qe=0.2, seed=1)
    res = fractional.fit(d, "y", ["q", "q_ead"], [("campus", "t"), ("curso", "t")])
    assert res.extra["converged"]
    assert res.params["q"] == pytest.approx(-0.3, abs=0.04)
    assert res.params["q_ead"] == pytest.approx(0.2, abs=0.08)
    assert 0 < res.se["q"] < 0.05
    ame = fractional.average_marginal_effect(res, "q", "q_ead", "ead", at=0)
    assert ame["ame"] < 0 and ame["se"] > 0


def test_iv_corrects_endogeneity():
    rng = np.random.default_rng(2)
    n = 4000
    g = rng.integers(0, 200, n)
    t = rng.integers(0, 5, n)
    u = rng.standard_normal(n)
    b = rng.standard_normal(n)
    s = 0.8 * b + 0.6 * u + rng.standard_normal(n) * 0.5
    y = 0.5 * s + u + rng.normal(0, 1, 200)[g]
    d = pd.DataFrame({"y": y, "S": s, "B": b, "g": g, "t": t, "w": 1.0, "cl": g // 4})
    iv = fe.fit_iv(d, "y", ["S"], ["B"], [], [("g",), ("t",)], weight="w", cluster="cl")
    ols = fe.fit_linear(d, "y", ["S"], [("g",), ("t",)], weight="w", cluster="cl")
    assert iv.params["S"] == pytest.approx(0.5, abs=0.06)
    assert ols.params["S"] > 0.7
    assert iv.extra["first_stage_F"]["S"] > 100


def test_holm():
    adj = inference.holm({"a": 0.01, "b": 0.04, "c": 0.03})
    assert adj == pytest.approx({"a": 0.03, "c": 0.06, "b": 0.06})


def test_wild_bootstrap_size_and_power():
    null = sim_panel(n=2000, b_q=0.0, b_qe=0.0, seed=3)
    res0 = fe.fit_linear(null, "y", ["q", "q_ead"], [("campus", "t"), ("curso", "t")])
    p0 = inference.wild_cluster_bootstrap(res0.extra["design"], "q_ead", reps=199)["p"]
    alt = sim_panel(n=2000, b_q=0.0, b_qe=0.6, seed=3)
    res1 = fe.fit_linear(alt, "y", ["q", "q_ead"], [("campus", "t"), ("curso", "t")])
    p1 = inference.wild_cluster_bootstrap(res1.extra["design"], "q_ead", reps=199)["p"]
    assert p0 > 0.05
    assert p1 < 0.01


def test_randomization_ead_detects_effect():
    alt = sim_panel(n=2000, b_q=0.0, b_qe=0.6, seed=4)
    res = fe.fit_linear(alt, "y", ["q", "q_ead"], [("campus", "t"), ("curso", "t")])
    out = inference.randomization_ead(alt, res.extra["design"], "q_ead", draws=99)
    assert out["p"] < 0.05


def test_lead_shock_and_territory_placebo():
    p = pd.DataFrame({"oferta_id": ["a", "a", "a", "b"], "t0": [2015, 2016, 2017, 2015],
                      "S": [0.1, 0.2, 0.3, 0.9], "territorio": ["110001", "110001", "110001",
                                                              "120001"],
                      "curso": "c", "t_base": 2014})
    lead = placebo.lead_shock(p)
    assert lead.s_lead.tolist()[:2] == pytest.approx([0.2, 0.3])
    assert np.isnan(lead.s_lead.iat[2]) and np.isnan(lead.s_lead.iat[3])
    q_table = pd.DataFrame({"territorio": ["110001", "120001", "130001"], "curso": "c",
                            "t_base": 2014, "Q": [1.0, 2.0, 3.0]})
    out = placebo.territory_placebo(p, q_table, np.random.default_rng(0))
    assert set(out.q_placebo.iloc[:3]) <= {2.0, 3.0}
    assert set(out.q_placebo.iloc[3:]) <= {1.0, 3.0}


def test_variants_zero_and_2019():
    d = pd.DataFrame({
        "curso": "c", "t_base": [2018, 2018, 2019, 2018, 2016],
        "t0": [2019, 2019, 2020, 2019, 2017], "t1": 2021,
        "QL": [0.5, np.nan, 2.0, 1.0, 3.0], "L": [5.0, 0.0, 9.0, 3.0, 4.0],
        "Q": np.log([0.5, np.nan, 2.0, 1.0, 3.0]), "uf": ["53", "35", "53", "35", "53"],
        "ead": [0.0, 1.0, 0.0, 1.0, 0.0]})
    z, extra = panel.variant(d, "R-zero")
    assert extra == ["L_zero"] and len(z) == 5
    assert z.loc[z.L_zero == 1, "Q_zero"].iat[0] == pytest.approx(np.log(0.5))
    r, _ = panel.variant(d, "R-2019")
    assert len(r) == 2          # DF rows touching 2019 dropped, NaN Q dropped; DF 2017 kept
    assert r.q.std() == pytest.approx(1.0)


def test_run_models_locked_without_osf_link(tmp_path, monkeypatch):
    import importlib.util

    from tcc_aderencia.config import ROOT

    spec = importlib.util.spec_from_file_location("run_models", ROOT / "scripts" / "run_models.py")
    rm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rm)
    plan = tmp_path / "plano.md"
    plan.write_text("Link OSF: _(após registro)_\n", encoding="utf-8")
    monkeypatch.setattr(rm, "PLAN", plan)
    assert rm.osf_link() is None
    plan.write_text("Link OSF: https://osf.io/abcd1\n", encoding="utf-8")
    assert rm.osf_link() == "https://osf.io/abcd1"


def test_shock_level_iv_matches_bartik_2sls():
    from tcc_aderencia.models import shift_share

    rng = np.random.default_rng(5)
    n, k = 600, 30
    z = rng.dirichlet(np.ones(k) * 0.3, n)                    # complete shares per row
    g = rng.normal(0, 0.1, k)
    b = z @ g
    u = rng.standard_normal(n)
    x = 2 * b + 0.5 * u + rng.normal(0, 0.1, n)
    y = 0.7 * x + u
    w = rng.uniform(1, 3, n)

    def dm(v):
        return v - np.average(v, weights=w)

    xt, yt, bt = dm(x), dm(y), dm(b)
    beta_obs = (w * bt * yt).sum() / (w * bt * xt).sum()     # just-identified IV, intercept
    comp = pd.DataFrame([(i, j, z[i, j], g[j]) for i in range(n) for j in range(k)],
                        columns=["i", "cnae_subclasse", "z", "g"])
    res = shift_share.shock_level_iv(comp, pd.Series(yt), pd.Series(xt), pd.Series(w))
    assert res["beta"] == pytest.approx(beta_obs, rel=1e-8)
    assert res["se"] > 0 and res["choques"] == k
    diag = shift_share.shock_diagnostics(comp, pd.Series(w), {"x0": pd.Series(rng.normal(size=n))})
    assert 1 < diag["numero_efetivo"] <= k
    assert abs(diag["balanco"]["x0"]["t"]) < 3


def test_benjamini_hochberg():
    adj = inference.benjamini_hochberg({"a": 0.01, "b": 0.04, "c": 0.03, "d": 0.5})
    assert adj == pytest.approx({"a": 0.04, "b": 0.0533333, "c": 0.0533333, "d": 0.5}, rel=1e-4)
