"""Estimativa aproximada do pH de uma foto nova pela curva de referência.

A curva vem das fotos do trabalho (resultados/cores.csv). A cúrcuma fica amarela
do ácido até o neutro, então nessa faixa a cor não diferencia o pH: a estimativa
só dá um número na zona de viragem, entre o último ponto amarelo e o ponto mais
vermelho. Pontos depois do mais vermelho (o leite de magnésia) ficam fora, porque
a cor volta a subir e a curva deixaria de ter um pH único pra cada cor.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

TOLERANCIA_PLATO = 5.0  # graus: pontos até 5° abaixo do mais amarelo contam como "amarelo"
MARGEM_RUIDO = 3.0  # graus: variação vista entre fotos amarelas; abaixo disso já é viragem


@dataclass
class Curva:
    ph: np.ndarray
    matiz: np.ndarray
    ph_fim_plato: float
    matiz_fim_plato: float  # limite do amarelo: acima disso não dá pra separar ácido de neutro
    ph_mais_vermelho: float
    matiz_mais_vermelho: float


@dataclass
class Estimativa:
    ph: float | None
    faixa: str
    zona: str  # "amarelo", "viragem" ou "vermelho"


def _br(x: float) -> str:
    return f"{x:g}".replace(".", ",")


def curva_de_referencia(cores: pd.DataFrame, parte: str = "papel") -> Curva:
    g = cores[cores.parte == parte].sort_values("ph_aproximado")
    ph, matiz = g.ph_aproximado.to_numpy(float), g.matiz_graus.to_numpy(float)
    i_min = int(np.argmin(matiz))
    ph, matiz = ph[: i_min + 1], matiz[: i_min + 1]
    plato = np.flatnonzero(matiz >= matiz.max() - TOLERANCIA_PLATO)
    i_fim = int(plato.max())
    # tudo até o último ponto amarelo conta como platô, inclusive oscilações no meio dele
    limite_amarelo = float(matiz[: i_fim + 1].min()) - MARGEM_RUIDO
    return Curva(ph, matiz, ph[i_fim], limite_amarelo, ph[-1], matiz[-1])


def estimar_ph(matiz: float, curva: Curva) -> Estimativa:
    if matiz >= curva.matiz_fim_plato:
        return Estimativa(None, f"pH até ~{_br(curva.ph_fim_plato)} (amarelo: ácido ou neutro)", "amarelo")
    if matiz <= curva.matiz_mais_vermelho:
        return Estimativa(
            None, f"pH ~{_br(curva.ph_mais_vermelho)} ou mais (vermelho-alaranjado)", "vermelho"
        )
    i = int(np.flatnonzero(curva.ph == curva.ph_fim_plato).max())
    trecho_ph = curva.ph[i:]
    trecho_matiz = np.r_[curva.matiz_fim_plato, curva.matiz[i + 1 :]]
    # np.interp precisa de x crescente; o matiz cai com o pH, então inverte
    ph = float(np.interp(matiz, trecho_matiz[::-1], trecho_ph[::-1]))
    return Estimativa(ph, f"pH ≈ {ph:.1f} (zona de viragem)".replace(".", ","), "viragem")
