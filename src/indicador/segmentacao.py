"""Separa o papel indicador e o tubo em cada foto."""

from dataclasses import dataclass

import cv2
import numpy as np

from .config import PADRAO, Parametros


@dataclass
class Regiao:
    nome: str
    mascara: np.ndarray  # bool, mesmo tamanho da foto
    caixa: tuple[int, int, int, int]  # x, y, largura, altura


def mascara_colorida(img_bgr: np.ndarray, p: Parametros = PADRAO) -> np.ndarray:
    """Pixels com saturação e brilho altos, sem ruído pequeno."""
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 1] > p.saturacao_min) & (hsv[..., 2] > p.brilho_min)).astype(np.uint8)
    return cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((p.kernel_abertura,) * 2, np.uint8)).astype(bool)


def segmentar(img_bgr: np.ndarray, p: Parametros = PADRAO) -> dict[str, Regiao]:
    """Papel e tubo: as duas maiores regiões coloridas, o papel à esquerda.

    As fotos do trabalho seguem sempre esse enquadramento. Se a foto não tiver
    duas regiões coloridas, levanta ValueError em vez de medir errado.
    """
    n, rotulos, stats, _ = cv2.connectedComponentsWithStats(mascara_colorida(img_bgr, p).astype(np.uint8))
    if n < 3:
        raise ValueError("a foto precisa ter duas regiões coloridas (papel e tubo)")
    maiores = sorted(range(1, n), key=lambda i: stats[i, cv2.CC_STAT_AREA], reverse=True)[:2]
    esquerda, direita = sorted(maiores, key=lambda i: stats[i, cv2.CC_STAT_LEFT])
    return {
        nome: Regiao(nome, rotulos == i, tuple(int(v) for v in stats[i, :4]))
        for nome, i in (("papel", esquerda), ("tubo", direita))
    }


def regioes_da_foto(img_bgr: np.ndarray, p: Parametros = PADRAO, area_min: int = 1500) -> dict[str, Regiao]:
    """Pra foto avulsa: papel e tubo se houver duas regiões, ou uma "amostra" só.

    Regiões menores que area_min px (respingo, reflexo) são ignoradas.
    """
    n, rotulos, stats, _ = cv2.connectedComponentsWithStats(mascara_colorida(img_bgr, p).astype(np.uint8))
    grandes = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= area_min]
    if not grandes:
        raise ValueError("não achei o indicador na foto: precisa de cor forte sobre fundo claro")
    if len(grandes) == 1:
        i = grandes[0]
        return {"amostra": Regiao("amostra", rotulos == i, tuple(int(v) for v in stats[i, :4]))}
    return segmentar(img_bgr, p)
