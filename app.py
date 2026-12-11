"""Leitura de pH por imagem: aponte a câmera pro indicador de cúrcuma e veja o pH aproximado.

Rodar: streamlit run app.py

Fluxo: início → câmera (prévia, captura e revisão) → análise → resultado.
A medição é a do pacote indicador (indicador.foto.analisar_foto), sem mudança.
"""

import base64
from pathlib import Path

import cv2
import pandas as pd
import streamlit as st

from indicador import graficos
from indicador.foto import analisar_foto, decodificar
from interface import componentes as ui

RAIZ = Path(__file__).parent
CAIXA = {"papel": (220, 40, 40), "tubo": (17, 60, 234), "amostra": (220, 40, 40)}
NOMES = {"papel": "Papel indicador", "tubo": "Tubo", "amostra": "Amostra"}

st.set_page_config(page_title="Leitura de pH · cúrcuma", page_icon="💧", layout="centered")
ui.estilo()


@st.cache_data
def referencia() -> pd.DataFrame:
    return pd.read_csv(RAIZ / "resultados" / "cores.csv")


def ir(etapa: str, **extra):
    st.session_state.etapa = etapa
    st.session_state.update(extra)
    st.rerun()


def nova_medicao():
    st.session_state.captura = st.session_state.get("captura", 0) + 1  # câmera nova, sem foto antiga
    ir("camera", resultado=None, erro=None)


if "etapa" not in st.session_state:
    st.session_state.etapa = "inicio"


# ---------------------------------------------------------------- início
def tela_inicio():
    ui.marca("Indicador de cúrcuma")
    ui.html(
        '<div class="hero"><h1>Meça o pH com a câmera.</h1>'
        "<p>Fotografe o papel indicador de cúrcuma e o app lê a cor e mostra o pH aproximado, "
        "sem depender do olho.</p></div>"
    )
    ui.html(
        '<ul class="passos">'
        f'<li><span class="ic">{ui.ICONES["papel"]}</span><div><b>Molhe o papel na amostra</b>'
        "<span>Use o papel indicador de cúrcuma. Se tiver o tubo, ele pode entrar na foto "
        "ao lado.</span></div></li>"
        f'<li><span class="ic">{ui.ICONES["luz"]}</span><div><b>Fundo branco e luz uniforme</b>'
        "<span>Uma folha branca atrás, sem sombra nem reflexo em cima do papel.</span></div></li>"
        f'<li><span class="ic">{ui.ICONES["camera"]}</span><div><b>Enquadre e fotografe</b>'
        "<span>Papel à esquerda, tubo à direita, nada mais colorido no quadro.</span></div></li>"
        "</ul>"
    )
    if st.button("Iniciar medição", type="primary", width="stretch"):
        nova_medicao()
    ui.html(
        '<p class="aviso-legal">A foto é analisada e descartada: nada fica salvo. '
        "Projeto educacional, sem garantia: não use para decisões de segurança, saúde ou alimentos.</p>"
    )
    with st.expander("Como a leitura funciona"):
        st.markdown(
            "O app separa o papel e o tubo pela cor, corrige a luz usando o fundo branco da foto e "
            "mede a cor no espaço CIELAB. O **ângulo de matiz** (perto de 90° é amarelo, perto de 40° "
            "é vermelho-alaranjado) é comparado com uma curva feita com fotos de amostras de pH "
            "conhecido.\n\n"
            "A cúrcuma fica amarela do ácido ao neutro e vira pro vermelho a partir de ~7,5. Por isso "
            "o número só aparece entre ~7 e 9,5. Fora disso o app mostra a faixa."
        )


# ---------------------------------------------------------------- câmera
def tela_camera():
    ui.marca("Passo 1 de 2 · foto")
    foto = ui.camera(f"camera-{st.session_state.get('captura', 0)}")
    ui.html(
        '<p class="legenda">Encaixe o papel na marcação da esquerda. Depois de capturar, '
        "confira a foto e toque em <b>Analisar foto</b>.</p>"
    )
    if st.button("Voltar", type="tertiary", width="stretch"):
        ir("inicio")
    if foto and foto.get("id") != st.session_state.get("ultima_foto"):
        st.session_state.ultima_foto = foto["id"]
        cabecalho, _, dados = foto["imagem"].partition(",")
        st.session_state.foto_bytes = base64.b64decode(dados) if "base64" in cabecalho else b""
        ir("analise")


