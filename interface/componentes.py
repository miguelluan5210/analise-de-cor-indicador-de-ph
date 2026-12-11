"""Peças da interface: câmera, escala de pH e blocos de texto.

Aqui só tem apresentação. Toda a medição vem de indicador.foto, sem mudança.
"""

from html import escape
from pathlib import Path

import numpy as np
import streamlit as st
import streamlit.components.v1 as components

PASTA = Path(__file__).parent
_camera = components.declare_component("camera", path=str(PASTA / "camera"))

ICONES = {
    "gota": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2.7s-6 6.6-6 11.1a6 6 0 0 0 12 0C18 9.3 12 2.7 12 2.7Z"/></svg>',
    "papel": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="7" y="2" width="10" height="20" rx="2"/><path d="M7 15h10"/></svg>',
    "luz": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
    "camera": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 4h-5L7.5 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3.5l-2-3Z"/><circle cx="12" cy="13" r="3.5"/></svg>',
    "info": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/></svg>',
    "alerta": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/><path d="M12 9v4M12 17h.01"/></svg>',
    "erro": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v6M12 16.5h.01"/></svg>',
}

# Como cada zona da estimativa aparece pra quem não é da química.
# As zonas e os limites são os de indicador.estimativa; aqui só muda o texto.
ZONAS = {
    "amarelo": {
        "classe": "Ácido ou neutro",
        "cor": "#E2A93A",
        "fundo": "#FFF4DD",
        "frase": "A cúrcuma fica amarela de pH 0 até ~7. Nessa faixa a cor não muda, então a leitura mostra só que o pH está até 7.",
    },
    "viragem": {
        "classe": "Levemente alcalino",
        "cor": "#D9792B",
        "fundo": "#FFEEDF",
        "frase": "A cor está na zona de viragem da cúrcuma, onde ela passa do amarelo pro vermelho. É a faixa em que dá pra estimar um número.",
    },
    "vermelho": {
        "classe": "Alcalino",
        "cor": "#B4432A",
        "fundo": "#FBE7E2",
        "frase": "A cor está tão ou mais vermelha que a amostra mais alcalina da referência. O pH está em ~9,5 ou acima.",
    },
}


def estilo():
    css = (PASTA / "estilo.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def camera(chave: str):
    """Câmera ao vivo com revisão. Devolve {imagem, origem, id} quando a pessoa confirma a foto."""
    return _camera(key=chave, default=None)


def html(conteudo: str):
    st.markdown(conteudo, unsafe_allow_html=True)


def marca(direita: str = ""):
    html(
        f'<div class="marca"><span class="gota">{ICONES["gota"]}</span>Leitura de pH'
        f"<small>{escape(direita)}</small></div>"
    )


def nota(texto: str, tipo: str = "info"):
    icone = {"info": ICONES["info"], "alerta": ICONES["alerta"], "erro": ICONES["erro"]}[tipo]
    html(f'<div class="nota {tipo}">{icone}<div>{texto}</div></div>')


def _br(x: float, casas: int = 1) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


def valor_ph(est) -> tuple[str, str]:
    """Texto grande do resultado e o complemento, a partir da estimativa existente."""
    if est.zona == "amarelo":
        return "≤ 7", "pH até ~7"
    if est.zona == "vermelho":
        return "≥ 9,5", "pH ~9,5 ou mais"
    return _br(est.ph), "pH estimado"


def escala(est) -> str:
    """Escala 0-14 com um marcador (valor) ou uma faixa destacada (quando só dá a faixa)."""
    if est.zona == "viragem":
        pos = np.clip(est.ph / 14 * 100, 0, 100)
        destaque = f'<div class="marcador" style="left:{pos:.2f}%"></div>'
    elif est.zona == "amarelo":
        destaque = '<div class="faixa" style="left:0;width:50%"></div>'
    else:
        destaque = f'<div class="faixa" style="left:{9.5 / 14 * 100:.2f}%;right:0"></div>'
    numeros = "".join(f"<span>{n}</span>" for n in range(0, 15, 2))
    return (
        '<div class="escala" role="img" aria-label="Escala de pH de 0 a 14">'
        f'<div class="trilho">{destaque}</div>'
        f'<div class="numeros">{numeros}</div>'
        '<div class="regioes"><span>Ácido</span><span>Neutro</span><span>Alcalino</span></div></div>'
    )


def cor_css(rgb) -> str:
    r, g, b = (int(round(v)) for v in np.clip(rgb, 0, 255))
    return f"rgb({r},{g},{b})"


def cartao_resultado(leitura, rotulo: str) -> str:
    est = leitura.estimativa
    z = ZONAS[est.zona]
    grande, complemento = valor_ph(est)
    return (
        '<div class="resultado">'
        f'<div class="rotulo">{escape(rotulo)}</div>'
        f'<div class="valor"><b>{grande}</b><small>{complemento}</small></div>'
        f'<span class="classe" style="background:{z["fundo"]};color:{z["cor"]}">'
        f'<i style="background:{z["cor"]}"></i>{z["classe"]}</span>'
        f"{escala(est)}"
        f'<p class="frase">{z["frase"]}</p>'
        "</div>"
    )


def lista_dados(itens: list[tuple[str, str]]) -> str:
    linhas = "".join(f"<li><span>{escape(k)}</span><span>{v}</span></li>" for k, v in itens)
    return f'<ul class="dados">{linhas}</ul>'


def amostra_cor(leitura, prefixo: str = "") -> str:
    antes = f"<b>{escape(prefixo)}</b>" if prefixo else ""
    return (
        f'<span class="amostra-cor">{antes}<i style="background:{cor_css(leitura.cor_rgb)}"></i>'
        f"matiz {leitura.matiz:.0f}°</span>"
    )
