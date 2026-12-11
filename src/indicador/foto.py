"""Análise de uma foto avulsa: a mesma medição do app, separada da interface.

Não muda nenhuma regra: segmentação, correção de iluminação, CIELAB e
estimativa são as funções do pacote, chamadas na mesma ordem de antes.
"""

from dataclasses import dataclass

import cv2
import numpy as np
import pandas as pd

from .cor import angulo_de_matiz, cor_mediana, rgb_para_lab
from .estimativa import Estimativa, curva_de_referencia, estimar_ph
from .iluminacao import corrigir, ganhos_do_fundo, mascara_fundo
from .segmentacao import Regiao, regioes_da_foto

LADO_MAX = 700  # px: as fotos de referência têm esse tamanho, e os parâmetros foram ajustados pra ele


@dataclass
class Leitura:
    parte: str  # "papel", "tubo" ou "amostra"
    cor_rgb: np.ndarray
    matiz: float
    estimativa: Estimativa
    pixels: int


@dataclass
class ResultadoFoto:
    imagem_rgb: np.ndarray
    regioes: dict[str, Regiao]
    leituras: dict[str, Leitura]
    luz_corrigida: bool
    pixels_fundo: int


def decodificar(dados: bytes) -> np.ndarray:
    """Bytes de JPG/PNG/WebP para BGR, reduzido pro tamanho das fotos de referência."""
    img = cv2.imdecode(np.frombuffer(dados, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("não consegui abrir a imagem (use JPG ou PNG)")
    escala = LADO_MAX / max(img.shape[:2])
    if escala < 1:
        img = cv2.resize(img, None, fx=escala, fy=escala, interpolation=cv2.INTER_AREA)
    return img


def analisar_foto(img_bgr: np.ndarray, cores_referencia: pd.DataFrame) -> ResultadoFoto:
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    regioes = regioes_da_foto(img_bgr)
    fundo = mascara_fundo(img_rgb, regioes)
    try:
        ganhos, corrigida = ganhos_do_fundo(img_rgb, fundo), True
    except ValueError:
        ganhos, corrigida = np.ones(3), False
    leituras = {}
    for nome, reg in regioes.items():
        cor = corrigir(cor_mediana(img_rgb, reg.mascara), ganhos)
        matiz = angulo_de_matiz(rgb_para_lab(cor))
        parte_ref = "tubo" if nome == "tubo" else "papel"
        est = estimar_ph(matiz, curva_de_referencia(cores_referencia, parte_ref))
        leituras[nome] = Leitura(nome, cor, matiz, est, int(reg.mascara.sum()))
    return ResultadoFoto(img_rgb, regioes, leituras, corrigida, int(fundo.sum()))
