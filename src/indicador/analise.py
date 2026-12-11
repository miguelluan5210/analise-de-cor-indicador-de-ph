"""Mede a cor de cada foto e monta a tabela de resultados."""

from pathlib import Path

import cv2
import pandas as pd

from .config import PADRAO, Parametros
from .cor import angulo_de_matiz, cor_mediana, delta_e00, rgb_para_lab
from .iluminacao import corrigir, ganhos_do_fundo, mascara_fundo
from .segmentacao import segmentar


def carregar_rgb(caminho: Path):
    img = cv2.imread(str(caminho))
    if img is None:
        raise FileNotFoundError(caminho)
    return img


def medir_amostras(amostras: pd.DataFrame, pasta_fotos: Path, p: Parametros = PADRAO):
    """Uma linha por amostra e parte (papel/tubo), e as regiões usadas em cada foto.

    A cor bruta (R, G, B, matiz_bruto) é a da foto; a corrigida (cR, cG, cB, L, a, b,
    matiz_graus) passa pela correção de iluminação pelo fundo branco.
    """
    linhas, regioes = [], {}
    for _, a in amostras.iterrows():
        img_bgr = carregar_rgb(pasta_fotos / a.arquivo)
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        partes = segmentar(img_bgr, p)
        fundo = mascara_fundo(img_rgb, partes)
        ganhos = ganhos_do_fundo(img_rgb, fundo)
        regioes[a.amostra] = (img_rgb, partes, fundo)
        for parte, reg in partes.items():
            bruto = cor_mediana(img_rgb, reg.mascara)
            corr = corrigir(bruto, ganhos)
            lab_b, lab_c = rgb_para_lab(bruto), rgb_para_lab(corr)
            linhas.append(
                {
                    "amostra": a.amostra,
                    "ph_aproximado": a.ph_aproximado,
                    "parte": parte,
                    "R": bruto[0],
                    "G": bruto[1],
                    "B": bruto[2],
                    "matiz_bruto": angulo_de_matiz(lab_b),
                    "cR": corr[0],
                    "cG": corr[1],
                    "cB": corr[2],
                    "L": lab_c[0],
                    "a": lab_c[1],
                    "b": lab_c[2],
                    "matiz_graus": angulo_de_matiz(lab_c),
                    "pixels": int(reg.mascara.sum()),
                    "pixels_fundo": int(fundo.sum()),
                }
            )
    df = pd.DataFrame(linhas)
    for _, g in df.groupby("parte"):
        ref = g.sort_values("ph_aproximado").iloc[0][["L", "a", "b"]].to_numpy(float)
        df.loc[g.index, "delta_e00_vs_acido"] = [
            delta_e00(r, ref) for r in g[["L", "a", "b"]].to_numpy(float)
        ]
    return df, regioes
