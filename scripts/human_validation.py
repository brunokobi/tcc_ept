"""Human validation of the LLM reference sample (ADR-0004 item 4, P12).

1. `sortear`: draws 80 subclasses of the TEST split (seed fixed, strata = reference axis, at least
   2 per axis when available) and writes a BLIND spreadsheet: no reference label, no classifier
   output, rows in random order. Output: annotation/validacao_humana.xlsx and the list of drawn
   ids in data/reference/validacao_humana_amostra.csv.
2. `avaliar`: reads the filled spreadsheet and reports agreement of the human with (a) the LLM
   reference (Krippendorff's alpha, accuracy, also counting the reference's secondary axes) and
   (b) the final classifier T (accuracy, macro-F1 with bootstrap CI).
   Output: docs/resultados/validacao-humana.json.

Usage: python scripts/human_validation.py sortear | avaliar [--planilha caminho.xlsx]
       python scripts/human_validation.py avaliar-llm --respostas r.json --anotador llm:<modelo>
(avaliar-llm: independent LLM annotation of the same sample; NOT a human validation, written to
docs/resultados/validacao-llm-independente.json)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from tcc_aderencia.classifier.evaluate import (
    NAO_SE_APLICA,
    bootstrap_f1,
    krippendorff_nominal,
    per_axis_metrics,
)
from tcc_aderencia.config import DATA, PROCESSED, REFERENCE, ROOT, SEED

N = 80
SHEET = ROOT / "annotation" / "validacao_humana.xlsx"
IDS = REFERENCE / "validacao_humana_amostra.csv"
OUT = ROOT / "docs" / "resultados" / "validacao-humana.json"
OUT_LLM = ROOT / "docs" / "resultados" / "validacao-llm-independente.json"


def allocate(counts: pd.Series, n: int, floor: int = 2) -> pd.Series:
    base = counts.clip(upper=floor)
    rest = n - base.sum()
    extra = (counts - base) / (counts - base).sum() * rest
    alloc = base + np.floor(extra).astype(int)
    short = n - alloc.sum()
    order = (extra - np.floor(extra)).sort_values(ascending=False).index
    for k in order[:short]:
        alloc[k] += 1
    return alloc.clip(upper=counts)


def draw() -> pd.DataFrame:
    gold = pd.read_csv(REFERENCE / "gold_v1.csv", dtype=str)
    test = gold[gold.split == "teste"]
    alloc = allocate(test.eixo_principal.value_counts(), N)
    rng = np.random.default_rng(SEED + 12)
    parts = [g.iloc[rng.choice(len(g), alloc[e], replace=False)]
             for e, g in test.groupby("eixo_principal") if alloc.get(e, 0) > 0]
    sample = pd.concat(parts)
    return sample.iloc[rng.permutation(len(sample))][["cnae_subclasse"]].reset_index(drop=True)


def write_sheet(ids: pd.DataFrame) -> None:
    cnae = pd.read_csv(DATA / "external" / "cnae_subclasses.csv", dtype=str)
    rows = ids.merge(cnae, on="cnae_subclasse", how="left")
    eixos = sorted(pd.read_csv(DATA / "external" / "cnct4_cursos.csv").query(
        "eixo != 'Militar'").eixo.unique())
    wb = Workbook()
    ws = wb.active
    ws.title = "anotacao"
    cols = [("n", 5), ("cnae_subclasse", 11), ("descricao", 45),
            ("compreende_nao_compreende", 70), ("atividades", 50), ("eixo_principal", 34),
            ("eixos_secundarios", 34), ("confianca_1a3", 12), ("nota", 40)]
    head, fill = PatternFill("solid", fgColor="DDEBF7"), PatternFill("solid", fgColor="FFF2CC")
    for j, (c, w) in enumerate(cols, 1):
        cell = ws.cell(row=1, column=j, value=c)
        cell.font, cell.fill = Font(bold=True), head
        ws.column_dimensions[cell.column_letter].width = w
    for i, r in enumerate(rows.itertuples(), 2):
        vals = [i - 1, r.cnae_subclasse, r.descricao, r.observacoes, (r.atividades or "")[:1500]]
        for j, v in enumerate(vals, 1):
            ws.cell(row=i, column=j, value=v).alignment = Alignment(wrap_text=True, vertical="top")
        for j in (6, 7, 8, 9):
            ws.cell(row=i, column=j).fill = fill
    lists = wb.create_sheet("eixos")
    for i, e in enumerate([*eixos, NAO_SE_APLICA], 1):
        lists.cell(row=i, column=1, value=e)
    last = len(rows) + 1
    dv = DataValidation(type="list", formula1=f"=eixos!$A$1:$A${len(eixos) + 1}", allow_blank=True)
    dv.error, dv.errorTitle = "Escolha um eixo da lista", "Eixo inválido"
    ws.add_data_validation(dv)
    dv.add(f"F2:F{last}")
    conf = DataValidation(type="list", formula1='"1,2,3"', allow_blank=True)
    ws.add_data_validation(conf)
    conf.add(f"H2:H{last}")
    ws.freeze_panes = "C2"
    instr = wb.create_sheet("instrucoes", 0)
    lines = [
        "Validação humana da amostra de referência (ADR-0004, P12). Tempo estimado: 1,5 a 2 horas.",
        "1. Leia a descrição, o 'compreende / não compreende' e as atividades da subclasse CNAE.",
        ("2. eixo_principal: escolha na lista o eixo tecnológico do CNCT cujos cursos técnicos "
         "mais formam para essa atividade. Use 'Não se aplica' se nenhum curso técnico forma."),
        "3. eixos_secundarios: opcional, outros eixos relevantes separados por ';'.",
        "4. confianca_1a3: 1 = dúvida grande, 2 = razoável, 3 = certeza.",
        "5. Não consulte o classificador, o mapa do projeto nem a planilha de referência.",
        "Depois: python scripts/human_validation.py avaliar",
    ]
    for i, line in enumerate(lines, 1):
        instr.cell(row=i, column=1, value=line)
    instr.column_dimensions["A"].width = 120
    SHEET.parent.mkdir(exist_ok=True)
    wb.save(SHEET)


def read_sheet(path) -> pd.DataFrame:
    ws = load_workbook(path, read_only=True)["anotacao"]
    rows = list(ws.iter_rows(values_only=True))
    df = pd.DataFrame(rows[1:], columns=rows[0])
    df["cnae_subclasse"] = df.cnae_subclasse.astype(str).str.zfill(7)
    return df


def evaluate(path) -> dict:
    human = read_sheet(path)
    done = human[human.eixo_principal.notna() & (human.eixo_principal.astype(str).str.strip() != "")]
    if len(done) < 0.9 * len(human):
        sys.exit(f"Planilha incompleta: {len(done)} de {len(human)} linhas com eixo_principal.")
    return compare(done, "humano", OUT)


def evaluate_llm(path, label: str) -> dict:
    """Independent LLM annotation (JSON list with cnae_subclasse, eixo_principal, confianca).
    NOT a human validation: it measures whether the LLM reference depends on the model that
    produced it. Output in a separate file."""
    r = pd.DataFrame(json.loads(Path(path).read_text(encoding="utf-8")))
    r["cnae_subclasse"] = r.cnae_subclasse.astype(str).str.zfill(7)
    r = r.rename(columns={"confianca": "confianca_1a3"})
    ids = pd.read_csv(IDS, dtype=str)
    if set(r.cnae_subclasse) != set(ids.cnae_subclasse):
        sys.exit("As respostas não cobrem exatamente a amostra sorteada.")
    return compare(r, label, OUT_LLM)


def compare(done: pd.DataFrame, label: str, out_path) -> dict:
    gold = pd.read_csv(REFERENCE / "gold_v1.csv", dtype=str)
    final = pd.read_parquet(PROCESSED / "map_t_llm_final.parquet")
    m = done[["cnae_subclasse", "eixo_principal", "confianca_1a3"]].rename(
        columns={"eixo_principal": "humano"}).merge(
        gold[["cnae_subclasse", "eixo_principal", "eixos_secundarios"]], on="cnae_subclasse")
    m = m.merge(final[["cnae_subclasse", "eixo_pred"]], on="cnae_subclasse", how="left")
    m["eixo_pred"] = m.eixo_pred.fillna("(sem predição)")
    sec = m.eixos_secundarios.fillna("").str.split(";")
    in_sec = [h in [s.strip() for s in ss] for h, ss in zip(m.humano, sec, strict=True)]

    hum_gold = m[["cnae_subclasse"]].assign(eixo_principal=m.humano)
    t_vs_h = per_axis_metrics(hum_gold, m[["cnae_subclasse", "eixo_pred"]])
    f1, lo, hi = bootstrap_f1(hum_gold, m[["cnae_subclasse", "eixo_pred"]])
    conf = pd.to_numeric(m.confianca_1a3, errors="coerce")
    out = {
        "anotador": label,
        "n": len(m),
        "anotador_x_referencia_llm": {
            "alfa_krippendorff": round(krippendorff_nominal(m[["humano", "eixo_principal"]]), 4),
            "acuracia": round(float((m.humano == m.eixo_principal).mean()), 4),
            "acuracia_aceitando_secundarios": round(float(
                ((m.humano == m.eixo_principal) | pd.Series(in_sec)).mean()), 4),
            "acuracia_confianca_3": round(float((m.humano == m.eixo_principal)[conf == 3].mean()), 4)
            if (conf == 3).any() else None,
        },
        "anotador_x_classificador_T": {
            "acuracia": round(float(t_vs_h.loc[t_vs_h.eixo == "micro", "f1"].iat[0]), 4),
            "macro_f1": round(f1, 4), "ic95": [round(lo, 4), round(hi, 4)],
        },
        "divergencias": m.loc[m.humano != m.eixo_principal,
                              ["cnae_subclasse", "humano", "eixo_principal", "eixo_pred"]]
        .rename(columns={"humano": "anotador", "eixo_principal": "referencia_llm",
                         "eixo_pred": "classificador_T"}).to_dict(orient="records"),
    }
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("acao", choices=["sortear", "avaliar", "avaliar-llm"])
    ap.add_argument("--planilha", default=str(SHEET))
    ap.add_argument("--respostas", help="avaliar-llm: JSON com as respostas do LLM independente")
    ap.add_argument("--anotador", default="llm", help="avaliar-llm: rótulo do anotador")
    a = ap.parse_args()
    if a.acao == "sortear":
        if SHEET.exists():
            sys.exit(f"{SHEET} já existe; apague-o para sortear de novo.")
        ids = draw()
        ids.to_csv(IDS, index=False)
        write_sheet(ids)
        print(f"{len(ids)} subclasses → {SHEET}")
    else:
        out = evaluate(a.planilha) if a.acao == "avaliar" else evaluate_llm(a.respostas, a.anotador)
        print(json.dumps({k: v for k, v in out.items() if k != "divergencias"}, indent=2,
                         ensure_ascii=False))


if __name__ == "__main__":
    main()
