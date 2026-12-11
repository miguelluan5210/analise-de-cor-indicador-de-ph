"""Correção de iluminação usando o papel branco do fundo de cada foto.

O celular ajusta balanço de branco e exposição sozinho, então a mesma cor sai
diferente de uma foto pra outra. Todas as fotos têm papel branco atrás do tubo:
uso a cor desse fundo, perto das regiões medidas, como referência de neutro e
ajusto os canais (von Kries no RGB linear) pra ele ficar cinza.
"""

import cv2
import numpy as np

from .cor import linear_para_srgb, srgb_para_linear
from .segmentacao import Regiao


def mascara_fundo(
    img_rgb: np.ndarray,
    regioes: dict[str, Regiao],
    margem: int = 60,
    sat_max: int = 40,
    brilho_min: int = 120,
) -> np.ndarray:
    """Pixels do fundo branco/cinza em volta do papel e do tubo."""
    h, w = img_rgb.shape[:2]
    perto = np.zeros((h, w), bool)
    indicador = np.zeros((h, w), bool)
    for reg in regioes.values():
        x, y, rw, rh = reg.caixa
        perto[max(0, y - margem) : y + rh + margem, max(0, x - margem) : x + rw + margem] = True
        indicador |= reg.mascara
    # afasta da borda do indicador pra não pegar halo colorido
    indicador = cv2.dilate(indicador.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)
    hsv = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2HSV)
    neutro = (hsv[..., 1] < sat_max) & (hsv[..., 2] > brilho_min)
    return perto & neutro & ~indicador


def ganhos_do_fundo(img_rgb: np.ndarray, fundo: np.ndarray, min_pixels: int = 500) -> np.ndarray:
    """Ganho por canal que deixa a mediana do fundo neutra, mantendo o brilho."""
    if fundo.sum() < min_pixels:
        raise ValueError("pouco fundo neutro na foto pra corrigir a iluminação")
    ref = srgb_para_linear(np.median(img_rgb[fundo].astype(float), axis=0))
    return ref.mean() / ref


def corrigir(rgb, ganhos: np.ndarray) -> np.ndarray:
    """Aplica os ganhos numa cor sRGB 0-255."""
    return linear_para_srgb(srgb_para_linear(rgb) * ganhos)
