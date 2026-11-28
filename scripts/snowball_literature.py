"""Backward snowballing of the systematic review (protocolo-revisao.md) on OpenAlex.

1. Reads the included records of docs/revisao/triagem.csv and fetches their reference lists.
2. Keeps references from 2008 on that are not yet screened and either (a) are cited by at least
   two included studies or (b) have a title matching the review's topic terms.
3. Looks up the known items listed in sintese.md §5.2 by title.
Writes the candidates to docs/revisao/busca/S5_bola_de_neve.csv for screening.

Usage: python scripts/snowball_literature.py [--frente]
(--frente: forward snowballing, works citing the included studies → S6_bola_de_neve_frente.csv)
"""

from __future__ import annotations

import re
import sys
import time
from collections import Counter

import pandas as pd
import requests

from tcc_aderencia.config import ROOT

REV = ROOT / "docs" / "revisao"
API = "https://api.openalex.org/works"
TERMS = re.compile(
    r"evas|abandon|perman|dropout|drop-out|attrition|retention|persist|complet|conclus|"
    r"labou?r market|mercado de trabalho|labou?r demand|bartik|shift-share|boom|"
    r"vocational|técnic|profission|instituto federal|território|territor|apl\b|arranjo",
    re.IGNORECASE,
)
KNOWN = {
    "Black, McKinnish e Sanders (2005)": "Tight labor markets and the demand for education: "
    "evidence from the coal boom and bust",
    "Charles, Hurst e Notowidigdo (2018)": "Housing booms and busts, labor market opportunities, "
    "and college attendance",
    "Cascio e Narayan (2022)": "Who needs a fracking education? The educational response to "
    "low-skill-biased technological change",
    "Dore e Lüscher (2011)": "Permanência e evasão na educação técnica de nível médio em Minas "
    "Gerais",
    "TCU Acórdão 506/2013": "auditoria evasão rede federal educação profissional",
}


def get(url: str, params: dict | None = None) -> dict:
    for attempt in range(5):
        r = requests.get(url, params=params, timeout=60)
        if r.status_code == 200:
            return r.json()
        time.sleep(2 * (attempt + 1))
    r.raise_for_status()
    return {}


def work_id(url: str) -> str:
    return url.rsplit("/", 1)[-1]


def describe(ids: list[str]) -> list[dict]:
    rows = []
    for i in range(0, len(ids), 50):
        chunk = ids[i: i + 50]
        data = get(API, {"filter": "openalex:" + "|".join(chunk), "per-page": 50,
                         "select": "id,display_name,publication_year,doi,authorships,"
                                   "primary_location"})
        for w in data.get("results", []):
            src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
            rows.append({
                "openalex": w["id"], "titulo": w.get("display_name") or "",
                "ano": w.get("publication_year"), "doi": w.get("doi"),
                "autores": "; ".join(a["author"]["display_name"] for a in w.get("authorships", [])[:6]),
                "fonte": src,
            })
        time.sleep(0.3)
    return rows


def forward(tri: pd.DataFrame) -> pd.DataFrame:
    """Works citing the included studies (forward snowballing), first page of 200 per study."""
    seen = set(tri.openalex.dropna().map(work_id))
    inc = tri[tri.incluido == "sim"].openalex.dropna().map(work_id).tolist()
    rows, count = {}, Counter()
    for wid in inc:
        data = get(API, {"filter": f"cites:{wid}", "per-page": 200,
                         "select": "id,display_name,publication_year,doi,authorships,"
                                   "primary_location"})
        for w in data.get("results", []):
            k = work_id(w["id"])
            count[k] += 1
            if k in seen or k in rows:
                continue
            src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
            rows[k] = {"openalex": w["id"], "titulo": w.get("display_name") or "",
                       "ano": w.get("publication_year"), "doi": w.get("doi"), "fonte": src,
                       "autores": "; ".join(a["author"]["display_name"]
                                            for a in w.get("authorships", [])[:6])}
        time.sleep(0.3)
    out = pd.DataFrame(rows.values())
    out["cita_incluidos"] = out.openalex.map(lambda u: count[work_id(u)])
    out = out[out.ano.fillna(0) >= 2008]
    keep = (out.cita_incluidos >= 2) | out.titulo.str.contains(TERMS)
    return out[keep].assign(origem="cita_os_incluidos").reset_index(drop=True)


def main() -> None:
    tri = pd.read_csv(REV / "triagem.csv", dtype=str)
    if "--frente" in sys.argv:
        out = forward(tri)
        out.to_csv(REV / "busca" / "S6_bola_de_neve_frente.csv", index=False)
        print(f"candidatos (para frente): {len(out)}")
        return
    seen = set(tri.openalex.dropna().map(work_id))
    inc = tri[tri.incluido == "sim"].openalex.dropna().map(work_id).tolist()
    cites = Counter()
    for wid in inc:
        w = get(f"{API}/{wid}", {"select": "id,referenced_works"})
        cites.update(work_id(u) for u in w.get("referenced_works", []))
        time.sleep(0.3)
    refs = [k for k in cites if k not in seen]
    meta = pd.DataFrame(describe(refs))
    meta["citado_por_incluidos"] = meta.openalex.map(lambda u: cites[work_id(u)])
    meta = meta[(meta.ano.fillna(0) >= 2008)]
    keep = (meta.citado_por_incluidos >= 2) | meta.titulo.str.contains(TERMS)
    cand = meta[keep].assign(origem="referencias_dos_incluidos")

    known = []
    for label, title in KNOWN.items():
        data = get(API, {"search": title, "per-page": 1,
                         "select": "id,display_name,publication_year,doi,authorships,"
                                   "primary_location"})
        for w in data.get("results", []):
            src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
            known.append({
                "openalex": w["id"], "titulo": w.get("display_name"), "ano": w.get("publication_year"),
                "doi": w.get("doi"), "fonte": src, "citado_por_incluidos": cites[work_id(w["id"])],
                "autores": "; ".join(a["author"]["display_name"] for a in w.get("authorships", [])[:6]),
                "origem": f"conhecido: {label}",
            })
        time.sleep(0.3)
    out = pd.concat([pd.DataFrame(known), cand], ignore_index=True).drop_duplicates("openalex")
    out = out[~out.openalex.map(work_id).isin(seen)]
    out.to_csv(REV / "busca" / "S5_bola_de_neve.csv", index=False)
    print(f"incluídos: {len(inc)}; referências: {len(cites)}; novas ≥ 2008: {len(meta)}; "
          f"candidatos: {len(out)}")


if __name__ == "__main__":
    main()
