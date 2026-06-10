#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FeirApp — Demo para gravação do vídeo GS 2026.1
Execute: python3 demo_video.py
"""

import sqlite3, math, json, time
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from sklearn.cluster import KMeans

# ── Utilitário ─────────────────────────────────────────────────────────────────
def titulo(texto):
    print("\n" + "=" * 60)
    print(f"  {texto}")
    print("=" * 60)

def passo(texto):
    print(f"\n>>> {texto}")
    time.sleep(0.4)


# ══════════════════════════════════════════════════════════════════════
# PASSO 1 — BANCO DE DADOS (sqlite3)
# ══════════════════════════════════════════════════════════════════════
titulo("PASSO 1 · BANCO DE DADOS — sqlite3")

passo("Criando banco feirapp.db com tabelas de mercadores e solicitações...")

conn   = sqlite3.connect("feirapp_demo.db")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS mercadores (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        nome      TEXT    NOT NULL,
        categoria TEXT    NOT NULL,
        lat       REAL    NOT NULL,
        lng       REAL    NOT NULL,
        avaliacao REAL    DEFAULT 0.0
    )
""")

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
print("  ✔  Tabelas criadas: mercadores | solicitacoes")

# Inserir mercadores
mercadores = [
    ("Barraca da Ana",      "artesanal",   -23.5492, -46.6861, 4.8),
    ("Foodtruck do João",   "gastronomia", -23.5520, -46.6880, 4.5),
    ("Orgânicos da Maria",  "hortifruti",  -23.5480, -46.6840, 4.9),
    ("Vinil & Cia",         "colecionavel",-23.5610, -46.6970, 4.7),
    ("Tapiocaria Nordeste", "gastronomia", -23.5558, -46.6958, 4.6),
]
cursor.executemany(
    "INSERT OR IGNORE INTO mercadores (nome, categoria, lat, lng, avaliacao) VALUES (?,?,?,?,?)",
    mercadores
)
conn.commit()
print(f"  ✔  {len(mercadores)} mercadores inseridos")

# Inserir solicitações de feira
solicitacoes = [
    (-23.549, -46.686, 0.6, "artesanal",   "2026-06-01"),
    (-23.551, -46.688, 0.8, "artesanal",   "2026-06-01"),
    (-23.548, -46.685, 0.5, "gastronomia", "2026-06-02"),
    (-23.550, -46.687, 0.7, "artesanal",   "2026-06-02"),
    (-23.561, -46.697, 0.6, "hortifruti",  "2026-06-03"),
    (-23.563, -46.699, 0.9, "hortifruti",  "2026-06-03"),
    (-23.562, -46.698, 0.5, "hortifruti",  "2026-06-04"),
    (-23.554, -46.662, 0.7, "gastronomia", "2026-06-04"),
    (-23.556, -46.664, 0.6, "gastronomia", "2026-06-05"),
    (-23.553, -46.661, 0.8, "colecionavel","2026-06-05"),
    (-23.547, -46.683, 0.5, "artesanal",   "2026-06-06"),
    (-23.552, -46.689, 0.6, "gastronomia", "2026-06-06"),
]
cursor.executemany(
    "INSERT INTO solicitacoes (lat, lng, raio_km, categoria, data) VALUES (?,?,?,?,?)",
    solicitacoes
)
conn.commit()
print(f"  ✔  {len(solicitacoes)} solicitações de feira inseridas")


# ══════════════════════════════════════════════════════════════════════
# PASSO 2 — ANÁLISE COM PANDAS
# ══════════════════════════════════════════════════════════════════════
titulo("PASSO 2 · ANÁLISE DE DADOS — Pandas")

passo("Carregando dados do banco com Pandas...")
df = pd.read_sql("SELECT * FROM solicitacoes", conn)
print(df.to_string(index=False))

passo("Análise por categoria:")
por_cat = df.groupby("categoria").size().sort_values(ascending=False)
for cat, n in por_cat.items():
    print(f"  {cat:<15} → {n} solicitações")

passo("Estatísticas do raio de caminhada solicitado:")
print(f"  Raio médio : {df['raio_km'].mean():.2f} km")
print(f"  Raio mínimo: {df['raio_km'].min():.2f} km")
print(f"  Raio máximo: {df['raio_km'].max():.2f} km")

