"""Mede a cor do papel indicador e do extrato de cúrcuma em cada foto e relaciona com o pH.

Uso: python analise.py
Gera resultados/cores.csv e as figuras em resultados/figuras/.
"""
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.cor import angulo_de_matiz, cor_mediana, delta_e, rgb_para_lab, segmentar

RAIZ = Path(__file__).parent
FOTOS = RAIZ / "data" / "fotos"
SAIDA = RAIZ / "resultados"
FIG = SAIDA / "figuras"


def medir(amostras):
    linhas, conferencia = [], []
    for _, a in amostras.iterrows():
        img = cv2.imread(str(FOTOS / a.arquivo))
        mascaras, caixas = segmentar(img)
        vis = img.copy()
        for (parte, mascara), (x, y, w, h, _), cor in zip(mascaras.items(), caixas, [(40, 40, 220), (234, 60, 17)]):
            rgb = cor_mediana(img, mascara)
            lab = rgb_para_lab(rgb)
            linhas.append({"amostra": a.amostra, "ph_aproximado": a.ph_aproximado, "parte": parte,
                           "R": rgb[0], "G": rgb[1], "B": rgb[2],
                           "L": lab[0], "a": lab[1], "b": lab[2],
                           "matiz_graus": angulo_de_matiz(lab), "pixels": int(mascara.sum())})
            cv2.rectangle(vis, (x, y), (x + w, y + h), cor, 4)
        conferencia.append((a.amostra, cv2.cvtColor(vis, cv2.COLOR_BGR2RGB)))
    df = pd.DataFrame(linhas)
    # diferença de cor em relação à amostra mais ácida (referência amarela)
    for parte, g in df.groupby("parte"):
        ref = g.sort_values("ph_aproximado").iloc[0][["L", "a", "b"]].to_numpy(float)
        df.loc[g.index, "delta_e_vs_acido"] = [delta_e(r, ref) for r in g[["L", "a", "b"]].to_numpy(float)]
    return df, conferencia


def figura_conferencia(conferencia):
    fig, eixos = plt.subplots(1, len(conferencia), figsize=(2.4 * len(conferencia), 3.4))
    for ax, (nome, img) in zip(eixos, conferencia):
        ax.imshow(img); ax.set_title(nome, fontsize=9); ax.axis("off")
    fig.suptitle("Regiões medidas: papel (vermelho) e tubo (azul)", fontsize=11)
    fig.tight_layout(); fig.savefig(FIG / "01_regioes_medidas.png", dpi=150); plt.close(fig)


def figura_matiz(df):
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for parte, marcador in [("tubo", "o"), ("papel", "s")]:
        g = df[df.parte == parte].sort_values("ph_aproximado")
        cores = g[["R", "G", "B"]].to_numpy() / 255
        ax.plot(g.ph_aproximado, g.matiz_graus, color="#9AA3B5", lw=1, zorder=1)
        ax.scatter(g.ph_aproximado, g.matiz_graus, c=cores, s=150, marker=marcador,
                   edgecolors="#0F1B3D", linewidths=0.8, zorder=2, label=parte)
    ax.axvspan(7.5, 9.0, color="#F59A2E", alpha=0.12, label="faixa de viragem (literatura)")
    ax.set_xlabel("pH aproximado"); ax.set_ylabel("ângulo de matiz h_ab (graus)")
    ax.set_title("A cor sai do amarelo pro vermelho-alaranjado acima do neutro")
    ax.legend(frameon=False, fontsize=9); ax.grid(alpha=0.25)
    fig.tight_layout(); fig.savefig(FIG / "02_matiz_vs_ph.png", dpi=150); plt.close(fig)


def figura_paleta(df):
    g = df.pivot_table(index=["ph_aproximado", "amostra"], columns="parte", values=["R", "G", "B"]).sort_index()
    fig, ax = plt.subplots(figsize=(8, 2.6))
    for i, ((ph, nome), linha) in enumerate(g.iterrows()):
        for j, parte in enumerate(["papel", "tubo"]):
            cor = [linha[(c, parte)] / 255 for c in "RGB"]
            ax.add_patch(plt.Rectangle((i, 1 - j), 0.92, 0.92, color=cor))
        ax.text(i + 0.46, -0.15, f"{nome}\npH {ph:g}", ha="center", va="top", fontsize=8)
    ax.text(-0.1, 1.46, "papel", ha="right", va="center", fontsize=9)
    ax.text(-0.1, 0.46, "tubo", ha="right", va="center", fontsize=9)
    ax.set_xlim(-0.8, len(g)); ax.set_ylim(-0.9, 2); ax.axis("off")
    ax.set_title("Cor mediana medida em cada teste", fontsize=11)
    fig.tight_layout(); fig.savefig(FIG / "03_paleta.png", dpi=150); plt.close(fig)


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    amostras = pd.read_csv(RAIZ / "data" / "amostras.csv")
    df, conferencia = medir(amostras)
    df.round(2).to_csv(SAIDA / "cores.csv", index=False)
    figura_conferencia(conferencia)
    figura_matiz(df)
    figura_paleta(df)
    print(df[["amostra", "ph_aproximado", "parte", "matiz_graus", "delta_e_vs_acido"]].round(1).to_string(index=False))


if __name__ == "__main__":
    main()
