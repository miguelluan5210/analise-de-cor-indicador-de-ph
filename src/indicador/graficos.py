"""Figuras da análise."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

FAIXA_VIRAGEM = (7.5, 9.0)  # Bernabé-Pineda et al. (2004); García-Elizalde (2021)
CORES_CAIXA = {"papel": "#DC2828", "tubo": "#113CEA"}


def regioes_medidas(regioes: dict, arquivo: Path):
    fig, eixos = plt.subplots(1, len(regioes), figsize=(2.4 * len(regioes), 3.4))
    for ax, (nome, (img, partes, fundo)) in zip(eixos, regioes.items(), strict=True):
        ax.imshow(img)
        ax.imshow(np.ma.masked_where(~fundo, fundo), cmap="Greens", alpha=0.35, vmin=0, vmax=1)
        for parte, reg in partes.items():
            x, y, w, h = reg.caixa
            ax.add_patch(plt.Rectangle((x, y), w, h, fill=False, lw=2, ec=CORES_CAIXA[parte]))
        ax.set_title(nome, fontsize=9)
        ax.axis("off")
    fig.suptitle(
        "Regiões medidas: papel (vermelho), tubo (azul) e fundo usado na correção (verde)", fontsize=11
    )
    fig.tight_layout()
    fig.savefig(arquivo, dpi=150)
    plt.close(fig)


def matiz_vs_ph(df: pd.DataFrame, arquivo: Path, coluna: str = "matiz_graus", prefixo: str = ""):
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for parte, marcador in [("tubo", "o"), ("papel", "s")]:
        g = df[df.parte == parte].sort_values("ph_aproximado")
        cores = g[[f"{prefixo}R", f"{prefixo}G", f"{prefixo}B"]].to_numpy().clip(0, 255) / 255
        ax.plot(g.ph_aproximado, g[coluna], color="#9AA3B5", lw=1, zorder=1)
        ax.scatter(
            g.ph_aproximado,
            g[coluna],
            c=cores,
            s=150,
            marker=marcador,
            edgecolors="#0F1B3D",
            linewidths=0.8,
            zorder=2,
            label=parte,
        )
    ax.axvspan(*FAIXA_VIRAGEM, color="#F59A2E", alpha=0.12, label="faixa de viragem (literatura)")
    ax.set_xlabel("pH aproximado")
    ax.set_ylabel("ângulo de matiz h_ab (graus)")
    ax.set_title("A cor sai do amarelo pro vermelho-alaranjado acima do neutro")
    ax.legend(frameon=False, fontsize=9)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(arquivo, dpi=150)
    plt.close(fig)


def paleta(df: pd.DataFrame, arquivo: Path, prefixo: str = ""):
    cols = [f"{prefixo}{c}" for c in "RGB"]
    g = df.pivot_table(index=["ph_aproximado", "amostra"], columns="parte", values=cols).sort_index()
    fig, ax = plt.subplots(figsize=(8, 2.6))
    for i, ((ph, nome), linha) in enumerate(g.iterrows()):
        for j, parte in enumerate(["papel", "tubo"]):
            cor = [min(max(linha[(c, parte)], 0), 255) / 255 for c in cols]
            ax.add_patch(plt.Rectangle((i, 1 - j), 0.92, 0.92, color=cor))
        ax.text(i + 0.46, -0.15, f"{nome}\npH {ph:g}", ha="center", va="top", fontsize=8)
    ax.text(-0.1, 1.46, "papel", ha="right", va="center", fontsize=9)
    ax.text(-0.1, 0.46, "tubo", ha="right", va="center", fontsize=9)
    ax.set_xlim(-0.8, len(g))
    ax.set_ylim(-0.9, 2)
    ax.axis("off")
    ax.set_title("Cor mediana medida em cada teste", fontsize=11)
    fig.tight_layout()
    fig.savefig(arquivo, dpi=150)
    plt.close(fig)


def curva_com_amostra(cores: pd.DataFrame, pontos: dict[str, tuple[float, float, tuple]], estimativa_ph=None):
    """Curva de referência (papel e tubo) com a foto nova marcada.

    pontos: {parte: (matiz, ph_estimado_ou_None, cor_rgb_0_255)}. Devolve a figura.
    """
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for parte, marcador in [("tubo", "o"), ("papel", "s")]:
        g = cores[cores.parte == parte].sort_values("ph_aproximado")
        ax.plot(g.ph_aproximado, g.matiz_graus, color="#9AA3B5", lw=1, zorder=1)
        ax.scatter(
            g.ph_aproximado,
            g.matiz_graus,
            c=g[["cR", "cG", "cB"]].to_numpy().clip(0, 255) / 255,
            s=90,
            marker=marcador,
            edgecolors="#0F1B3D",
            linewidths=0.6,
            zorder=2,
            alpha=0.55,
            label=f"referência: {parte}",
        )
    ax.axvspan(*FAIXA_VIRAGEM, color="#F59A2E", alpha=0.12, label="faixa de viragem (literatura)")
    for parte, (matiz, ph, rgb) in pontos.items():
        cor = np.clip(np.asarray(rgb, float), 0, 255) / 255
        ax.axhline(matiz, color=cor, lw=1.5, ls="--", zorder=3)
        if ph is not None:
            ax.scatter(
                [ph],
                [matiz],
                s=320,
                marker="*",
                color=cor,
                edgecolors="#0F1B3D",
                linewidths=1.2,
                zorder=4,
                label=f"sua foto ({parte}): pH ≈ {ph:.1f}".replace(".", ","),
            )
        else:
            ax.text(
                ax.get_xlim()[0] + 0.1, matiz + 1.5, f"sua foto ({parte}): {matiz:.0f}°", fontsize=9, zorder=4
            )
    ax.set_xlabel("pH aproximado")
    ax.set_ylabel("ângulo de matiz h_ab (graus)")
    ax.set_title("Onde a cor da sua foto cai na curva de referência")
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    return fig
