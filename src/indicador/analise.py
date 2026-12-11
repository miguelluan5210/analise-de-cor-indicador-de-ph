"""Mede a cor de cada foto e monta a tabela de resultados."""

from pathlib import Path

import cv2
import pandas as pd

from .config import PADRAO, Parametros
from .cor import angulo_de_matiz, cor_mediana, delta_e76, rgb_para_lab
from .segmentacao import segmentar


def carregar_rgb(caminho: Path):
    img = cv2.imread(str(caminho))
    if img is None:
        raise FileNotFoundError(caminho)
    return img


def medir_amostras(amostras: pd.DataFrame, pasta_fotos: Path, p: Parametros = PADRAO):
    """Uma linha por amostra e parte (papel/tubo), e as regiões usadas em cada foto."""
    linhas, regioes = [], {}
    for _, a in amostras.iterrows():
        img_bgr = carregar_rgb(pasta_fotos / a.arquivo)
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        partes = segmentar(img_bgr, p)
        regioes[a.amostra] = (img_rgb, partes)
        for parte, reg in partes.items():
            rgb = cor_mediana(img_rgb, reg.mascara)
            lab = rgb_para_lab(rgb)
            linhas.append(
                {
                    "amostra": a.amostra,
                    "ph_aproximado": a.ph_aproximado,
                    "parte": parte,
                    "R": rgb[0],
                    "G": rgb[1],
                    "B": rgb[2],
                    "L": lab[0],
                    "a": lab[1],
                    "b": lab[2],
                    "matiz_graus": angulo_de_matiz(lab),
                    "pixels": int(reg.mascara.sum()),
                }
            )
    df = pd.DataFrame(linhas)
    for _, g in df.groupby("parte"):
        ref = g.sort_values("ph_aproximado").iloc[0][["L", "a", "b"]].to_numpy(float)
        df.loc[g.index, "delta_e_vs_acido"] = [delta_e76(r, ref) for r in g[["L", "a", "b"]].to_numpy(float)]
    return df, regioes
