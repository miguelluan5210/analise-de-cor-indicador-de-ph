"""Interface: tire ou envie uma foto do indicador e veja a cor e o pH aproximado.

Rodar: streamlit run app.py
"""

from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import streamlit as st

from indicador import graficos
from indicador.cor import angulo_de_matiz, cor_mediana, rgb_para_lab
from indicador.estimativa import curva_de_referencia, estimar_ph
from indicador.iluminacao import corrigir, ganhos_do_fundo, mascara_fundo
from indicador.segmentacao import regioes_da_foto

RAIZ = Path(__file__).parent
LADO_MAX = 700  # px: as fotos de referência têm esse tamanho, e os parâmetros foram ajustados pra ele
CAIXA = {"papel": (220, 40, 40), "tubo": (17, 60, 234), "amostra": (220, 40, 40)}


@st.cache_data
def referencia() -> pd.DataFrame:
    return pd.read_csv(RAIZ / "resultados" / "cores.csv")


def ler_foto(arquivo) -> np.ndarray:
    dados = np.frombuffer(arquivo.getvalue(), np.uint8)
    img = cv2.imdecode(dados, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("não consegui abrir a imagem (use JPG ou PNG)")
    escala = LADO_MAX / max(img.shape[:2])
    if escala < 1:
        img = cv2.resize(img, None, fx=escala, fy=escala, interpolation=cv2.INTER_AREA)
    return img


def analisar(img_bgr: np.ndarray):
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    regioes = regioes_da_foto(img_bgr)
    fundo = mascara_fundo(img_rgb, regioes)
    try:
        ganhos = ganhos_do_fundo(img_rgb, fundo)
        corrigida = True
    except ValueError:
        ganhos, corrigida = np.ones(3), False
    resultados = {}
    for nome, reg in regioes.items():
        cor = corrigir(cor_mediana(img_rgb, reg.mascara), ganhos)
        matiz = angulo_de_matiz(rgb_para_lab(cor))
        parte_ref = "tubo" if nome == "tubo" else "papel"
        est = estimar_ph(matiz, curva_de_referencia(referencia(), parte_ref))
        resultados[nome] = (cor, matiz, est)
    marcada = img_rgb.copy()
    for nome, reg in regioes.items():
        x, y, w, h = reg.caixa
        cv2.rectangle(marcada, (x, y), (x + w, y + h), CAIXA[nome], 3)
    return marcada, resultados, corrigida


st.set_page_config(page_title="Indicador de pH · cúrcuma", page_icon="🧪", layout="centered")
st.title("Indicador de pH de cúrcuma")
st.caption(
    "Tire ou envie uma foto do papel indicador (e, se quiser, do tubo ao lado) sobre um fundo branco. "
    "O app mede a cor e mostra onde ela cai na curva feita com as fotos do trabalho."
)

origem = st.radio("Foto", ["Enviar arquivo", "Usar a câmera"], horizontal=True, label_visibility="collapsed")
if origem == "Usar a câmera":
    arquivo = st.camera_input("Aponte pro indicador, com papel branco atrás")
else:
    arquivo = st.file_uploader(
        "Foto do indicador (no celular dá pra tirar na hora)", type=["jpg", "jpeg", "png", "webp"]
    )

with st.expander("Como tirar uma boa foto"):
    st.markdown(
        "- Papel branco atrás do indicador, ocupando boa parte da foto.\n"
        "- Luz uniforme, sem sombra forte nem reflexo em cima do papel.\n"
        "- Papel indicador à esquerda e tubo à direita, se fotografar os dois.\n"
        "- Sem outros objetos coloridos no quadro."
    )

if arquivo is None:
    st.stop()

try:
    marcada, resultados, corrigida = analisar(ler_foto(arquivo))
except ValueError as erro:
    st.error(f"{erro}. Tente outra foto seguindo as dicas acima.")
    st.stop()

st.image(marcada, caption="Regiões medidas", width="stretch")
if not corrigida:
    st.warning("Não achei fundo branco suficiente pra corrigir a luz. A cor foi medida sem correção.")

colunas = st.columns(len(resultados))
for col, (nome, (cor, matiz, est)) in zip(colunas, resultados.items(), strict=True):
    r, g, b = (int(round(v)) for v in np.clip(cor, 0, 255))
    with col:
        st.markdown(
            f"<div style='height:56px;border-radius:10px;background:rgb({r},{g},{b});"
            f"border:1px solid #ccd'></div>",
            unsafe_allow_html=True,
        )
        st.metric(nome.capitalize(), est.faixa.split(" (")[0])
        st.caption(f"matiz {matiz:.0f}° · {est.faixa.split(' (')[1].rstrip(')')}")

pontos = {nome: (matiz, est.ph, cor) for nome, (cor, matiz, est) in resultados.items()}
st.pyplot(graficos.curva_com_amostra(referencia(), pontos))

st.info(
    "Estimativa aproximada. A curva de referência tem 6 fotos com pH medido por fita, e a cúrcuma fica "
    "amarela do ácido ao neutro, então abaixo de ~7 ela não diferencia o pH. O número só aparece na zona "
    "de viragem (~7 a 9,5). Câmera e luz diferentes mudam a cor medida."
)