# ---------------------------------------------------------------- análise
def tela_analise():
    ui.marca("Passo 2 de 2 · leitura")
    espera = st.empty()
    espera.markdown(
        '<div class="processando"><div class="anel"></div>Lendo a cor da amostra…</div>',
        unsafe_allow_html=True,
    )
    try:
        resultado = analisar_foto(decodificar(st.session_state.foto_bytes), referencia())
    except ValueError as erro:
        ir("erro", erro=str(erro), foto_bytes=None)
    finally:
        st.session_state.foto_bytes = None  # não guarda a foto original na sessão
    ir("resultado", resultado=resultado)


# ---------------------------------------------------------------- resultado
def foto_marcada(r) -> "cv2.typing.MatLike":
    img = r.imagem_rgb.copy()
    espessura = max(2, round(max(img.shape[:2]) / 220))
    for nome, reg in r.regioes.items():
        x, y, w, h = reg.caixa
        cv2.rectangle(img, (x, y), (x + w, y + h), CAIXA[nome], espessura)
    return img


def tela_resultado():
    r = st.session_state.resultado
    ui.marca("Resultado")
    principal = "papel" if "papel" in r.leituras else next(iter(r.leituras))
    lp = r.leituras[principal]

    esquerda, direita = st.columns([1.05, 1], gap="large")
    with esquerda:
        ui.html(ui.cartao_resultado(lp, NOMES[principal]))
        itens = [("Cor medida", ui.amostra_cor(lp))]
        if "tubo" in r.leituras and principal != "tubo":
            lt = r.leituras["tubo"]
            texto_tubo, _ = ui.valor_ph(lt.estimativa)
            itens.append(("Leitura do tubo", ui.amostra_cor(lt, f"pH {texto_tubo}")))
        itens.append(
            (
                "Correção de luz",
                '<span class="ok">aplicada</span>'
                if r.luz_corrigida
                else '<span class="atencao">sem fundo branco</span>',
            )
        )
        ui.html(ui.lista_dados(itens))

        if not r.luz_corrigida:
            ui.nota(
                "Não achei fundo branco em volta do indicador, então a cor foi medida sem correção de luz. "
                "Uma foto com folha branca atrás deixa a leitura mais confiável.",
                "alerta",
            )
        if "tubo" in r.leituras and principal == "papel":
            zp, zt = lp.estimativa.zona, r.leituras["tubo"].estimativa.zona
            if zp != zt:
                ui.nota(
                    "O papel e o tubo caíram em faixas diferentes. "
                    "Vale repetir a foto com luz mais uniforme.",
                    "alerta",
                )

        if st.button("Nova medição", type="primary", width="stretch"):
            nova_medicao()

    with direita:
        st.image(foto_marcada(r), width="stretch")
        ui.html('<p class="legenda">Regiões medidas: papel em vermelho, tubo em azul.</p>')

    with st.expander("Ver na curva de referência"):
        pontos = {n: (lt.matiz, lt.estimativa.ph, lt.cor_rgb) for n, lt in r.leituras.items()}
        st.pyplot(graficos.curva_com_amostra(referencia(), pontos))
        st.caption(
            "Curva feita com 6 fotos de amostras com pH medido por fita. A estrela é a sua foto; "
            "a linha tracejada é o matiz medido."
        )
    ui.nota(
        "Leitura aproximada, pra triagem: a referência tem 6 amostras e a câmera e a luz mudam a cor medida. "
        "Pra um valor de laboratório, use fita ou pHmetro. Projeto educacional, sem garantia: não use pra "
        "decisões de segurança, saúde ou alimentos.",
        "info",
    )
    ui.html('<p class="aviso-legal">A foto foi analisada e descartada: nada fica salvo.</p>')


# ---------------------------------------------------------------- erro
def tela_erro():
    ui.marca("Leitura")
    motivo = st.session_state.get("erro") or "não foi possível ler a foto"
    ui.html(
        f'<div class="falha"><div class="ic">{ui.ICONES["erro"]}</div>'
        "<h2>Não consegui ler o indicador</h2>"
        f"<p>{motivo[0].upper() + motivo[1:]}. Confira se o papel está sobre um fundo branco, "
        "bem iluminado e sem outros objetos coloridos no quadro.</p></div>"
    )
    if st.button("Tirar outra foto", type="primary", width="stretch"):
        nova_medicao()
    if st.button("Voltar ao início", type="tertiary", width="stretch"):
        ir("inicio")


{
    "inicio": tela_inicio,
    "camera": tela_camera,
    "analise": tela_analise,
    "resultado": tela_resultado,
    "erro": tela_erro,
}[st.session_state.etapa]()
