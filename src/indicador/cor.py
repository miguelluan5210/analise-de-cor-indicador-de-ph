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


def delta_e00(lab1, lab2, kl: float = 1, kc: float = 1, kh: float = 1) -> float:
    """Diferença de cor CIEDE2000 (Sharma, Wu e Dalal, 2005)."""
    l1, a1, b1 = (float(v) for v in lab1)
    l2, a2, b2 = (float(v) for v in lab2)
    c1, c2 = np.hypot(a1, b1), np.hypot(a2, b2)
    cm = (c1 + c2) / 2
    g = 0.5 * (1 - np.sqrt(cm**7 / (cm**7 + 25**7)))
    a1p, a2p = (1 + g) * a1, (1 + g) * a2
    c1p, c2p = np.hypot(a1p, b1), np.hypot(a2p, b2)
    h1p = np.degrees(np.arctan2(b1, a1p)) % 360 if c1p else 0.0
    h2p = np.degrees(np.arctan2(b2, a2p)) % 360 if c2p else 0.0

    dl, dc = l2 - l1, c2p - c1p
    if c1p * c2p == 0:
        dhp = 0.0
    elif abs(h2p - h1p) <= 180:
        dhp = h2p - h1p
    else:
        dhp = h2p - h1p - 360 if h2p > h1p else h2p - h1p + 360
    dh = 2 * np.sqrt(c1p * c2p) * np.sin(np.radians(dhp / 2))

    lm, cmp_ = (l1 + l2) / 2, (c1p + c2p) / 2
    if c1p * c2p == 0:
        hm = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hm = (h1p + h2p) / 2
    else:
        hm = (h1p + h2p + 360) / 2 if h1p + h2p < 360 else (h1p + h2p - 360) / 2
    t = (
        1
        - 0.17 * np.cos(np.radians(hm - 30))
        + 0.24 * np.cos(np.radians(2 * hm))
        + 0.32 * np.cos(np.radians(3 * hm + 6))
        - 0.20 * np.cos(np.radians(4 * hm - 63))
    )
    sl = 1 + 0.015 * (lm - 50) ** 2 / np.sqrt(20 + (lm - 50) ** 2)
    sc = 1 + 0.045 * cmp_
    sh = 1 + 0.015 * cmp_ * t
    rt = (
        -2 * np.sqrt(cmp_**7 / (cmp_**7 + 25**7)) * np.sin(np.radians(60 * np.exp(-(((hm - 275) / 25) ** 2))))
    )
    return float(
        np.sqrt(
            (dl / (kl * sl)) ** 2
            + (dc / (kc * sc)) ** 2
            + (dh / (kh * sh)) ** 2
            + rt * (dc / (kc * sc)) * (dh / (kh * sh))
        )
    )