passo("Distribuição por dia:")
por_data = df.groupby("data").size()
for data, n in por_data.items():
    print(f"  {data} → {n} pedido(s)")


# ══════════════════════════════════════════════════════════════════════
# PASSO 3 — ALGORITMO DE SOBREPOSIÇÃO DE RAIOS
# ══════════════════════════════════════════════════════════════════════
titulo("PASSO 3 · ALGORITMO — Sobreposição de Raios (Haversine)")

def distancia_km(lat1, lng1, lat2, lng2):
    """Distância entre dois pontos geográficos — fórmula de Haversine."""
    R = 6371
    d_lat = math.radians(lat2 - lat1)
    d_lng = math.radians(lng2 - lng1)
    a = (math.sin(d_lat / 2) ** 2 +
         math.cos(math.radians(lat1)) *
         math.cos(math.radians(lat2)) *
         math.sin(d_lng / 2) ** 2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

def calcular_indice_demanda(registros):
    resultado = []
    for i, s1 in enumerate(registros):
        votos = 0
        for j, s2 in enumerate(registros):
            if i != j:
                dist = distancia_km(s1["lat"], s1["lng"], s2["lat"], s2["lng"])
                if dist <= (s1["raio_km"] + s2["raio_km"]):
                    votos += 1
        resultado.append({**s1, "votos": votos})
    return resultado

pedidos = df[["lat","lng","raio_km","categoria"]].to_dict("records")
indice  = calcular_indice_demanda(pedidos)

passo("Índice de demanda calculado — sobreposições por ponto:")
for item in sorted(indice, key=lambda x: -x["votos"])[:6]:
    print(f"  ({item['lat']:.3f}, {item['lng']:.3f})"
          f"  raio={item['raio_km']}km"
          f"  [{item['categoria']}]"
          f"  → {item['votos']} sobreposição(ões)")


# ══════════════════════════════════════════════════════════════════════
# PASSO 4 — MACHINE LEARNING — KMeans
# ══════════════════════════════════════════════════════════════════════
titulo("PASSO 4 · MACHINE LEARNING — KMeans (k=3)")

passo("Treinando modelo KMeans com as coordenadas das solicitações...")
coordenadas = df[["lat","lng"]].values
modelo      = KMeans(n_clusters=3, random_state=42, n_init=10)
df["zona"]  = modelo.fit_predict(coordenadas)
print("  ✔  Modelo treinado!")

passo("Zonas de alta demanda identificadas:")
for i in range(3):
    zona   = df[df["zona"] == i]
    centro = modelo.cluster_centers_[i]
    cat    = zona["categoria"].mode()[0]
    print(f"\n  Zona {i+1}:")
    print(f"    Centroide     : lat={centro[0]:.4f}, lng={centro[1]:.4f}")
    print(f"    Solicitações  : {len(zona)}")
    print(f"    Categoria top : {cat}")

passo("Exportando zonas para JSON (consumo pelo frontend React)...")
zonas_json = []
for i in range(3):
    zona   = df[df["zona"] == i]
    centro = modelo.cluster_centers_[i]
    zonas_json.append({
        "zona": i + 1,
        "lat": round(float(centro[0]), 4),
        "lng": round(float(centro[1]), 4),
        "total": len(zona),
        "categoria_top": zona["categoria"].mode()[0]
    })
with open("zonas_demanda.json", "w") as f:
    json.dump(zonas_json, f, ensure_ascii=False, indent=2)
print("  ✔  zonas_demanda.json gerado:")
print(json.dumps(zonas_json, ensure_ascii=False, indent=4))


# ══════════════════════════════════════════════════════════════════════
# PASSO 5 — VISUALIZAÇÕES COM MATPLOTLIB
# ══════════════════════════════════════════════════════════════════════
titulo("PASSO 5 · VISUALIZAÇÃO — Matplotlib (4 gráficos)")
passo("Gerando os 4 gráficos analíticos do FeirApp...")

fig, axes = plt.subplots(2, 2, figsize=(13, 9))
fig.suptitle("FeirApp — Painel Analítico de Demanda", fontsize=14, fontweight='bold', y=1.01)

# ── Gráfico 1: Barras por categoria ──────────────────────────────────
ax1    = axes[0, 0]
cats   = df.groupby("categoria").size().sort_values()
cores1 = ['#8E44AD','#27AE60','#E67E22','#48A111','#2980B9'][:len(cats)]
ax1.barh(cats.index, cats.values, color=cores1, height=0.55)
for i, (idx, val) in enumerate(cats.items()):
    ax1.text(val + 0.05, i, str(val), va='center', fontsize=9, fontweight='bold')
ax1.set_title("Solicitações por Categoria", fontsize=11, pad=6)
ax1.set_xlabel("Nº de Solicitações")
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)

