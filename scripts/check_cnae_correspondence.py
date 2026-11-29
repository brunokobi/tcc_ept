"""Check the CNAE harmonization (P21) against IBGE's official correspondence tables.

Downloads the CNAE-Subclasses packages from IBGE's FTP (2.0, 2.2 and 2.3 editions), extracts the
official correspondence tables 2.1 → 2.2 and 2.2 → 2.3 to `data/external/cnae_correspondencias/`,
chains them into 2.1 → 2.3 and compares each old code in `data/reference/cnae_correspondencia_23.csv`
with the official successors. Codes that only exist in CNAE 2.0 have no official table on the FTP
(2.0 → 2.1 is not published there); for those the check is limited to "the successors exist in 2.3".

Usage:
  python scripts/check_cnae_correspondence.py            # download + extract + compare
  python scripts/check_cnae_correspondence.py --sem-baixar  # compare from the versioned CSVs
Needs the `ibge` extra (xlrd) only for the extraction step.
"""

from __future__ import annotations

import argparse
import json
import re
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/ibge_cnae"
OUT = ROOT / "data/external/cnae_correspondencias"
OURS = ROOT / "data/reference/cnae_correspondencia_23.csv"
SUBCLASSES_23 = ROOT / "data/external/cnae_subclasses.csv"
REPORT = ROOT / "docs/resultados/cnae-correspondencia.json"

FTP = "https://ftp.ibge.gov.br/Informacoes_Gerais_e_Referencia/Classificacoes/CNAE"
PACKAGES = {
    "cnae20": f"{FTP}/cnae2.0_subclasses.zip",
    "cnae22": f"{FTP}/cnae2_2/cnae_2_2_subclasses_xls_20150609.zip",
    "cnae23": f"{FTP}/cnae2_3/cnae_subclasses_2_3_xls.zip",
}
CODE = re.compile(r"^\d{4}-\d/\d{2}$")


def norm(code: str) -> str:
    return code.replace("-", "").replace("/", "")


def download() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in PACKAGES.items():
        z = RAW / f"{name}.zip"
        if not z.exists():
            urllib.request.urlretrieve(url, z)
        with zipfile.ZipFile(z) as f:
            f.extractall(RAW / name)


def read_pairs(path: Path, col_from: int = 0, col_to: int = 1) -> pd.DataFrame:
    """Official tables list the old code once and its successors on the following rows."""
    df = pd.read_excel(path, header=None, dtype=str).fillna("")
    rows, last = [], None
    for _, r in df.iterrows():
        a, b = r[col_from].strip(), r[col_to].strip()
        if CODE.match(a):
            last = a
        if CODE.match(b) and last:
            parcial = len(r) > 2 and r[2].strip() == "*"
            rows.append((norm(last), norm(b), parcial))
    return pd.DataFrame(rows, columns=["de", "para", "parcial"]).drop_duplicates()


def extract() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    t21_22 = read_pairs(next((RAW / "cnae22").rglob("correspondencia2.xls")))
    t22_23 = read_pairs(next((RAW / "cnae23").rglob("*2_2 x 2_3.xls")))
    # The 2.0 package only has 2.0 × CNAE-Fiscal 1.1; its first column is the 2.0 code list.
    t20 = read_pairs(next((RAW / "cnae20").rglob("correspondencia1.xls")), 1, 3)
    t21_22.to_csv(OUT / "cnae_subclasses_21_22.csv", index=False)
    t22_23.to_csv(OUT / "cnae_subclasses_22_23.csv", index=False)
    pd.Series(sorted(set(t20.de)), name="cnae_20").to_csv(OUT / "cnae_subclasses_20_codigos.csv",
                                                          index=False)


def compare() -> dict:
    t21_22 = pd.read_csv(OUT / "cnae_subclasses_21_22.csv", dtype=str)
    t22_23 = pd.read_csv(OUT / "cnae_subclasses_22_23.csv", dtype=str)
    codes20 = set(pd.read_csv(OUT / "cnae_subclasses_20_codigos.csv", dtype=str).cnae_20)
    codes23 = set(pd.read_csv(SUBCLASSES_23, dtype=str).iloc[:, 0].map(norm))
    chain = t21_22.merge(t22_23, left_on="para", right_on="de", suffixes=("_a", "_b"))
    chain = chain.rename(columns={"de_a": "de", "para_b": "para"})[["de", "para"]]
    official = pd.concat([chain, t22_23[["de", "para"]]]).drop_duplicates()
    # Identity rows of codes that no longer exist in 2.3 are table artifacts, not successors.
    official = official[official.para.isin(codes23)]
    ours = pd.read_csv(OURS, dtype=str)
    rows = []
    for old, g in ours.groupby("cnae_origem", sort=False):
        mine = set(g.cnae_23)
        off = set(official.loc[official.de == old, "para"])
        editions = [e for e, s in [("2.0", codes20), ("2.1", set(t21_22.de)),
                                   ("2.2", set(t22_23.de))] if old in s]
        if not off:
            status = "sem tabela oficial" if editions else "código inexistente nas edições 2.0–2.3"
        else:
            status = "igual" if off == mine else "difere"
        rows.append({"cnae_origem": old, "edicoes": editions, "sucessores_projeto": sorted(mine),
                     "sucessores_oficiais": sorted(off), "alvos_validos_23": mine <= codes23,
                     "status": status, "regra": g.regra.iloc[0]})
    summary = pd.Series([r["status"] for r in rows]).value_counts().to_dict()
    return {"resumo": summary, "codigos": rows}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sem-baixar", action="store_true", help="use the versioned CSVs")
    args = ap.parse_args()
    if not args.sem_baixar:
        download()
        extract()
    res = compare()
    REPORT.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(res["resumo"])
    for r in res["codigos"]:
        if r["status"] != "igual":
            print(f"{r['cnae_origem']}: {r['status']} | projeto {r['sucessores_projeto']} | "
                  f"oficial {r['sucessores_oficiais']}")


if __name__ == "__main__":
    main()
