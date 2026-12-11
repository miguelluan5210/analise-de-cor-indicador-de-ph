# Análise de Cor de Indicador de pH · Python

Medição da cor de um indicador ácido-base natural de cúrcuma a partir das fotos dos testes, com **Python** (OpenCV, pandas, NumPy, Matplotlib). O código separa o papel indicador e o tubo em cada foto, mede a cor, passa pro espaço CIELAB e relaciona com o pH de cada amostra.

> As fotos são do trabalho de extensão de Química Orgânica Reacional (Química Industrial, UNISO) que fiz em grupo. A análise em Python é minha.

**In English:** Colour analysis of a natural turmeric pH indicator from photos of the lab tests, in Python (OpenCV, pandas, NumPy, Matplotlib). The code segments the indicator paper and the test tube in each photo, measures their colour in CIELAB and relates the hue angle to the pH of each sample.

![Matiz × pH](resultados/figuras/02_matiz_vs_ph.png)

## O desafio técnico

Transformar uma observação de olho ("ficou alaranjado") num número comparável. As fotos foram tiradas com celular, com iluminação e enquadramento diferentes. Em vez de marcar as regiões na mão, separo o papel e o tubo pela saturação da cor (o fundo é branco e cinza), uso a mediana dos pixels pra não pegar reflexo e sombra, e resumo a cor no **ângulo de matiz h_ab** do CIELAB, que vai de ~90° (amarelo) a ~40° (vermelho-alaranjado).

---

## Sumário

- [Resultado](#resultado)
- [Como funciona](#como-funciona)
- [Como rodar](#como-rodar)
- [Limitações](#limitações)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Autor](#autor)

---

## Resultado

![Cor medida em cada teste](resultados/figuras/03_paleta.png)

| Amostra | pH aproximado | Matiz do papel | Matiz do tubo |
|---|---|---|---|
| Suco de limão | 2,0 | 96,7° | 98,1° |
| Vinagre | 2,5 | 96,9° | 93,5° |
| Água | 7,0 | 95,7° | 98,5° |
| Bicarbonato de sódio | 8,3 | 81,3° | 74,4° |
| Sabão dissolvido | 9 a 10 | 45,4° | 46,8° |
| Leite de magnésia | 10,5 | 72,6° | 59,8° |

- Do limão até a água o matiz fica entre 93° e 99°: o indicador é amarelo no ácido e no neutro.
- No bicarbonato (pH 8,3) já cai pra 74° a 81°, o começo da viragem, dentro da faixa de 7,5 a 9 descrita na literatura.
- No sabão chega em 45° a 47°, vermelho-alaranjado.
- O leite de magnésia ficou menos vermelho que o sabão, o mesmo que a gente viu a olho no trabalho. Com uma foto por amostra e o pH medido só com fita, não dá pra apontar a causa a partir daqui.

A tabela completa (RGB, L\*a\*b\*, matiz e diferença de cor em relação à amostra mais ácida) está em [`resultados/cores.csv`](resultados/cores.csv).

## Como funciona

```mermaid
flowchart LR
    F[Fotos dos testes] --> S[Segmentação<br/>pixels saturados]
    S --> P[Papel]
    S --> T[Tubo]
    P --> C[Cor mediana<br/>RGB → CIELAB]
    T --> C
    C --> H[Ângulo de matiz<br/>e ΔE]
    A[pH de cada amostra] --> G[Gráficos e tabela]
    H --> G
```

1. **Segmentação** (`src/cor.py`, `segmentar`): converto pra HSV, fico com os pixels de saturação e brilho altos, limpo ruído com abertura morfológica e pego as duas maiores regiões. A da esquerda é o papel e a da direita, o tubo.
2. **Cor** (`cor_mediana`, `rgb_para_lab`): mediana dos pixels de cada região, convertida de sRGB pra CIELAB (D65).
3. **Indicadores de cor** (`angulo_de_matiz`, `delta_e`): ângulo de matiz h_ab e diferença de cor CIE76 em relação à amostra mais ácida.
4. **Saídas** (`analise.py`): `resultados/cores.csv` e três figuras, incluindo a conferência das regiões medidas em cada foto.

![Regiões medidas](resultados/figuras/01_regioes_medidas.png)

O passo a passo com as figuras está no notebook [`notebooks/analise.ipynb`](notebooks/analise.ipynb).

## Como rodar

```bash
pip install -r requirements.txt
python analise.py
```

## Limitações

- O pH de cada amostra é aproximado, aferido com fita indicadora no trabalho, e o do sabão é uma faixa (9 a 10), que usei como 9,5.
- As fotos são de celular, sem cartão de referência de cor nem iluminação controlada, então o balanço de branco muda de uma foto pra outra. Os números servem pra comparar a tendência, não como medida colorimétrica absoluta.
- É uma foto por amostra, sem repetição.
- No leite de magnésia, o papel tem uma faixa mais amarela no alto, perto da pinça, que entra na medição do papel.

## Estrutura do repositório

```
├── README.md
├── analise.py               roda a análise e gera as saídas
├── requirements.txt
├── src/
│   └── cor.py               segmentação, cor, CIELAB e matiz
├── data/
│   ├── amostras.csv         amostra, arquivo e pH aproximado
│   └── fotos/               fotos dos testes
├── notebooks/
│   └── analise.ipynb        passo a passo com figuras
└── resultados/
    ├── cores.csv
    └── figuras/
```

## Autor

**Miguel Santos.** Estudante de Química Industrial e estagiário de Engenharia de Processos na indústria. Trabalho entre processo e dados, com Python, Power Platform, Power BI e SQL.

[LinkedIn](https://www.linkedin.com/in/miguellsantos) · [GitHub](https://github.com/miguelluan5210)