# ── Gráfico 2: KMeans scatter ─────────────────────────────────────────
ax2    = axes[0, 1]
cores2 = ['#48A111', '#E67E22', '#1A1AE6']
nomes2 = ['Zona A', 'Zona B', 'Zona C']
for i in range(3):
    m = df["zona"] == i
    ax2.scatter(df[m]["lng"], df[m]["lat"],
                c=cores2[i], s=60, alpha=0.75, label=nomes2[i])
ax2.scatter(modelo.cluster_centers_[:, 1],
            modelo.cluster_centers_[:, 0],
            c='black', marker='X', s=160, zorder=6, label='Centroide')
ax2.set_title("Zonas KMeans (k=3)", fontsize=11, pad=6)
ax2.set_xlabel("Longitude"); ax2.set_ylabel("Latitude")
ax2.legend(fontsize=8)
ax2.spines['top'].set_visible(False); ax2.spines['right'].set_visible(False)

# ── Gráfico 3: Crescimento projetado ─────────────────────────────────
ax3   = axes[1, 0]
meses = ['Jan','Fev','Mar','Abr','Mai','Jun']
sol   = [34, 58, 89, 120, 165, 210]
mer   = [12, 19, 28, 38,  51,  67]
ax3b  = ax3.twinx()
ax3.plot(meses, sol, 'o-', color='#1A1AE6', lw=2.2, ms=7, label='Solicitações')
ax3b.plot(meses, mer, 's--', color='#48A111', lw=2, ms=6, label='Mercadores')
ax3.set_ylabel('Solicitações', color='#1A1AE6', fontsize=9)
ax3b.set_ylabel('Mercadores', color='#48A111', fontsize=9)
ax3.set_title("Crescimento Projetado (6 meses)", fontsize=11, pad=6)
l1, lb1 = ax3.get_legend_handles_labels()
l2, lb2 = ax3b.get_legend_handles_labels()
ax3.legend(l1+l2, lb1+lb2, fontsize=8, loc='upper left')
ax3.spines['top'].set_visible(False)

# ── Gráfico 4: Pizza por região ───────────────────────────────────────
ax4     = axes[1, 1]
regioes = ['Vila Madalena', 'Pinheiros', 'Consolação', 'Outros']
vals4   = [38, 29, 22, 11]
cores4  = ['#48A111','#1A1AE6','#E67E22','#AAAAAA']
wedges, texts, auto = ax4.pie(
    vals4, labels=regioes, autopct='%1.0f%%',
    explode=(0.04,0.04,0.04,0), colors=cores4, startangle=90,
    textprops={'fontsize': 9})
for a in auto:
    a.set_fontsize(9); a.set_fontweight('bold'); a.set_color('white')
ax4.set_title("Demanda por Região (%)", fontsize=11, pad=6)

plt.tight_layout()
plt.savefig("feirapp_painel.png", dpi=150, bbox_inches='tight')
print("  ✔  feirapp_painel.png salvo!")
plt.show()

conn.close()

titulo("DEMO CONCLUÍDA")
print("""
  Tecnologias utilizadas:
  ┌─────────────────────┬───────────────────────────────────────────┐
  │ Disciplina          │ Aplicação no FeirApp                      │
  ├─────────────────────┼───────────────────────────────────────────┤
  │ Python              │ Script principal, lógica e integração      │
  │ Banco de Dados      │ SQLite — 5 tabelas, sem servidor           │
  │ Ciência de Dados    │ Pandas — análise, agrupamento, estatísticas│
  │ Machine Learning    │ KMeans — zonas de demanda geográfica       │
  │ Algoritmos          │ Haversine — sobreposição de raios          │
  └─────────────────────┴───────────────────────────────────────────┘

  Frontend: React 18 + Leaflet (mapa interativo, heatmap, pins)
  Deploy: Vercel — https://feirapp-poc.vercel.app
""")
