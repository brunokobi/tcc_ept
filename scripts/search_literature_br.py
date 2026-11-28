"""Systematic review: searches in Brazilian bases with public access (protocolo-revisao.md).

- BDTD (Biblioteca Digital Brasileira de Teses e Dissertações, IBICT): VuFind API, Portuguese
  strings S1 and S2 of scripts/search_literature.py, all fields, up to 200 records each by
  relevance.
- EduCAPES: public simple search (HTML results page), two queries, up to 200 records each.

Records already in docs/revisao/triagem.csv (same normalized title) are flagged as duplicates.
The Portal de Periódicos CAPES (institutional login) and Google Scholar (no automated access)
are not searched here.

Usage: python scripts/search_literature_br.py [--bases bdtd educapes] → docs/revisao/busca/{B,E}*.csv
BDTD limits request rates: if it answers 403 or stops responding, wait and rerun with --bases bdtd.
"""

from __future__ import annotations

import html
import re
import time
import unicodedata

import pandas as pd
import requests

from tcc_aderencia.config import ROOT

OUT = ROOT / "docs" / "revisao" / "busca"
BDTD = "https://bdtd.ibict.br/vufind/api/v1/search"
EDUCAPES = "https://educapes.capes.gov.br/simple-search"
MAX = 200
BDTD_QUERIES = {
    "B1_bdtd_territorio_evasao_ept": (
        '(evasão OR permanência OR conclusão OR êxito OR "abandono escolar") AND '
        '("arranjo produtivo" OR "arranjos produtivos" OR território OR territorial OR '
        '"mercado de trabalho" OR "vocação regional" OR "desenvolvimento regional") AND '
        '("instituto federal" OR "educação profissional" OR "curso técnico" OR "cursos técnicos" '
        'OR "ensino técnico")'
    ),
    "B2_bdtd_ead_evasao_ept": (
        '(evasão OR permanência OR conclusão) AND ("educação a distância" OR EaD) AND '
        '("curso técnico" OR "cursos técnicos" OR "instituto federal" OR "educação profissional" '
        'OR "e-Tec")'
    ),
}
EDUCAPES_QUERIES = {
    "E1_educapes_evasao_tecnico": 'evasão "curso técnico"',
    "E2_educapes_evasao_ept_territorio": 'evasão "educação profissional" território',
}


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", str(t)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def bdtd(q: str) -> list[dict]:
    rows, page = [], 1
    fields = ["id", "title", "authors", "publicationDates", "formats", "institutions", "urls"]
    while len(rows) < MAX:
        for attempt in range(6):
            r = requests.get(BDTD, params={"lookfor": q, "type": "AllFields", "limit": 50,
                                           "page": page, "field[]": fields}, timeout=90)
            if r.status_code == 200:
                break
            time.sleep(15 * (attempt + 1))
        r.raise_for_status()
        recs = r.json().get("records", [])
        if not recs:
            break
        for x in recs:
            authors = list((x.get("authors") or {}).get("primary", {}) or {})
            urls = x.get("urls") or []
            rows.append({
                "base": "BDTD", "titulo": x.get("title", ""),
                "ano": (x.get("publicationDates") or [""])[0],
                "autores": "; ".join(authors), "fonte": "; ".join(x.get("institutions") or []),
                "tipo": "; ".join(x.get("formats") or []), "id_base": x.get("id"),
                "url": urls[0]["url"] if urls else "",
            })
        page += 1
        time.sleep(5)
    return rows[:MAX]


ITEM = re.compile(r'<div headers="t1"[^>]*><a href="(/handle/[^"]+)"[^>]*>(.*?)</a></div>'
                  r'<div headers="t2"[^>]*>(.*?)</div>.*?<div class="data">([^<]*)</div>', re.DOTALL)


def educapes(q: str) -> list[dict]:
    rows = []
    for start in range(0, MAX, 100):
        r = requests.get(EDUCAPES, params={"query": q, "rpp": 100, "start": start}, timeout=120)
        r.raise_for_status()
        found = ITEM.findall(r.text)
        if not found:
            break
        for handle, title, authors, date in found:
            year = re.search(r"(\d{4})", date)
            rows.append({
                "base": "EduCAPES", "titulo": html.unescape(title).strip(),
                "ano": year.group(1) if year else "",
                "autores": html.unescape(authors).strip(),
                "fonte": "EduCAPES", "tipo": "", "id_base": handle,
                "url": "https://educapes.capes.gov.br" + handle,
            })
        time.sleep(2)
    return rows[:MAX]


def main() -> None:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--bases", nargs="+", choices=["bdtd", "educapes"], default=["bdtd", "educapes"])
    bases = ap.parse_args().bases
    tri = pd.read_csv(ROOT / "docs" / "revisao" / "triagem.csv", dtype=str)
    seen = set(tri.titulo.map(norm))
    queries = {**(BDTD_QUERIES if "bdtd" in bases else {}),
               **(EDUCAPES_QUERIES if "educapes" in bases else {})}
    for qid, q in queries.items():
        rows = bdtd(q) if qid.startswith("B") else educapes(q)
        df = pd.DataFrame(rows)
        if df.empty:
            print(qid, "sem resultados")
            continue
        df["duplicata_da_triagem"] = df.titulo.map(norm).isin(seen)
        df.to_csv(OUT / f"{qid}.csv", index=False)
        print(f"{qid}: {len(df)} registros, {int(df.duplicata_da_triagem.sum())} já triados")


if __name__ == "__main__":
    main()
