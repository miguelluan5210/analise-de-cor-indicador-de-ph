import numpy as np

from indicador.estimativa import Estimativa
from interface.componentes import escala, valor_ph


def test_valor_por_zona():
    assert valor_ph(Estimativa(None, "", "amarelo"))[0] == "≤ 7"
    assert valor_ph(Estimativa(None, "", "vermelho"))[0] == "≥ 9,5"
    assert valor_ph(Estimativa(8.34, "", "viragem"))[0] == "8,3"


def test_escala_marca_o_ponto_certo():
    html = escala(Estimativa(7.0, "", "viragem"))
    assert 'class="marcador" style="left:50.00%"' in html


def test_escala_mostra_faixa_quando_nao_ha_numero():
    assert 'class="faixa" style="left:0;width:50%"' in escala(Estimativa(None, "", "amarelo"))
    assert "right:0" in escala(Estimativa(None, "", "vermelho"))
    assert np.isclose(9.5 / 14 * 100, 67.857, atol=1e-3)
