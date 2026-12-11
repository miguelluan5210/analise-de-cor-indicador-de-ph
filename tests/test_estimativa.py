from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import pytest

from indicador.estimativa import curva_de_referencia, estimar_ph
from indicador.segmentacao import regioes_da_foto

CORES = pd.read_csv(Path(__file__).resolve().parents[1] / "resultados" / "cores.csv")


@pytest.fixture(params=["papel", "tubo"])
def curva(request):
    return curva_de_referencia(CORES, request.param)


def test_curva_para_no_ponto_mais_vermelho(curva):
    # o leite de magnésia (pH 10,5) volta a ficar menos vermelho e fica fora da curva
    assert curva.ph.max() == pytest.approx(9.5)
    assert curva.matiz[-1] == curva.matiz.min()


def test_amarelo_nao_vira_numero(curva):
    est = estimar_ph(99.0, curva)
    assert est.zona == "amarelo" and est.ph is None


def test_vermelho_alem_da_curva(curva):
    est = estimar_ph(30.0, curva)
    assert est.zona == "vermelho" and est.ph is None


def test_pontos_de_referencia_voltam_no_proprio_ph(curva):
    i = int(np.flatnonzero(curva.ph == 8.3)[0])
    assert estimar_ph(curva.matiz[i], curva).ph == pytest.approx(8.3)


def test_estimativa_cresce_conforme_o_matiz_cai(curva):
    phs = [estimar_ph(m, curva).ph for m in (85, 75, 65, 55)]
    assert all(p is not None for p in phs)
    assert phs == sorted(phs)


def test_texto_usa_virgula_decimal(curva):
    assert "," in estimar_ph(70.0, curva).faixa


def test_regioes_da_foto_com_uma_regiao_so():
    img = np.full((300, 300, 3), 225, np.uint8)
    img[80:220, 120:170] = (20, 200, 220)  # BGR amarelo
    regioes = regioes_da_foto(img)
    assert list(regioes) == ["amostra"]


def test_regioes_da_foto_sem_indicador():
    with pytest.raises(ValueError):
        regioes_da_foto(np.full((200, 200, 3), 225, np.uint8))


def test_regioes_da_foto_com_papel_e_tubo():
    img = cv2.imread(str(Path(__file__).resolve().parents[1] / "data" / "fotos" / "bicarbonato.png"))
    assert set(regioes_da_foto(img)) == {"papel", "tubo"}
