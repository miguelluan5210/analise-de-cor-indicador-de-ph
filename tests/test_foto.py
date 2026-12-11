from pathlib import Path

import cv2
import pandas as pd
import pytest

from indicador.foto import analisar_foto, decodificar

RAIZ = Path(__file__).resolve().parents[1]
CORES = pd.read_csv(RAIZ / "resultados" / "cores.csv")


def test_foto_de_referencia_volta_no_proprio_ph():
    dados = (RAIZ / "data" / "fotos" / "bicarbonato.png").read_bytes()
    r = analisar_foto(decodificar(dados), CORES)
    assert set(r.leituras) == {"papel", "tubo"}
    assert r.luz_corrigida
    assert r.leituras["papel"].estimativa.ph == pytest.approx(8.3, abs=0.05)


def test_foto_grande_e_reduzida_e_continua_igual():
    img = cv2.imread(str(RAIZ / "data" / "fotos" / "sabao.png"))
    grande = cv2.resize(img, None, fx=4, fy=4)
    ok, jpg = cv2.imencode(".jpg", grande, [cv2.IMWRITE_JPEG_QUALITY, 92])
    assert ok
    r = analisar_foto(decodificar(jpg.tobytes()), CORES)
    assert max(r.imagem_rgb.shape[:2]) == 700
    est = r.leituras["papel"].estimativa
    # o sabão está na ponta da curva: depois de reamostrar pode cair logo antes ou depois do limite
    assert est.zona == "vermelho" or est.ph >= 9.3


def test_arquivo_invalido():
    with pytest.raises(ValueError):
        decodificar(b"nao e imagem")


def test_recusa_arquivo_grande_demais():
    with pytest.raises(ValueError, match="10 MB"):
        decodificar(b"0" * (10 * 1024 * 1024 + 1))


def test_recusa_resolucao_gigante():
    import io

    from PIL import Image

    buf = io.BytesIO()
    Image.new("L", (9000, 9000)).save(buf, "PNG")  # 81 MP, pequeno em bytes
    with pytest.raises(ValueError, match="resolução"):
        decodificar(buf.getvalue())
