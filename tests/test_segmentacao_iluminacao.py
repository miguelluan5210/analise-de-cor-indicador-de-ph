import cv2
import numpy as np
import pytest

from indicador.cor import srgb_para_linear
from indicador.iluminacao import corrigir, ganhos_do_fundo, mascara_fundo
from indicador.segmentacao import segmentar


def foto_sintetica(fundo=(225, 225, 225)):
    """Fundo claro, papel amarelo à esquerda e tubo laranja à direita (RGB)."""
    img = np.full((300, 300, 3), fundo, np.uint8)
    img[80:220, 60:100] = (220, 200, 20)
    img[60:240, 170:230] = (210, 110, 30)
    return img


def test_segmenta_papel_a_esquerda_e_tubo_a_direita():
    img = foto_sintetica()
    regioes = segmentar(cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    assert regioes["papel"].caixa == (60, 80, 40, 140)
    assert regioes["tubo"].caixa == (170, 60, 60, 180)


def test_segmentacao_falha_sem_duas_regioes():
    img = np.full((100, 100, 3), 225, np.uint8)
    with pytest.raises(ValueError):
        segmentar(img)


def test_correcao_deixa_o_fundo_neutro():
    img = foto_sintetica(fundo=(240, 230, 212))  # fundo levemente amarelado, como luz quente
    regioes = segmentar(cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    fundo = mascara_fundo(img, regioes)
    assert fundo.sum() > 500
    assert not (fundo & regioes["papel"].mascara).any()
    lin = srgb_para_linear(corrigir([240, 230, 212], ganhos_do_fundo(img, fundo)))
    assert lin.max() - lin.min() < 1e-6


def test_correcao_nao_muda_foto_ja_neutra():
    img = foto_sintetica()
    regioes = segmentar(cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    ganhos = ganhos_do_fundo(img, mascara_fundo(img, regioes))
    np.testing.assert_allclose(ganhos, 1, atol=1e-9)
