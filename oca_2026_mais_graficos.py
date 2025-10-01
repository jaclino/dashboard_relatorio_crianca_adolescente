import streamlit as st
import pandas as pd
import plotly.express as px

# --- Configuração da Página ---
st.set_page_config(
    page_title="Dashboard OCA - PMC",
    page_icon="📊",
    layout="wide",
)

# --- Carregamento dos dados ---
df = pd.read_excel(
    "OCA_2026_2029.xlsx",
    dtype={
        "Cód. Acao": str,
        "Programa": str,
        "Fonte": str,
        "Função": str,
        "Subfunção": str
    }
)

# Garantindo que colunas importantes sejam texto
for col in ["Cód. Acao", "Programa", "Fonte", "Função", "Subfunção"]:
    if col in df.columns:
        df[col] = df[col].astype(str)

# --- Barra Lateral (Filtros) ---
st.sidebar.header("🔍 Filtros")

anos_disponiveis = sorted(df["Ano"].unique())
anos_selecionados = st.sidebar.multiselect("Ano", anos_disponiveis, default=[2026])

programas_disponiveis = sorted(df["Descrição Tipo"].unique())
programas_selecionados = st.sidebar.multiselect("Descrição Tipo", programas_disponiveis, default=programas_disponiveis)

orgaos_disponiveis = sorted(df["Órgão"].unique())
orgaos_selecionados = st.sidebar.multiselect("Órgão", orgaos_disponiveis, default=orgaos_disponiveis)

# acoes_disponiveis = sorted(df["Cód. Acao"].unique())
# acoes_selecionadas = st.sidebar.multiselect("Cód. Acao", acoes_disponiveis, default=acoes_disponiveis)

# --- Filtragem ---
df_filtrado = df[
    (df["Ano"].isin(anos_selecionados)) &
    (df["Descrição Tipo"].isin(programas_selecionados)) &
    (df["Órgão"].isin(orgaos_selecionados)) 
    # (df["Cód. Acao"].isin(acoes_selecionadas))
]

st.title("📊 Dashboard Orçamento da Criança e Adolescente - PMC")
st.markdown("Visualize os valores **Orçados (OCA)** por diferentes dimensões: Ano, Programa, Órgão e Ação.")

# --- KPIs ---
col1, col2, col3 = st.columns(3)

if not df_filtrado.empty:
    total_orcado = df_filtrado["OCA"].sum()
    total_registros = df_filtrado.shape[0]
    acao_mais_frequente = df_filtrado["Cód. Acao"].mode().iloc[0]
else:
    total_orcado, total_registros, acao_mais_frequente = 0, 0, "-"

col1.metric("💰 Total Orçado", f"R$ {total_orcado:,.2f}".replace(",", "."))
col2.metric("📑 Total de Registros", f"{total_registros:,}".replace(",", "."))
col3.metric("🏷️ Ação mais Frequente", acao_mais_frequente)

st.markdown("---")

# --- Layout dos gráficos ---
graf1, graf2 = st.columns(2)
graf3, graf4 = st.columns(2)

# 1. Gráfico de Barras (Top 10 Órgãos)
with graf1:
    if not df_filtrado.empty:
        top_orgaos = df_filtrado.groupby("Órgão")["OCA"].mean().nlargest(10).reset_index()
        fig1 = px.bar(
            top_orgaos,
            x="OCA",
            y="Órgão",
            orientation="h",
            title="🏛️ Top 10 Órgãos por Orçado Médio",
            labels={"OCA": "Orçado Médio (R$)", "Órgão": ""}
        )
        st.plotly_chart(fig1, use_container_width=True)

# 2. Gráfico de Pizza (Distribuição por Programa)
with graf2:
    if not df_filtrado.empty:
        fig2 = px.pie(
            df_filtrado,
            names="Descrição Tipo",
            values="OCA",
            title="📌 Distribuição do Orçado por Programa"
        )
        fig2.update_traces(textinfo="percent+label")
        st.plotly_chart(fig2, use_container_width=True)

# 3. Gráfico de Linha (Evolução ao longo dos anos)
with graf3:
    if not df_filtrado.empty:
        fig3 = px.line(
            df_filtrado.groupby("Ano")["OCA"].sum().reset_index(),
            x="Ano",
            y="OCA",
            markers=True,
            title="📈 Evolução do Orçado por Ano"
        )
        st.plotly_chart(fig3, use_container_width=True)

# 4. Treemap (Órgão → Programa → Cód. Ação)
with graf4:
    if not df_filtrado.empty:
        fig4 = px.treemap(
            df_filtrado,
            path=["Descrição Tipo", "Desc. Ação"],
            values="OCA",
            title="🌳 Orçado por Órgão > Programa > Ação"
        )
        st.plotly_chart(fig4, use_container_width=True)

st.markdown("---")

# --- Tabela Final ---
st.subheader("📑 Dados Detalhados")
colunas_disponiveis = list(df_filtrado.columns)
colunas_selecionadas = st.multiselect(
    "Selecione as colunas que deseja visualizar:",
    colunas_disponiveis,
    default=["Ano", "Órgão", "Programa", "Cód. Acao", "OCA"]  # padrão
)
st.dataframe(df_filtrado[colunas_selecionadas])
