# Análise de Cor de Indicador de pH · Python

[![testes](https://github.com/miguelluan5210/analise-de-cor-indicador-de-ph/actions/workflows/testes.yml/badge.svg)](https://github.com/miguelluan5210/analise-de-cor-indicador-de-ph/actions/workflows/testes.yml) [![app](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://indicador-ph.streamlit.app/)

**Testar o app no celular:** [indicador-ph.streamlit.app](https://indicador-ph.streamlit.app/)

Medição da cor de um indicador ácido-base natural de cúrcuma a partir das fotos dos testes, com **Python** (OpenCV, pandas, NumPy, Matplotlib). O código separa o papel indicador e o tubo em cada foto, corrige a iluminação pelo fundo branco, mede a cor no CIELAB e relaciona o ângulo de matiz com o pH de cada amostra. Um app em **Streamlit** usa a câmera do celular como instrumento: captura a foto do papel indicador e mostra o pH aproximado numa escala de 0 a 14.

> As fotos são do trabalho de extensão de Química Orgânica Reacional (Química Industrial, UNISO) que fiz em grupo. A análise em Python é minha.

**In English:** [Live app](https://indicador-ph.streamlit.app/). Colour analysis of a natural turmeric pH indicator from photos of the lab tests, in Python (OpenCV, pandas, NumPy, Matplotlib). The code segments the indicator paper and the test tube in each photo, corrects the lighting using the white background, measures colour in CIELAB (hue angle and CIEDE2000) and relates it to the pH of each sample. A Streamlit app uses the phone camera as the instrument: live preview with a framing guide, capture and review, then an approximate pH on a 0–14 scale. Packaged, tested against published reference values and run in CI.

![Matiz × pH](resultados/figuras/02_matiz_vs_ph.png)

## O desafio técnico

Transformar uma observação de olho ("ficou alaranjado") num número comparável, com fotos de celular tiradas com luz e enquadramento diferentes. Três decisões resolvem isso:

- **Segmentação pela cor, não por coordenada.** O fundo é branco e cinza, então o papel e o tubo são as duas maiores regiões com cor forte. Nada é marcado na mão.
- **Correção de iluminação pelo próprio fundo.** Toda foto tem papel branco atrás do tubo. Uso esse fundo como referência de neutro e ajusto os canais no RGB linear (von Kries), o que tira boa parte do efeito do balanço de branco automático do celular.
- **Uma métrica que resume a cor.** O ângulo de matiz h_ab do CIELAB vai de ~90° (amarelo) a ~40° (vermelho-alaranjado), e o CIEDE2000 mede o quanto cada amostra se afastou da mais ácida.

---

## Sumário

- [Resultado](#resultado)
- [Interface](#interface)
- [Como funciona](#como-funciona)
- [Como rodar](#como-rodar)
- [Qualidade do código](#qualidade-do-código)
- [Limitações](#limitações)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Privacidade e uso](#privacidade-e-uso)
- [Referências](#referências)
- [Licença](#licença)
- [Autor](#autor)

---

## Resultado

![Cor medida em cada teste](resultados/figuras/03_paleta.png)

| Amostra | pH aproximado | Matiz do papel | Matiz do tubo | ΔE00 do papel vs. limão |
|---|---|---|---|---|
| Suco de limão | 2,0 | 98,4° | 99,8° | 0,0 |
| Vinagre | 2,5 | 97,7° | 94,3° | 0,5 |
| Água | 7,0 | 96,9° | 99,7° | 2,8 |
| Bicarbonato de sódio | 8,3 | 83,0° | 76,0° | 13,8 |
| Sabão dissolvido | 9 a 10 | 45,4° | 47,3° | 42,5 |
| Leite de magnésia | 10,5 | 75,6° | 61,6° | 21,1 |

Valores depois da correção de iluminação. A cor bruta de cada foto também está em [`resultados/cores.csv`](resultados/cores.csv).

- Do limão até a água o matiz fica entre 94° e 100° e, no papel, o ΔE00 não passa de 3: o indicador é amarelo no ácido e no neutro.
- No bicarbonato (pH 8,3) o matiz cai pra 76° a 83°, o começo da viragem, dentro da faixa de 7,5 a 9 descrita na literatura.
- No sabão chega em 45° a 47°, vermelho-alaranjado, a maior mudança de cor (ΔE00 de 42,5 no papel).
- O leite de magnésia ficou menos vermelho que o sabão, o mesmo que a gente viu a olho no trabalho. A correção de iluminação mudou o matiz em no máximo 2,9° em todas as fotos, então a diferença não vem do balanço de branco da câmera. Com uma foto por amostra e o pH medido só com fita, não dá pra apontar a causa a partir daqui.

## Interface

A câmera é o instrumento: você aponta pro papel indicador, captura, confere a foto e o app lê o pH, sem depender do olho.

![Telas do app: início, câmera e resultado](assets/interface.png)

O app está no ar em **[indicador-ph.streamlit.app](https://indicador-ph.streamlit.app/)**. Abra no celular e permita a câmera.

- **Câmera ao vivo** (traseira por padrão), com moldura que mostra onde ficam o papel e o tubo, dica de luz, botão de captura, troca de câmera e lanterna quando o aparelho tem.
- **Revisão antes de analisar:** depois de capturar, dá pra repetir ou confirmar.
- **Galeria** como alternativa, e telas próprias pra permissão negada e câmera indisponível.
- **Resultado:** pH em destaque, escala de 0 a 14 com o ponto ou a faixa, classificação (ácido ou neutro, levemente alcalino, alcalino), cor medida, leitura do tubo, se a correção de luz foi aplicada e aviso quando papel e tubo discordam.
- **Erro de leitura:** quando não acha o indicador, explica o que ajustar e volta pra câmera.
- Funciona no celular, tablet e computador, com layout próprio pra cada largura.

Como o pH é estimado (`estimativa.py`, sem mudança pela interface):

- A curva de referência é a das 6 fotos do trabalho, uma pro papel e outra pro tubo.
- Do ácido ao neutro a cúrcuma fica amarela, então nessa faixa o app não dá número: mostra "≤ 7" e destaca a faixa de 0 a 7 na escala.
- Entre o último ponto amarelo e o mais vermelho (pH 7 a 9,5), o pH é interpolado na curva.
- Mais vermelho que o ponto de pH 9,5, mostra "≥ 9,5". O leite de magnésia fica fora da curva, porque depois dele a cor volta a ficar menos vermelha e a mesma cor teria dois pHs.

```bash
pip install -e ".[app]"
streamlit run app.py
```

A câmera do navegador só funciona em endereço seguro (https) ou em `localhost`.

## Como funciona

```mermaid
flowchart LR
    F[Fotos dos testes] --> S[Segmentação<br/>pixels saturados]
    S --> P[Papel]
    S --> T[Tubo]
    S --> B[Fundo branco<br/>em volta]
    B --> W[Ganhos por canal<br/>von Kries]
    P --> C[Cor mediana]
    T --> C
    W --> K[Cor corrigida<br/>→ CIELAB]
    C --> K
    K --> H[Matiz h_ab e ΔE00]
    A[pH de cada amostra] --> G[Tabela e gráficos]
    H --> G
```

1. **Segmentação** (`segmentacao.py`): HSV, pixels de saturação e brilho altos, abertura morfológica e as duas maiores regiões. A da esquerda é o papel e a da direita, o tubo. Se a foto não tiver duas regiões, a função para com erro em vez de medir errado.
2. **Iluminação** (`iluminacao.py`): pega os pixels neutros e claros em volta das regiões (afastados da borda do indicador), calcula a mediana no RGB linear e o ganho de cada canal que deixa esse fundo cinza.
3. **Cor** (`cor.py`): mediana dos pixels de cada região, ganhos aplicados, conversão sRGB → CIELAB (D65), ângulo de matiz e CIEDE2000.
4. **Saídas** (`__main__.py`, `graficos.py`): `resultados/cores.csv` e três figuras, incluindo a conferência das regiões e do fundo usados em cada foto.

![Regiões medidas](resultados/figuras/01_regioes_medidas.png)

Os limiares da segmentação ficam em `config.py`, num lugar só. O passo a passo com as figuras está no notebook [`notebooks/analise.ipynb`](notebooks/analise.ipynb).

## Como rodar

```bash
pip install -e .
python -m indicador                      # usa data/ e grava em resultados/
python -m indicador --dados outra_pasta --saida outra_saida
```

## Qualidade do código

```bash
pip install -e ".[dev]"
pytest -q          # 46 testes
ruff check src tests
```

- **CIEDE2000** conferido contra os pares de teste publicados por Sharma, Wu e Dalal (2005), com tolerância de 0,0001.
- **CIELAB** conferido em branco, preto e no vermelho sRGB.
- **Segmentação e correção** testadas em imagens sintéticas: papel e tubo nas posições certas, erro quando falta região, fundo amarelado que volta a ser neutro e foto neutra que não muda.
- **Estimativa de pH:** os pontos de referência voltam no próprio pH, o amarelo não vira número e o pH cresce conforme a cor avermelha.
- **Ponta a ponta:** roda com as fotos do trabalho e confere as saídas.
- **App:** abre na tela inicial, o botão leva pra câmera, e a escala marca o ponto ou a faixa certos.
- O GitHub Actions roda lint, formatação e testes a cada push.

## Limitações

- O pH de cada amostra é aproximado, aferido com fita indicadora no trabalho, e o do sabão é uma faixa (9 a 10), que usei como 9,5.
- É uma foto por amostra, sem repetição, então não há como calcular incerteza.
- A correção usa o fundo como referência de branco, mas não substitui um cartão de cor: ela corrige o balanço de branco, não a resposta de cor da câmera. Ela também só reconhece fundo levemente tingido (saturação abaixo de 40 em 255).
- A cor do tubo depende da espessura do líquido, da concentração e da turbidez (o leite de magnésia é uma suspensão e o sabão forma espuma), então papel e tubo não são comparáveis entre si. A comparação vale entre amostras, na mesma parte.
- No leite de magnésia, o papel tem uma faixa mais amarela no alto, perto da pinça, que entra na medição do papel.
- A regra "papel à esquerda, tubo à direita" vale pro enquadramento dessas fotos. Na interface, uma foto com uma região só é medida como amostra única.
- O pH da interface é uma estimativa com 6 pontos de referência. Serve pra mostrar o método, não pra substituir fita ou pHmetro.

## Privacidade e uso

- A foto é analisada na memória e descartada. O app não salva imagens, não tem banco de dados, login nem chave de acesso.
- A foto original é apagada da sessão logo depois da análise; só a versão reduzida usada na tela fica até a pessoa fechar a página.
- Fotos acima de 10 MB ou de 40 megapixels são recusadas antes de abrir.
- É um projeto educacional, sem garantia. A leitura é aproximada e não serve pra decisões de segurança, saúde ou alimentos: pra isso, use fita indicadora ou pHmetro.

## Estrutura do repositório

```
├── README.md
├── app.py                      app (Streamlit): fluxo início → câmera → resultado
├── interface/
│   ├── camera/index.html       câmera ao vivo, captura, revisão e galeria
│   ├── componentes.py          escala de pH, resultado e textos
│   └── estilo.css              identidade visual
├── .streamlit/config.toml      tema
├── LICENSE                     MIT (código)
├── pyproject.toml              dependências, ferramentas e linha de comando
├── requirements.txt            usado pra publicar a interface
├── src/indicador/
│   ├── config.py               limiares da segmentação
│   ├── segmentacao.py          papel e tubo em cada foto
│   ├── iluminacao.py           correção pelo fundo branco
│   ├── cor.py                  CIELAB, matiz, CIE76 e CIEDE2000
│   ├── estimativa.py           curva de referência e pH aproximado
│   ├── foto.py                 análise de uma foto avulsa (usada pelo app)
│   ├── analise.py              medição de todas as amostras
│   ├── graficos.py             figuras
│   └── __main__.py             python -m indicador
├── tests/                      46 testes (pytest)
├── assets/                     telas do app
├── .github/workflows/          integração contínua
├── data/
│   ├── amostras.csv            amostra, arquivo e pH aproximado
│   └── fotos/                  fotos dos testes
├── notebooks/
│   └── analise.ipynb           passo a passo com figuras
└── resultados/
    ├── cores.csv
    └── figuras/
```

## Referências

- BERNABÉ-PINEDA, M. *et al.* Determination of acidity constants of curcumin in aqueous solution and apparent rate constant of its decomposition. *Spectrochimica Acta Part A*, v. 60, n. 5, p. 1091–1097, 2004. (faixa de viragem e pKa)
- GARCÍA-ELIZALDE, A.; GARCÍA-ELIZALDE, G. Hydroalcoholic extract of turmeric (*Curcuma longa* L.) as an indicator in acid-base titration of foods. *Acta Universitaria*, v. 31, e3188, 2021.
- SHARMA, G.; WU, W.; DALAL, E. N. The CIEDE2000 color-difference formula: implementation notes, supplementary test data, and mathematical observations. *Color Research & Application*, v. 30, n. 1, p. 21–30, 2005.

## Licença

O código está sob a licença [MIT](LICENSE). As fotos em `data/fotos/` são do trabalho de extensão feito em grupo e não fazem parte da licença.

## Autor

**Miguel Santos.** Estudante de Química Industrial e estagiário de Engenharia de Processos na indústria. Trabalho entre processo e dados, com Python, Power Platform, Power BI e SQL.

[LinkedIn](https://www.linkedin.com/in/miguellsantos) · [GitHub](https://github.com/miguelluan5210)
