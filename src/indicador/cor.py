"""Conversão de cor e métricas: CIELAB, ângulo de matiz e diferença de cor."""

import numpy as np

_M_SRGB_XYZ = np.array(
    [[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]]
)
_BRANCO_D65 = np.array([0.95047, 1.0, 1.08883])


def cor_mediana(img_rgb: np.ndarray, mascara: np.ndarray) -> np.ndarray:
    """Cor mediana (RGB 0-255) da região. A mediana ignora reflexo e sombra."""
    return np.median(img_rgb[mascara].astype(float), axis=0)


def srgb_para_linear(rgb: np.ndarray) -> np.ndarray:
    c = np.asarray(rgb, dtype=float) / 255.0
    return np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)


def linear_para_srgb(lin: np.ndarray) -> np.ndarray:
    lin = np.clip(np.asarray(lin, dtype=float), 0, 1)
    c = np.where(lin > 0.0031308, 1.055 * lin ** (1 / 2.4) - 0.055, 12.92 * lin)
    return c * 255.0


def rgb_para_lab(rgb) -> np.ndarray:
    """sRGB 0-255 (D65) para CIELAB."""
    xyz = _M_SRGB_XYZ @ srgb_para_linear(rgb) / _BRANCO_D65
    d = 6 / 29
    f = np.where(xyz > d**3, np.cbrt(xyz), xyz / (3 * d**2) + 4 / 29)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def angulo_de_matiz(lab) -> float:
    """Ângulo de matiz h_ab em graus: ~90° é amarelo, ~40° é vermelho-alaranjado."""
    return float(np.degrees(np.arctan2(lab[2], lab[1])) % 360)


def delta_e76(lab1, lab2) -> float:
    """Diferença de cor CIE76 (distância euclidiana no Lab)."""
    return float(np.linalg.norm(np.asarray(lab1, float) - np.asarray(lab2, float)))
