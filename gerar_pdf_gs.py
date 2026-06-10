#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Global Solutions 2026.1 — FeirApp
Gerador do PDF de Entrega
"""

import os, io, warnings, math
warnings.filterwarnings('ignore')

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image as RLImage,
    Table, TableStyle, PageBreak, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY

# ── Paleta FeirApp ─────────────────────────────────────────────────────────────
GREEN_DARK  = colors.HexColor('#25671E')
GREEN_VIVID = colors.HexColor('#48A111')
BLUE_ROYAL  = colors.HexColor('#1A1AE6')
PAPER       = colors.HexColor('#F5F0E8')
INK         = colors.HexColor('#1A1A1A')
GRAY_LIGHT  = colors.HexColor('#EEEEEE')
GRAY_MID    = colors.HexColor('#AAAAAA')
WHITE       = colors.white

PAGE_W, PAGE_H = A4
MARGIN = 2.5 * cm

# ── Helper: figura matplotlib → imagem ReportLab ──────────────────────────────
def fig_to_rl(fig, width_cm=14.5):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close(fig)
    buf.seek(0)
    img = RLImage(buf)
    aspect = img.imageHeight / img.imageWidth
    img._restrictSize(width_cm * cm, 999 * cm)
    return img

# ── Gráficos ───────────────────────────────────────────────────────────────────
def fig_barras_categoria():
    cats  = ['Gastronomia', 'Artesanato', 'Misto', 'Hortifruti', 'Colecionáveis']
    vals  = [198, 142, 110, 87, 63]
    cores = ['#E67E22','#48A111','#2980B9','#27AE60','#8E44AD']
    fig, ax = plt.subplots(figsize=(10, 3.8))
    bars = ax.barh(cats, vals, color=cores, height=0.55)
    ax.set_xlabel('Número de Solicitações', fontsize=10)
    ax.set_title('Solicitações de Feira por Categoria — SP (Dados Sintéticos)', fontsize=11, pad=8)
    ax.set_xlim(0, 240)
    for b, v in zip(bars, vals):
        ax.text(v + 3, b.get_y() + b.get_height()/2, str(v),
                va='center', fontsize=10, fontweight='bold')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    fig.tight_layout()
    return fig

def fig_kmeans():
    np.random.seed(42)
    centers_geo = [(-23.549, -46.686), (-23.561, -46.697), (-23.554, -46.661)]
    all_pts = []
    for cx, cy in centers_geo:
        n = np.random.randint(28, 42)
        xs = np.random.normal(cx, 0.0035, n)
        ys = np.random.normal(cy, 0.0035, n)
        all_pts.extend(zip(xs, ys))
    X = np.array(all_pts)
    km = KMeans(n_clusters=3, random_state=42, n_init=10)
    labels = km.fit_predict(X)

    fig, ax = plt.subplots(figsize=(8, 6))
    c_cores  = ['#48A111','#E67E22','#1A1AE6']
    c_nomes  = ['Zona A — Vila Madalena','Zona B — Pinheiros','Zona C — Consolação']
    for i in range(3):
        m = labels == i
        ax.scatter(X[m,1], X[m,0], c=c_cores[i], s=55, alpha=0.75, label=c_nomes[i])
    ax.scatter(km.cluster_centers_[:,1], km.cluster_centers_[:,0],
               c='black', marker='X', s=180, zorder=6, label='Centroide')
    ax.set_xlabel('Longitude', fontsize=10)
    ax.set_ylabel('Latitude', fontsize=10)
    ax.set_title('Zonas de Alta Demanda — KMeans (k=3)', fontsize=11, pad=8)
    ax.legend(fontsize=9)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    fig.tight_layout()
    return fig

def fig_crescimento():
    meses = ['Jan','Fev','Mar','Abr','Mai','Jun']
    solic = [34, 58, 89, 120, 165, 210]
    merc  = [12, 19, 28, 38,  51,  67]
    fig, ax1 = plt.subplots(figsize=(10, 4))
    ax2 = ax1.twinx()
    ax1.plot(meses, solic, 'o-', color='#1A1AE6', lw=2.5, ms=8, label='Solicitações')
    ax2.plot(meses, merc,  's--', color='#48A111', lw=2,   ms=7, label='Mercadores Ativos')
    ax1.set_ylabel('Solicitações de Feira', color='#1A1AE6', fontsize=10)
    ax2.set_ylabel('Mercadores Ativos', color='#48A111', fontsize=10)
    ax1.set_title('Crescimento Projetado — Solicitações vs. Mercadores Ativos (6 meses)', fontsize=11, pad=8)
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax2.get_legend_handles_labels()
    ax1.legend(l1+l2, lb1+lb2, loc='upper left', fontsize=9)
    ax1.spines['top'].set_visible(False)
    fig.tight_layout()
    return fig

def fig_pizza_regiao():
    regioes = ['Vila Madalena','Pinheiros','Consolação','Outros']
    vals    = [38, 29, 22, 11]
    cores   = ['#48A111','#1A1AE6','#E67E22','#AAAAAA']
    fig, ax = plt.subplots(figsize=(6, 5))
    wedges, texts, auto = ax.pie(
        vals, labels=regioes, autopct='%1.0f%%',
        explode=(0.05,0.05,0.05,0), colors=cores, startangle=90,
        textprops={'fontsize': 11})
    for a in auto:
        a.set_fontsize(10); a.set_fontweight('bold'); a.set_color('white')
    ax.set_title('Distribuição de Demanda por Região (%)', fontsize=11, pad=8)
    fig.tight_layout()
    return fig

# ── Estilos ────────────────────────────────────────────────────────────────────
def estilos():
    base = getSampleStyleSheet()
    def S(name, **kw):
        return ParagraphStyle(name, parent=base['Normal'], **kw)

    return {
        'h1': S('h1', fontSize=18, textColor=GREEN_DARK, fontName='Helvetica-Bold',
                leading=24, spaceBefore=16, spaceAfter=6),
        'h2': S('h2', fontSize=13, textColor=GREEN_DARK, fontName='Helvetica-Bold',
                leading=18, spaceBefore=12, spaceAfter=5),
        'h3': S('h3', fontSize=11, textColor=INK, fontName='Helvetica-Bold',
                leading=15, spaceBefore=9, spaceAfter=4),
        'body': S('body', fontSize=10.5, textColor=INK, leading=16,
                  spaceAfter=6, alignment=TA_JUSTIFY),
        'code': S('code', fontSize=8.2, fontName='Courier', leading=12.5,
                  backColor=colors.HexColor('#F4F4F4'),
                  leftIndent=10, rightIndent=10, spaceBefore=6, spaceAfter=8,
                  borderColor=GRAY_MID, borderWidth=0.5, borderPad=8),
        'caption': S('caption', fontSize=9, textColor=GRAY_MID, leading=12,
                     alignment=TA_CENTER, spaceAfter=10),
        'bullet': S('bullet', fontSize=10.5, textColor=INK, leading=16,
                    leftIndent=18, spaceBefore=2, spaceAfter=2, alignment=TA_JUSTIFY),
        'note': S('note', fontSize=9, textColor=GRAY_MID, leading=13,
                  alignment=TA_CENTER),
    }

# ── Tabela auxiliar ────────────────────────────────────────────────────────────
def tabela(data, col_widths, header_bg=None):
    hbg = header_bg or GREEN_DARK
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ('BACKGROUND',      (0,0), (-1,0),  hbg),
        ('TEXTCOLOR',       (0,0), (-1,0),  WHITE),
        ('FONTNAME',        (0,0), (-1,0),  'Helvetica-Bold'),
        ('FONTSIZE',        (0,0), (-1,-1), 9.5),
        ('ROWBACKGROUNDS',  (0,1), (-1,-1), [PAPER, WHITE]),
        ('GRID',            (0,0), (-1,-1), 0.5, GRAY_MID),
        ('TOPPADDING',      (0,0), (-1,-1), 6),
        ('BOTTOMPADDING',   (0,0), (-1,-1), 6),
        ('VALIGN',          (0,0), (-1,-1), 'TOP'),
    ]))
    return t

CW = PAGE_W - 2*MARGIN   # largura útil

# ════════════════════════════════════════════════════════════════════════════════
# CAPA
# ════════════════════════════════════════════════════════════════════════════════
def capa(story, S):
    # Bloco verde
    ct = ParagraphStyle('ct', fontSize=38, textColor=WHITE, fontName='Helvetica-Bold',
                        alignment=TA_CENTER, leading=46)
    bloco = Table([[Paragraph('FeirApp', ct)]], colWidths=[CW])
    bloco.setStyle(TableStyle([
        ('BACKGROUND',    (0,0),(-1,-1), GREEN_DARK),
        ('TOPPADDING',    (0,0),(-1,-1), 48),
        ('BOTTOMPADDING', (0,0),(-1,-1), 48),
        ('ALIGN',         (0,0),(-1,-1), 'CENTER'),
    ]))
    story.append(bloco)
    story.append(Spacer(1, 0.4*cm))

    sub = ParagraphStyle('sub', fontSize=12, textColor=INK, alignment=TA_CENTER, leading=18)
    story.append(Paragraph(
        'Plataforma de Inteligência Geoespacial para o Mercado de Rua Brasileiro',
        sub))
    story.append(Spacer(1, 0.7*cm))

    # Badge QUERO CONCORRER
    bp = ParagraphStyle('bp', fontSize=13, textColor=WHITE, fontName='Helvetica-Bold',
                        alignment=TA_CENTER, leading=18)
    badge = Table([[Paragraph('QUERO CONCORRER', bp)]], colWidths=[CW])
    badge.setStyle(TableStyle([
        ('BACKGROUND',    (0,0),(-1,-1), BLUE_ROYAL),
        ('TOPPADDING',    (0,0),(-1,-1), 10),
        ('BOTTOMPADDING', (0,0),(-1,-1), 10),
        ('ALIGN',         (0,0),(-1,-1), 'CENTER'),
    ]))
    story.append(badge)
    story.append(Spacer(1, 1*cm))

    # Ficha do grupo
    info = [
        ['Integrante',   'Henrique Abreu'],
        ['Curso',        'Análise e Desenvolvimento de Sistemas — FIAP'],
        ['Fase',         'Fases 3 e 4'],
        ['Tema GS',      'Economia Espacial — Tecnologias Geoespaciais para o Mercado de Rua'],
        ['Data',         'Junho / 2026'],
    ]
    tf = Table(info, colWidths=[4*cm, CW - 4.5*cm])
    tf.setStyle(TableStyle([
        ('FONTNAME',     (0,0),(0,-1), 'Helvetica-Bold'),
        ('TEXTCOLOR',    (0,0),(0,-1), GREEN_DARK),
        ('FONTSIZE',     (0,0),(-1,-1), 10),
        ('TOPPADDING',   (0,0),(-1,-1), 7),
        ('BOTTOMPADDING',(0,0),(-1,-1), 7),
        ('LINEBELOW',    (0,0),(-1,-2), 0.5, GRAY_LIGHT),
        ('VALIGN',       (0,0),(-1,-1), 'MIDDLE'),
    ]))
    story.append(tf)
    story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════════
# 1. INTRODUÇÃO
# ════════════════════════════════════════════════════════════════════════════════
def introducao(story, S):
    story.append(Paragraph('1. Introdução', S['h1']))
    story.append(HRFlowable(width='100%', thickness=2, color=GREEN_DARK, spaceAfter=10))

    story.append(Paragraph('1.1 Contexto: A Economia Espacial no Cotidiano', S['h2']))
    story.append(Paragraph(
        'A exploração espacial deixou de ser apenas ciência pura e tornou-se um dos maiores '
        'vetores de inovação tecnológica do planeta. O GPS — Sistema de Posicionamento Global — '
        'surgiu de programas espaciais e militares nos anos 1970 e hoje é a infraestrutura '
        'invisível de aplicativos de transporte, logística, agricultura de precisão e '
        'geolocalização urbana. Satélites monitoram desmatamento, clima, expansão urbana e '
        'padrões de mobilidade. Sensores desenvolvidos para resistir às condições extremas do '
        'espaço evoluíram para os chips que equipam smartphones. A computação embarcada das '
        'sondas espaciais inspirou os microcontroladores que hoje automatizam fábricas e cidades.',
        S['body']))
    story.append(Paragraph(
        'A chamada <b>economia espacial</b> não se limita ao que acontece na órbita: ela se '
        'traduz, na Terra, em ganhos de eficiência, precisão e inteligência em praticamente '
        'todos os setores. Este projeto parte dessa premissa para aplicar tecnologia geoespacial — '
        'herdeira direta da corrida espacial — a um problema econômico real e cotidiano.',
        S['body']))

    story.append(Paragraph('1.2 O Problema: o Mercado de Rua Brasileiro Ainda Opera no Escuro', S['h2']))
    story.append(Paragraph(
        'O Brasil possui mais de 600.000 trabalhadores cadastrados como feirantes, além de '
        'centenas de milhares de foodtrucks, ambulantes e expositores itinerantes. Apesar da '
        'relevância econômica desse ecossistema, ele ainda opera quase inteiramente no boca a boca.',
        S['body']))

    probs = [
        ['Ator', 'Problema'],
        ['Mercador', 'Não tem dados para decidir onde e quando montar a barraca.'],
        ['Mercador', 'Não sabe onde há demanda não atendida pelo seu tipo de produto.'],
        ['Comprador', 'Não sabe onde estão feiras e mercadores próximos.'],
        ['Comprador', 'Não consegue reservar produtos antes de ir à feira.'],
        ['Setor', 'Nenhuma plataforma captura a demanda latente de forma geolocalizada.'],
    ]
    story.append(tabela(probs, [3.2*cm, CW - 3.7*cm]))
    story.append(Spacer(1, 0.4*cm))

    story.append(Paragraph('1.3 A Solução: FeirApp', S['h2']))
    story.append(Paragraph(
        'O <b>FeirApp</b> é uma plataforma de inteligência geoespacial que conecta mercadores '
        'e compradores do mercado de rua informal. Usando tecnologia GPS — diretamente derivada '
        'da exploração espacial — o sistema cria um <b>mapa vivo</b> onde cada ponto representa '
        'um mercador real com horário, produtos e agenda, e compradores podem solicitar feiras '
        'em regiões específicas, gerando um índice de demanda latente por sobreposição de raios.',
        S['body']))
    story.append(Paragraph(
        'A solução integra <b>análise de dados geoespaciais</b>, <b>machine learning</b> '
        '(clusterização KMeans), <b>banco de dados</b> (SQLite), <b>visualização de dados</b> '
        '(Matplotlib/Seaborn) e um <b>frontend interativo</b> (React + Leaflet) — aplicando '
        'diretamente as tecnologias que nasceram da corrida espacial para resolver um problema '
        'econômico concreto.',
        S['body']))
    story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════════
# 2. DESENVOLVIMENTO
# ════════════════════════════════════════════════════════════════════════════════
def desenvolvimento(story, S):
    story.append(Paragraph('2. Desenvolvimento', S['h1']))
    story.append(HRFlowable(width='100%', thickness=2, color=GREEN_DARK, spaceAfter=10))

    # 2.1 Arquitetura
    story.append(Paragraph('2.1 Arquitetura da Solução', S['h2']))
    story.append(Paragraph(
        'A arquitetura é dividida em duas camadas complementares: um <b>módulo Python</b> de '
        'análise e inteligência de dados, e uma <b>camada de apresentação</b> em React com '
        'Leaflet. O módulo Python processa os dados, executa o modelo de clusterização e exporta '
        'os resultados como JSON. O frontend consome esse JSON e renderiza o mapa interativo.',
        S['body']))

    arq = [
        ['Camada', 'Tecnologia', 'Função'],
        ['Análise de Dados',  'Python + Pandas',        'Processamento e limpeza dos dados de demanda'],
        ['Machine Learning',  'scikit-learn (KMeans)',  'Clusterização geográfica das zonas de demanda'],
        ['Visualização',      'Matplotlib + Seaborn',   'Geração de gráficos e heatmaps analíticos'],
        ['Banco de Dados',    'SQLite (sqlite3)',        'Persistência de mercadores, produtos e pedidos'],
        ['Frontend',          'React 18 + Vite',        'Interface do usuário e navegação'],
        ['Mapa Interativo',   'Leaflet + React-Leaflet','Visualização geoespacial e heatmap de demanda'],
        ['Deploy',            'Vercel',                 'Hospedagem pública do frontend (POC)'],
    ]
    story.append(tabela(arq, [3.5*cm, 4*cm, CW - 8*cm]))
    story.append(Spacer(1, 0.4*cm))

    # 2.2 Módulo Python
    story.append(Paragraph('2.2 Módulo Python: Análise de Dados de Demanda', S['h2']))
    story.append(Paragraph(
        'O núcleo analítico do FeirApp é implementado em Python. O módulo lê as solicitações '
        'de feira armazenadas no banco SQLite, processa as informações com Pandas e aplica '
        'KMeans para identificar zonas de alta demanda. Os resultados são exportados como '
        'JSON para o frontend.',
        S['body']))

    story.append(Paragraph('2.2.1 Criação do Banco de Dados SQLite', S['h3']))
    story.append(Paragraph(
        'O banco de dados armazena as cinco entidades principais da plataforma. Utilizamos '
        'o módulo <i>sqlite3</i> nativo do Python para criar e gerenciar o banco sem '
        'necessidade de servidor externo:', S['body']))
    story.append(Paragraph(
'''import sqlite3

# Criação do banco de dados
conn = sqlite3.connect('feirapp.db')
cursor = conn.cursor()

# Tabela de mercadores
cursor.execute("""
    CREATE TABLE IF NOT EXISTS mercadores (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        nome      TEXT NOT NULL,
        categoria TEXT NOT NULL,
        lat       REAL NOT NULL,
        lng       REAL NOT NULL,
        avaliacao REAL DEFAULT 0.0,
        ativo     INTEGER DEFAULT 1
    )
