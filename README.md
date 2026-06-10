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
# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
<a href= "https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="FIAP - Faculdade de Informática e Admnistração Paulista" border="0" width=40% height=40%></a>
</p>

<br>

# Importação e consulta de dados - Oracle SQL Developer

## Nome do grupo

## 👨‍🎓 Integrantes: 
- <a href="https://www.linkedin.com/in/henrique-abreu-95044555/">Henrique Abreu</a>

## Link do vídeo do trabalho 
[https://youtu.be/vH4Vfy3NjXk](https://www.youtube.com/watch?v=uo69U2eS4zk)

## 👩‍🏫 Professores:
### Tutor(a) 
- <a href="https://www.linkedin.com/company/inova-fusca">Andre Godoi</a>
### Coordenador(a)
- <a href="https://www.linkedin.com/in/sabrina-otoni-22525519b/">Sabrina Otoni</a>


## 📋 Histórico de lançamentos


    * 
* 0.1.0 - 09/06/2026
    *

## 📋 Licença

<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1"><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1"><p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/"><a property="dct:title" rel="cc:attributionURL" href="https://github.com/agodoi/template">MODELO GIT FIAP</a> por <a rel="cc:attributionURL dct:creator" property="cc:attributionName" href="https://fiap.com.br">Fiap</a> está licenciado sobre <a href="http://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">Attribution 4.0 International</a>.</p>
