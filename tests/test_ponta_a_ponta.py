from pathlib import Path

import pandas as pd

from indicador.__main__ import main

RAIZ = Path(__file__).resolve().parents[1]


def test_roda_com_as_fotos_do_trabalho(tmp_path):
    main(["--dados", str(RAIZ / "data"), "--saida", str(tmp_path)])
    df = pd.read_csv(tmp_path / "cores.csv")
    assert len(df) == 12
    for figura in ["01_regioes_medidas.png", "02_matiz_vs_ph.png", "03_paleta.png"]:
        assert (tmp_path / "figuras" / figura).stat().st_size > 0
    papel = df[df.parte == "papel"].set_index("amostra")
    # amarelo no ácido, vermelho-alaranjado no sabão
    assert papel.loc["Suco de limão", "matiz_graus"] > 90
    assert papel.loc["Sabão dissolvido", "matiz_graus"] < 60
