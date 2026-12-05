"""Human check of the LLM screening of the systematic review (P9, declaração de uso de IA).

1. `sortear`: draws a stratified sample of `docs/revisao/triagem.csv` (seed fixed): 40 records the
   LLM included and 60 it excluded (excluded split by stage: title / abstract / other), and writes a
   BLIND spreadsheet with title, year, authors, source and link, without the LLM decision, rows in
   random order. A second sheet has the inclusion criteria (sintese.md, section 2).
   Output: annotation/conferencia_triagem.xlsx and data/reference/conferencia_triagem_amostra.csv.
2. `avaliar`: reads the filled spreadsheet and reports agreement with the LLM (accuracy, Cohen's
   kappa, false-exclusion rate weighted back to the full screening) and lists the disagreements.
   Output: docs/resultados/conferencia-triagem.json.

Usage: python scripts/review_check.py sortear | avaliar [--planilha caminho.xlsx]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
SCREEN = ROOT / "docs" / "revisao" / "triagem.csv"
SHEET = ROOT / "annotation" / "conferencia_triagem.xlsx"
SAMPLE = ROOT / "data" / "reference" / "conferencia_triagem_amostra.csv"
OUT = ROOT / "docs" / "resultados" / "conferencia-triagem.json"
SEED = 20261205
N_IN, N_OUT = 40, 60

CRITERIA = [
    ("Incluir", "Estudos empíricos ou revisões, de 2008 em diante, que atendam a pelo menos uma condição:"),
    ("A", "Relacionam evasão, permanência ou oferta da EPT técnica brasileira ao território, à estrutura produtiva ou ao mercado de trabalho local."),
    ("B", "Medem evasão ou eficiência na Rede Federal em escala multicampi ou nacional."),
    ("C", "Estudam evasão em cursos técnicos EaD."),
    ("D", "Estimam o efeito de choques de demanda de trabalho local sobre escolarização ou evasão."),
    ("Excluir", "Só ensino superior; estudo de caso de um curso ou campus sem variável territorial ou de mercado; relato de prática; sem relação com evasão ou contexto produtivo; duplicata."),
]


def stage(e: str) -> str:
    e = str(e).lower()
    return "título" if e.startswith("título") else "resumo" if e.startswith("resumo") else "outra"


def draw() -> pd.DataFrame:
    t = pd.read_csv(SCREEN)
    rng = np.random.default_rng(SEED)
    inc = t[t.incluido == "sim"].sample(N_IN, random_state=SEED)
    exc = t[t.incluido != "sim"].assign(_st=lambda x: x.etapa.map(stage))
    shares = exc._st.value_counts(normalize=True)
    alloc = (shares * N_OUT).round().astype(int)
    alloc[alloc.idxmax()] += N_OUT - alloc.sum()
    exc_s = pd.concat([exc[exc._st == s].sample(min(n, (exc._st == s).sum()), random_state=SEED)
                       for s, n in alloc.items()])
    s = pd.concat([inc, exc_s.drop(columns="_st")])
    return s.iloc[rng.permutation(len(s))].reset_index(drop=True)


def write_sheet(s: pd.DataFrame) -> None:
    SAMPLE.parent.mkdir(parents=True, exist_ok=True)
    s[["id"]].to_csv(SAMPLE, index=False)
    wb = Workbook()
    ws = wb.active
    ws.title = "conferencia"
    head = ["id", "titulo", "ano", "autores", "fonte", "link", "incluir (sim/não)", "categoria (A/B/C/D)", "comentário"]
    ws.append(head)
    for _, r in s.iterrows():
        link = r.doi if isinstance(r.doi, str) and r.doi else r.openalex
        ws.append([int(r.id), r.titulo, r.ano, r.autores, r.fonte, link, None, None, None])
    bold, fill = Font(bold=True), PatternFill("solid", fgColor="FFF2CC")
    for c in ws[1]:
        c.font = bold
    for col in "GHI":
        for c in ws[col][1:]:
            c.fill = fill
    widths = {"A": 7, "B": 70, "C": 7, "D": 30, "E": 28, "F": 34, "G": 16, "H": 18, "I": 40}
    for k, w in widths.items():
        ws.column_dimensions[k].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    dv = DataValidation(type="list", formula1='"sim,não"', allow_blank=True)
    dv.add(f"G2:G{len(s) + 1}")
    cat = DataValidation(type="list", formula1='"A,B,C,D"', allow_blank=True)
    cat.add(f"H2:H{len(s) + 1}")
    ws.add_data_validation(dv)
    ws.add_data_validation(cat)
    ws.freeze_panes = "B2"
    cr = wb.create_sheet("criterios")
    cr.append(["Critério", "Descrição"])
    for row in CRITERIA:
        cr.append(list(row))
    cr.append([])
    cr.append(["Como preencher", "Decida pelo título e, se precisar, abra o link e leia o resumo. Não consulte a triagem original (triagem.csv) antes de terminar."])
    cr.column_dimensions["A"].width = 16
    cr.column_dimensions["B"].width = 110
    for c in cr[1]:
        c.font = bold
    SHEET.parent.mkdir(parents=True, exist_ok=True)
    wb.save(SHEET)


def cohen_kappa(a: pd.Series, b: pd.Series) -> float:
    po = (a == b).mean()
    pe = sum((a == v).mean() * (b == v).mean() for v in set(a) | set(b))
    return float((po - pe) / (1 - pe)) if pe < 1 else 1.0


def evaluate(path: Path) -> dict:
    ws = load_workbook(path, read_only=True)["conferencia"]
    rows = list(ws.iter_rows(values_only=True))
    h = pd.DataFrame(rows[1:], columns=rows[0])
    h = h[h["incluir (sim/não)"].isin(["sim", "não"])].rename(columns={"incluir (sim/não)": "humano"})
    t = pd.read_csv(SCREEN)[["id", "incluido", "etapa", "titulo"]]
    m = h[["id", "humano", "comentário"]].merge(t, on="id")
    m["llm"] = np.where(m.incluido == "sim", "sim", "não")
    total = pd.read_csv(SCREEN).incluido.eq("sim").agg(["sum", "size"])
    n_inc_all, n_all = int(total["sum"]), int(total["size"])
    exc = m[m.llm == "não"]
    false_exc = float((exc.humano == "sim").mean()) if len(exc) else float("nan")
    inc = m[m.llm == "sim"]
    false_inc = float((inc.humano == "não").mean()) if len(inc) else float("nan")
    res = {
        "n_conferidos": len(m), "concordancia": float((m.humano == m.llm).mean()),
        "kappa_cohen": cohen_kappa(m.humano, m.llm),
        "taxa_falsa_exclusao": false_exc, "taxa_falsa_inclusao": false_inc,
        "estimativa_estudos_perdidos": false_exc * (n_all - n_inc_all) if len(exc) else None,
        "discordancias": m.loc[m.humano != m.llm, ["id", "titulo", "llm", "humano", "etapa", "comentário"]]
        .to_dict("records"),
        "nota": "Amostra estratificada (40 incluídos, 60 excluídos); a taxa de falsa exclusão é extrapolada para todos os excluídos.",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("acao", choices=["sortear", "avaliar"])
    ap.add_argument("--planilha", type=Path, default=SHEET)
    a = ap.parse_args()
    if a.acao == "sortear":
        s = draw()
        write_sheet(s)
        print(f"{len(s)} registros em {SHEET}")
    else:
        r = evaluate(a.planilha)
        print({k: v for k, v in r.items() if k != "discordancias"})
        print(len(r["discordancias"]), "discordâncias")


if __name__ == "__main__":
    main()
