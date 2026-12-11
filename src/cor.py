"""Funções pra medir a cor do papel indicador e do extrato nas fotos dos testes."""
import cv2
import numpy as np


def segmentar(img_bgr, sat_min=110, val_min=90, kernel=7):
    """Separa o papel (à esquerda) e o tubo (à direita) pelos pixels saturados.

    O fundo das fotos é papel branco e cinza, então tudo que tem cor forte é o
    indicador. Fico com as duas maiores regiões e ordeno pela posição em x.
    """
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    mascara = ((hsv[..., 1] > sat_min) & (hsv[..., 2] > val_min)).astype(np.uint8)
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_OPEN, np.ones((kernel, kernel), np.uint8))
    n, rotulos, stats, _ = cv2.connectedComponentsWithStats(mascara)
    if n < 3:
        raise ValueError("não achei duas regiões coloridas na foto")
    maiores = sorted(range(1, n), key=lambda i: stats[i, cv2.CC_STAT_AREA], reverse=True)[:2]
    papel, tubo = sorted(maiores, key=lambda i: stats[i, cv2.CC_STAT_LEFT])
    return {"papel": rotulos == papel, "tubo": rotulos == tubo}, stats[[papel, tubo]]


def cor_mediana(img_bgr, mascara):
    """Cor mediana (RGB 0-255) dos pixels da região. A mediana ignora reflexo e sombra."""
    rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)[mascara]
    return np.median(rgb, axis=0)


def rgb_para_lab(rgb):
    """RGB 0-255 (sRGB, D65) para CIELAB."""
    c = np.asarray(rgb, dtype=float) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124564, 0.3575761, 0.1804375],
                  [0.2126729, 0.7151522, 0.0721750],
                  [0.0193339, 0.1191920, 0.9503041]])
    xyz = m @ c / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def angulo_de_matiz(lab):
    """Ângulo de matiz h_ab em graus: ~90° é amarelo, ~40° é vermelho-alaranjado."""
    return float(np.degrees(np.arctan2(lab[2], lab[1])) % 360)


def delta_e(lab1, lab2):
    """Diferença de cor CIE76 (distância euclidiana no Lab)."""
    return float(np.linalg.norm(np.asarray(lab1) - np.asarray(lab2)))
