"""Parâmetros da análise num lugar só, em vez de números soltos no código."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Parametros:
    # segmentação: pixels com cor forte são o indicador (o fundo é branco e cinza)
    saturacao_min: int = 110  # 0 a 255, canal S do HSV
    brilho_min: int = 90  # 0 a 255, canal V do HSV
    kernel_abertura: int = 7  # px, tira ruído pequeno da máscara


PADRAO = Parametros()
