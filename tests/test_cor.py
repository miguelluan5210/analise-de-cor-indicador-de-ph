import numpy as np
import pytest

from indicador.cor import angulo_de_matiz, cor_mediana, delta_e00, delta_e76, rgb_para_lab


def test_branco_e_preto():
    np.testing.assert_allclose(rgb_para_lab([255, 255, 255]), [100, 0, 0], atol=1e-3)
    np.testing.assert_allclose(rgb_para_lab([0, 0, 0]), [0, 0, 0], atol=1e-6)


def test_vermelho_srgb():
    # valor de referência do sRGB (255, 0, 0) em CIELAB D65
    np.testing.assert_allclose(rgb_para_lab([255, 0, 0]), [53.2408, 80.0925, 67.2032], atol=1e-2)


@pytest.mark.parametrize(
    "lab, esperado",
    [([50, 10, 0], 0.0), ([50, 0, 10], 90.0), ([50, -10, 0], 180.0), ([50, 0, -10], 270.0)],
)
def test_angulo_de_matiz(lab, esperado):
    assert angulo_de_matiz(lab) == pytest.approx(esperado)


def test_amarelo_tem_matiz_maior_que_laranja():
    assert angulo_de_matiz(rgb_para_lab([230, 210, 20])) > angulo_de_matiz(rgb_para_lab([200, 90, 40]))


def test_delta_e76():
    assert delta_e76([50, 0, 0], [53, 4, 0]) == pytest.approx(5.0)


# pares de teste publicados por Sharma, Wu e Dalal (2005)
@pytest.mark.parametrize(
    "lab1, lab2, esperado",
    [
        ([50, 2.6772, -79.7751], [50, 0, -82.7485], 2.0425),
        ([50, 3.1571, -77.2803], [50, 0, -82.7485], 2.8615),
        ([50, 2.8361, -74.0200], [50, 0, -82.7485], 3.4412),
        ([50, 0, 0], [50, -1, 2], 2.3669),
        ([50, 2.5, 0], [73, 25, -18], 27.1492),
        ([60.2574, -34.0099, 36.2677], [60.4626, -34.1751, 39.4387], 1.2644),
    ],
)
def test_delta_e00_referencia(lab1, lab2, esperado):
    assert delta_e00(lab1, lab2) == pytest.approx(esperado, abs=1e-4)


def test_delta_e00_simetrico_e_zero():
    a, b = [60, 20, 30], [55, 10, 45]
    assert delta_e00(a, a) == pytest.approx(0)
    assert delta_e00(a, b) == pytest.approx(delta_e00(b, a))


def test_cor_mediana_ignora_reflexo():
    img = np.full((10, 10, 3), [200, 150, 20], np.uint8)
    img[0, :3] = 255  # reflexo
    np.testing.assert_allclose(cor_mediana(img, np.ones((10, 10), bool)), [200, 150, 20])
