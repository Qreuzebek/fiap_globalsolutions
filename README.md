# FeirApp — Global Solutions 2026.1

Plataforma de inteligência geoespacial que conecta mercadores e compradores do mercado de rua brasileiro.

## Proposta

O FeirApp resolve um problema simples: mercadores não sabem onde há demanda, e compradores não sabem onde estão as feiras. Usando tecnologia GPS (derivada da exploração espacial) o sistema cria um mapa vivo onde compradores solicitam feiras com raio de caminhada, os pedidos se sobrepõem geograficamente e formam um índice de demanda — inteligência acionável para os feirantes.

## Tecnologias

**Módulo Python (análise de dados):**
- Python 3
- Pandas — análise e manipulação dos dados de demanda
- scikit-learn (KMeans) — clusterização das zonas de alta demanda
- Matplotlib — visualizações e gráficos
- SQLite — banco de dados local

**Frontend:**
- React 18 + Vite
- Leaflet / React-Leaflet — mapa interativo
- Tailwind CSS

## Estrutura do repositório

```
.
├── FeirApp_GS2026.ipynb   # notebook principal — análise de dados e ML
├── demo_video.py          # script de demo para o vídeo
├── gerar_pdf_gs.py        # gerador do PDF de entrega
├── feirapp_painel.png     # painel com os 4 gráficos gerados
├── zonas_demanda.json     # zonas KMeans exportadas para o frontend
└── README.md
```

## Como executar

```bash
pip install pandas matplotlib scikit-learn reportlab
jupyter notebook FeirApp_GS2026.ipynb
```

## Integrantes

- Henrique Abreu
