"""Linha de comando: python -m indicador [--dados data] [--saida resultados]."""

import argparse
from pathlib import Path

import pandas as pd

from . import graficos
from .analise import medir_amostras


def main(argv=None):
    ap = argparse.ArgumentParser(description="Mede a cor do indicador em cada foto e relaciona com o pH.")
    ap.add_argument("--dados", type=Path, default=Path("data"), help="pasta com amostras.csv e fotos/")
    ap.add_argument("--saida", type=Path, default=Path("resultados"), help="pasta de saída")
    args = ap.parse_args(argv)

    figuras = args.saida / "figuras"
    figuras.mkdir(parents=True, exist_ok=True)
    amostras = pd.read_csv(args.dados / "amostras.csv")
    df, regioes = medir_amostras(amostras, args.dados / "fotos")

    df.round(2).to_csv(args.saida / "cores.csv", index=False)
    graficos.regioes_medidas(regioes, figuras / "01_regioes_medidas.png")
    graficos.matiz_vs_ph(df, figuras / "02_matiz_vs_ph.png", prefixo="c")
    graficos.paleta(df, figuras / "03_paleta.png", prefixo="c")
    print(
        df[["amostra", "ph_aproximado", "parte", "matiz_bruto", "matiz_graus", "delta_e00_vs_acido"]]
        .round(1)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
