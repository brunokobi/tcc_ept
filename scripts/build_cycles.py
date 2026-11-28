"""PNP cycle panel (spec 01): one row per technical-course cycle, editions 2018–2023, with the
territory of the teaching unit and the matched CNCT course.

Usage: python scripts/build_cycles.py [--saida caminho.parquet]
Output: data/processed/pnp_ciclos.parquet (default)
"""

from __future__ import annotations

import argparse
from pathlib import Path

from tcc_aderencia.config import PROCESSED
from tcc_aderencia.ingest.pnp import load_cycles, match_courses_to_cnct

EDITIONS = list(range(2018, 2024))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default=str(PROCESSED / "pnp_ciclos.parquet"))
    out = Path(ap.parse_args().saida)
    cycles = match_courses_to_cnct(load_cycles(EDITIONS))
    out.parent.mkdir(parents=True, exist_ok=True)
    cycles.to_parquet(out)
    print(f"{len(cycles)} ciclos; {cycles.curso_cnct.notna().mean():.4f} casados ao CNCT → {out}")


if __name__ == "__main__":
    main()