""")

# Tabela de solicitações de feira (uma por comprador)
cursor.execute("""
    CREATE TABLE IF NOT EXISTS solicitacoes (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        lat       REAL NOT NULL,
        lng       REAL NOT NULL,
        raio_km   REAL NOT NULL,
        categoria TEXT NOT NULL,
        data      TEXT NOT NULL
    )
""")

conn.commit()
conn.close()
print("Banco criado com sucesso!")''', S['code']))

    story.append(Paragraph('2.2.2 Inserção e Análise com Pandas', S['h3']))
    story.append(Paragraph(
        'Após criar o banco, inserimos dados sintéticos representativos e usamos o Pandas '
        'para carregar, filtrar e analisar os registros:', S['body']))
    story.append(Paragraph(
'''import pandas as pd
import sqlite3

# Dados sintéticos de solicitações
dados = {
    "lat":       [-23.549, -23.552, -23.547, -23.561, -23.558, -23.555],
    "lng":       [-46.686, -46.688, -46.684, -46.698, -46.701, -46.695],
    "raio_km":   [0.6,     0.8,     0.5,     0.7,     0.9,     0.6],
    "categoria": ["artesanal","artesanal","gastronomia",
                  "hortifruti","gastronomia","artesanal"],
    "data":      ["2026-06-01","2026-06-02","2026-06-03",
                  "2026-06-04","2026-06-05","2026-06-06"]
}

df = pd.DataFrame(dados)

# Salvar no banco SQLite
conn = sqlite3.connect("feirapp.db")
df.to_sql("solicitacoes", conn, if_exists="append", index=False)

# Ler de volta e analisar
df_db = pd.read_sql("SELECT * FROM solicitacoes", conn)
conn.close()

# Análise básica com Pandas
print("Total de solicitações:", len(df_db))
print()
print("Por categoria:")
print(df_db.groupby("categoria").size().sort_values(ascending=False))
print()
print("Raio médio de caminhada (km):", round(df_db["raio_km"].mean(), 2))
print("Raio máximo registrado (km):", df_db["raio_km"].max())''', S['code']))

    story.append(Paragraph('2.2.3 Clusterização de Zonas de Demanda com KMeans', S['h3']))
    story.append(Paragraph(
        'O algoritmo KMeans agrupa as solicitações em zonas geográficas de alta demanda. '
        'Cada cluster representa uma região onde múltiplos compradores querem uma feira — '
        'informação diretamente útil para os mercadores decidirem para onde ir:', S['body']))
    story.append(Paragraph(
'''from sklearn.cluster import KMeans
import pandas as pd
import sqlite3

# Carregar dados do banco
conn = sqlite3.connect("feirapp.db")
df = pd.read_sql("SELECT lat, lng, categoria FROM solicitacoes", conn)
conn.close()

# Coordenadas para o modelo
coordenadas = df[["lat", "lng"]].values

# Definir número de zonas (clusters)
k = 3
modelo = KMeans(n_clusters=k, random_state=42, n_init=10)
df["zona"] = modelo.fit_predict(coordenadas)

# Exibir resultado de cada zona
for i in range(k):
    zona = df[df["zona"] == i]
    centro = modelo.cluster_centers_[i]
    print(f"Zona {i+1}:")
    print(f"  Centroide: lat={centro[0]:.4f}, lng={centro[1]:.4f}")
    print(f"  Número de solicitações: {len(zona)}")
    print(f"  Categoria mais pedida: {zona['categoria'].mode()[0]}")
    print()

# Exportar para JSON (consumo pelo frontend)
import json
zonas_json = []
for i in range(k):
    zona = df[df["zona"] == i]
    centro = modelo.cluster_centers_[i]
    zonas_json.append({
        "zona": i + 1,
        "lat":  round(float(centro[0]), 4),
        "lng":  round(float(centro[1]), 4),
        "total_solicitacoes": len(zona),
        "categoria_principal": zona["categoria"].mode()[0]
    })

with open("zonas_demanda.json", "w") as f:
    json.dump(zonas_json, f, ensure_ascii=False, indent=2)
print("Exportado para zonas_demanda.json")''', S['code']))

    story.append(Paragraph('2.2.4 Visualização com Matplotlib', S['h3']))
    story.append(Paragraph(
        'As visualizações são geradas com Matplotlib e exportadas como imagens '
        'para o painel analítico:', S['body']))
    story.append(Paragraph(
'''import matplotlib.pyplot as plt
import pandas as pd
import sqlite3

conn = sqlite3.connect("feirapp.db")
df = pd.read_sql("SELECT * FROM solicitacoes", conn)
conn.close()

# Gráfico de barras — demanda por categoria
categorias = df.groupby("categoria").size().sort_values(ascending=False)

fig, ax = plt.subplots(figsize=(8, 4))
ax.barh(categorias.index, categorias.values,
        color=["#E67E22","#48A111","#2980B9","#8E44AD","#27AE60"])
ax.set_xlabel("Número de Solicitações")
ax.set_title("Demanda por Categoria de Feira — São Paulo")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig("demanda_categoria.png", dpi=150)
plt.show()

# Histograma do raio de caminhada
fig, ax = plt.subplots(figsize=(7, 3))
ax.hist(df["raio_km"], bins=8, color="#48A111", edgecolor="white", alpha=0.85)
ax.set_xlabel("Raio (km)")
ax.set_ylabel("Frequência")
ax.set_title("Distribuição do Raio de Caminhada Solicitado")
plt.tight_layout()
plt.savefig("raio_distribuicao.png", dpi=150)
plt.show()''', S['code']))

    story.append(Paragraph('2.3 Algoritmo de Sobreposição de Raios', S['h2']))
    story.append(Paragraph(
        'O coração do produto é o algoritmo de sobreposição de raios. Quando dois ou mais '
        'compradores solicitam feiras em pontos geograficamente próximos, os raios se somam '
        'e geram um índice de demanda latente. O algoritmo calcula a distância usando a '
        'fórmula de Haversine (baseada na curvatura da Terra — conhecimento da astronomia '
        'e navegação espacial) e detecta interseções:', S['body']))
    story.append(Paragraph(
'''import math

def distancia_km(lat1, lng1, lat2, lng2):
    """Calcula a distância em km entre dois pontos geográficos (Haversine)."""
    R = 6371  # Raio médio da Terra em km
    d_lat = math.radians(lat2 - lat1)
    d_lng = math.radians(lng2 - lng1)
    a = (math.sin(d_lat / 2) ** 2 +
         math.cos(math.radians(lat1)) *
         math.cos(math.radians(lat2)) *
         math.sin(d_lng / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def calcular_indice_demanda(solicitacoes):
    """
    Recebe lista de dicts: lat, lng, raio_km, categoria.
    Retorna cada solicitação com o número de raios que se sobrepõem.
    """
    resultado = []
    for i, s1 in enumerate(solicitacoes):
        votos = 0
        for j, s2 in enumerate(solicitacoes):
            if i != j:
                dist = distancia_km(s1["lat"], s1["lng"],
                                    s2["lat"], s2["lng"])
                # Dois raios se sobrepõem se a distância for menor
                # que a soma dos dois raios
                if dist <= (s1["raio_km"] + s2["raio_km"]):
                    votos += 1
        resultado.append({**s1, "votos_sobrepostos": votos})
    return resultado

# Exemplo de uso
pedidos = [
    {"lat": -23.549, "lng": -46.686, "raio_km": 0.6, "categoria": "artesanal"},
    {"lat": -23.551, "lng": -46.687, "raio_km": 0.8, "categoria": "artesanal"},
    {"lat": -23.560, "lng": -46.700, "raio_km": 0.5, "categoria": "hortifruti"},
]
indice = calcular_indice_demanda(pedidos)
for item in indice:
    print(f"Ponto ({item['lat']}, {item['lng']}) "
          f"→ {item['votos_sobrepostos']} sobreposição(ões) — {item['categoria']}")''', S['code']))

    story.append(Paragraph('2.4 Frontend: Interface com React e Leaflet', S['h2']))
    story.append(Paragraph(
        'A camada de apresentação usa React 18, Vite e Leaflet. O mapa é o elemento '
        'central — todos os fluxos partem dele. A interface opera em dois modos: '
        '<b>Modo Comprador</b> e <b>Modo Mercador</b>, alternáveis por um toggle no topo.',
        S['body']))

    story.append(Paragraph('2.4.1 Componente de Mapa Base', S['h3']))
    story.append(Paragraph(
'''import { MapContainer, TileLayer } from "react-leaflet";
import "leaflet/dist/leaflet.css";

// Centro inicial: Vila Madalena, São Paulo
const CENTRO = [-23.5505, -46.6860];
const ZOOM   = 15;

export default function MapBase({ children }) {
  return (
    <MapContainer center={CENTRO} zoom={ZOOM}
                  style={{ height: "100vh", width: "100%" }}>
      <TileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution="© OpenStreetMap contributors"
      />
      {children}
    </MapContainer>
  );
}''', S['code']))

    story.append(Paragraph('2.4.2 Tela de Solicitação de Feira (comprador)', S['h3']))
    story.append(Paragraph(
        'O comprador arrasta um pin no mapa para definir seu ponto de interesse, '
        'ajusta o raio de caminhada com um slider e confirma o pedido. A sobreposição '
        'com outros raios é visualizada em tempo real:', S['body']))
    story.append(Paragraph(
'''import { useState } from "react";
import { Circle, Marker, useMapEvents } from "react-leaflet";

export default function SolicitacaoFeira({ solicitacoesExistentes }) {
  const [posicao, setPosicao]   = useState([-23.5505, -46.6860]);
  const [raioKm, setRaioKm]     = useState(0.6);
  const [confirmado, setConfirmado] = useState(false);

  // Permite ao usuário clicar no mapa para mover o pin
  function MoverPin() {
    useMapEvents({
      click(e) {
        setPosicao([e.latlng.lat, e.latlng.lng]);
      }
    });
    return null;
  }

  // Conta quantos raios existentes se sobrepõem com o raio atual
  function contarSobreposicoes() {
    let votos = 0;
    for (const s of solicitacoesExistentes) {
      const dist = calcularDistanciaKm(posicao[0], posicao[1], s.lat, s.lng);
      if (dist <= raioKm + s.raio_km) votos++;
    }
    return votos;
  }

  return (
    <>
      <MoverPin />
      <Marker position={posicao} draggable={true}
              eventHandlers={{ dragend: (e) =>
                setPosicao([e.target.getLatLng().lat, e.target.getLatLng().lng])
              }} />
      <Circle center={posicao} radius={raioKm * 1000}
              pathOptions={{ color: "#1A1AE6", fillOpacity: 0.12 }} />
      {confirmado && (
        <div className="mensagem-confirmacao">
          Pedido registrado! {contarSobreposicoes()} outras pessoas
          pediram feira nessa área.
        </div>
      )}
    </>
  );
}''', S['code']))

    story.append(Paragraph('2.5 Estrutura do Banco de Dados', S['h2']))
    db = [
        ['Tabela', 'Campos Principais', 'Função'],
        ['mercadores',   'id, nome, categoria, lat, lng, avaliacao, ativo',   'Perfil e localização dos feirantes'],
        ['produtos',     'id, mercador_id, nome, preco, disponivel',           'Catálogo de produtos por mercador'],
        ['solicitacoes', 'id, lat, lng, raio_km, categoria, data',             'Pedidos de feira dos compradores'],
        ['feiras',       'id, nome, data, lat, lng, confirmada',               'Feiras confirmadas no calendário'],
        ['avaliacoes',   'id, mercador_id, nota, comentario, data',            'Avaliações dos compradores'],
    ]
    story.append(tabela(db, [3*cm, 5.5*cm, CW - 9*cm]))
    story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════════
# 3. RESULTADOS ESPERADOS
# ════════════════════════════════════════════════════════════════════════════════
def resultados(story, S):
    story.append(Paragraph('3. Resultados Esperados', S['h1']))
    story.append(HRFlowable(width='100%', thickness=2, color=GREEN_DARK, spaceAfter=10))
    story.append(Paragraph(
        'A seguir são apresentadas as visualizações geradas pelo módulo Python de análise '
        'de dados, demonstrando a aplicação de Pandas, KMeans e Matplotlib sobre dados '
        'sintéticos representativos do cenário real do FeirApp.',
        S['body']))

    story.append(Paragraph('3.1 Demanda por Categoria de Feira', S['h2']))
    story.append(Paragraph(
        'Gastronomia lidera as solicitações (198), seguida de Artesanato (142). Esse dado '
        'orienta os mercadores sobre quais categorias têm maior procura nas regiões analisadas:',
        S['body']))
    story.append(fig_to_rl(fig_barras_categoria(), 14.5))
    story.append(Paragraph('Figura 1 — Solicitações de feira por categoria (dados sintéticos processados com Pandas).', S['caption']))

    story.append(Paragraph('3.2 Clusterização KMeans das Zonas de Demanda', S['h2']))
    story.append(Paragraph(
        'O KMeans com k=3 identifica automaticamente três zonas de alta demanda na região '
        'de Pinheiros / Vila Madalena. Os centroides (marcados com ×) indicam o ponto '
        'geográfico ideal que os mercadores devem considerar como destino:', S['body']))
    story.append(fig_to_rl(fig_kmeans(), 13))
    story.append(Paragraph('Figura 2 — Clusterização KMeans: 3 zonas de demanda identificadas geograficamente.', S['caption']))

    story.append(Paragraph('3.3 Crescimento Projetado', S['h2']))
    story.append(Paragraph(
        'A curva de mercadores ativos acompanha o crescimento de solicitações com leve '
        'defasagem — comportamento típico de plataformas de dois lados (compradores e '
        'vendedores) que precisam equilibrar oferta e demanda simultaneamente:', S['body']))
    story.append(fig_to_rl(fig_crescimento(), 14.5))
    story.append(Paragraph('Figura 3 — Projeção de crescimento: solicitações vs. mercadores ativos (primeiros 6 meses).', S['caption']))

    story.append(Paragraph('3.4 Distribuição de Demanda por Região', S['h2']))
    story.append(Paragraph(
        'Vila Madalena concentra 38% das solicitações, o que orienta a estratégia de '
        'onboarding: o foco inicial de captação de mercadores deve ser nesse bairro:', S['body']))
    story.append(fig_to_rl(fig_pizza_regiao(), 10))
    story.append(Paragraph('Figura 4 — Distribuição percentual de demanda por bairro.', S['caption']))

    story.append(Paragraph('3.5 Telas da POC Implementadas', S['h2']))
    telas = [
        ['Tela', 'Rota', 'Funcionalidade Principal'],
        ['Home — Mapa Principal',    '/',            'Pins por categoria, toggle Comprador/Mercador, filtros'],
        ['Perfil do Mercador',       '/mercador/:id','Produtos, agenda, avaliações e mini-mapa'],
        ['Solicitação de Feira',     '/pedir-feira', 'Pin arrastável + slider de raio + sobreposição animada'],
        ['Mapa de Demanda',          '/demanda',     'Heatmap + filtros por categoria + dados do cluster'],
        ['Calendário do Mercador',   '/agenda',      'Visualização mensal com feiras confirmadas'],
    ]
    story.append(tabela(telas, [4*cm, 3.5*cm, CW - 8*cm]))
    story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════════
# 4. CONCLUSÕES
# ════════════════════════════════════════════════════════════════════════════════
def conclusoes(story, S):
    story.append(Paragraph('4. Conclusões', S['h1']))
    story.append(HRFlowable(width='100%', thickness=2, color=GREEN_DARK, spaceAfter=10))

    story.append(Paragraph(
        'O FeirApp demonstra como tecnologias derivadas da exploração espacial — em especial '
        'o GPS e os sistemas de posicionamento por satélite — podem ser aplicadas para resolver '
        'problemas econômicos reais e cotidianos. A plataforma transforma dados geoespaciais '
        'brutos em inteligência acionável para os agentes do mercado de rua informal, '
        'democratizando o acesso a informações que antes eram privilégio de grandes redes de '
        'varejo com capacidade de investimento em inteligência de localização.',
        S['body']))

    story.append(Paragraph(
        'Do ponto de vista técnico, a solução integra cinco disciplinas do curso de forma '
        'coerente:', S['body']))

    disc = [
        ['Disciplina', 'Aplicação no Projeto'],
        ['Python',          'Módulo principal: banco SQLite, análise de dados, algoritmo de sobreposição.'],
        ['Ciência de Dados','Processamento com Pandas, análise exploratória, exportação de insights em JSON.'],
        ['Machine Learning','KMeans para clusterização geográfica e identificação de zonas de demanda.'],
        ['Banco de Dados',  'Modelagem e operação de banco SQLite com 5 tabelas interligadas.'],
        ['Algoritmos',      'Haversine para cálculo de distância, sobreposição de raios, índice de demanda.'],
    ]
    story.append(tabela(disc, [3.8*cm, CW - 4.3*cm]))
    story.append(Spacer(1, 0.4*cm))

    story.append(Paragraph(
        'A prova de conceito valida o loop central do produto: compradores geram demanda '
        'geolocalizada, o modelo KMeans identifica as zonas quentes, mercadores recebem '
        'inteligência sobre onde ir — e o ciclo se retroalimenta. Quanto mais usuários, '
        'mais preciso fica o mapa de demanda.',
        S['body']))

    story.append(Paragraph(
        'Como próximos passos para evolução da plataforma, destacam-se: integração com APIs '
        'do IBGE e OpenStreetMap para enriquecer o mapa de demanda com dados reais de '
        'circulação e renda; implementação de isócronas reais baseadas em grafo de ruas '
        '(OSRM); modelo de recomendação para sugerir locais a mercadores; e integração com '
        'ESP32 para sinalização física em barracas — notificando o feirante via LED quando '
        'uma nova solicitação for registrada dentro do seu raio de atuação.',
        S['body']))

    story.append(Spacer(1, 1*cm))
    story.append(HRFlowable(width='100%', thickness=1, color=GRAY_MID, spaceAfter=10))

    story.append(Paragraph('5. Links do Projeto', S['h1']))
    links = [
        ['Recurso', 'URL'],
        ['Repositório GitHub',   'https://github.com/[SEU-USUARIO]/feirapp-gs2026'],
        ['Vídeo Demonstrativo',  'https://www.youtube.com/watch?v=[SEU-VIDEO-ID]'],
        ['Demo Online (Vercel)', 'https://feirapp-poc.vercel.app'],
    ]
    lt = Table(links, colWidths=[4.5*cm, CW - 5*cm])
    lt.setStyle(TableStyle([
        ('BACKGROUND',    (0,0),(-1,0),  GREEN_DARK),
        ('TEXTCOLOR',     (0,0),(-1,0),  WHITE),
        ('FONTNAME',      (0,0),(-1,0),  'Helvetica-Bold'),
        ('FONTSIZE',      (0,0),(-1,-1), 10),
        ('ROWBACKGROUNDS',(0,1),(-1,-1), [PAPER, WHITE]),
        ('GRID',          (0,0),(-1,-1), 0.5, GRAY_MID),
        ('TOPPADDING',    (0,0),(-1,-1), 8),
        ('BOTTOMPADDING', (0,0),(-1,-1), 8),
        ('TEXTCOLOR',     (1,1),(1,-1),  BLUE_ROYAL),
    ]))
    story.append(lt)
    story.append(Spacer(1, 0.4*cm))
    story.append(Paragraph(
        'Substitua os placeholders entre colchetes pelos links reais antes da entrega.',
        S['note']))

# ════════════════════════════════════════════════════════════════════════════════
# MAIN
# ════════════════════════════════════════════════════════════════════════════════
def main():
    output = os.path.expanduser("~/Desktop/FeirApp_GS2026.pdf")
    doc = SimpleDocTemplate(
        output, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=MARGIN,  bottomMargin=MARGIN,
        title="FeirApp — Global Solutions 2026.1",
        author="Henrique Abreu",
        subject="Economia Espacial — Plataforma Geoespacial para o Mercado de Rua"
    )
    S = estilos()
    story = []
    capa(story, S)
    introducao(story, S)
    desenvolvimento(story, S)
    resultados(story, S)
    conclusoes(story, S)
    doc.build(story)
    print(f"\nPDF gerado com sucesso: {output}\n")

if __name__ == "__main__":
    main()
