import streamlit as st
import pandas as pd
import plotly.express as px

# --- Configuração da Página ---
st.set_page_config(
    page_title="Dashboard do Orçamento da Criança e Adolescentes PMC - Anos 2026 e 2029",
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

# # Converte campos importantes para texto
# for col in ["Cód. Acao", "Programa", "Fonte", "Função", "Subfunção"]:
#     if col in df.columns:
#         df[col] = df[col].astype(str)

# --- Barra Lateral (Filtros) ---
st.sidebar.header("🔍 Filtros")

# Filtro de Ano
anos_disponiveis = sorted(df['Ano'].unique())
anos_selecionados = st.sidebar.multiselect("Ano", anos_disponiveis, default=anos_disponiveis)

# Filtro de Descrição Tipo
programas_disponiveis = sorted(df['Descrição Tipo'].unique())
programas_selecionados = st.sidebar.multiselect("Descrição Tipo", programas_disponiveis, default=programas_disponiveis)

# Filtro de Órgão
orgaos_disponiveis = sorted(df['Órgão'].unique())
orgaos_selecionados = st.sidebar.multiselect("Órgão", orgaos_disponiveis, default=orgaos_disponiveis)

# Filtro de Cód. Ação
acoes_oca_disponiveis = sorted(df['Cód. Acao'].unique())
acoes_oca_selecionadas = st.sidebar.multiselect("Cód. Acao", acoes_oca_disponiveis, default=acoes_oca_disponiveis)

# --- Filtragem do DataFrame ---
df_filtrado = df[
    (df['Ano'].isin(anos_selecionados)) &
    (df['Descrição Tipo'].isin(programas_selecionados)) &
    (df['Órgão'].isin(orgaos_selecionados)) &
    (df['Cód. Acao'].isin(acoes_oca_selecionadas))
]

# --- Conteúdo Principal ---
st.title("🎲 Dashboard de Análise dos valores Orçados e Liquidados")
st.markdown("Explore os dados dos valores Orçados e Liquidados nos últimos anos. Utilize os filtros à esquerda para refinar sua análise.")

# --- Métricas ---
st.subheader("Métricas gerais (Orçado em R$)")

if not df_filtrado.empty:
    total_orcado = df_filtrado['OCA'].sum()
    total_registros = df_filtrado.shape[0]
    dotacoes_mode = df_filtrado["Cód. Acao"].mode()
    dotacoes_mais_frequente = dotacoes_mode.iloc[0] if not dotacoes_mode.empty else "-"
else:
    total_orcado, total_registros, dotacoes_mais_frequente = 0, 0, "-"

col1, col2, col3 = st.columns(3)
col1.metric("Total Orçado", f"R$ {total_orcado:,.2f}".replace(",", "."))
col2.metric("Total de registros", f"{total_registros:,}".replace(",", "."))
col3.metric("Dotações mais frequentes", dotacoes_mais_frequente)

st.markdown("---")

# --- Gráficos ---
st.subheader("Gráficos")

col_graf1, col_graf2 = st.columns(2)

# Gráfico de barras (Top 10 órgãos)
with col_graf1:
    if not df_filtrado.empty:
        top_orgaos = df_filtrado.groupby('Órgão')['OCA'].mean().nlargest(10).sort_values(ascending=True).reset_index()
        grafico_orgaos = px.bar(
            top_orgaos,
            x='OCA',
            y='Órgão',
            orientation='h',
            title="Top 10 órgãos por orçado médio",
            labels={'OCA': 'Média do Orçado (R$)', 'Órgão': ''}
        )
        grafico_orgaos.update_layout(title_x=0.1, yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(grafico_orgaos, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de órgãos.")

# Gráfico de Pizza (Distribuição por Programa)
with col_graf2:
    if not df_filtrado.empty:
        grafico_pizza = px.pie(
            df_filtrado,
            names="Descrição Tipo",
            values="OCA",
            title="Distribuição do Orçado por Programa"
        )
        grafico_pizza.update_traces(textinfo='percent+label')
        st.plotly_chart(grafico_pizza, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de pizza.")

st.markdown("---")

# --- Tabela de Dados Detalhados ---
st.subheader("📑 Dados Detalhados")

# Seleção de colunas para exibição
colunas_disponiveis = list(df_filtrado.columns)
colunas_selecionadas = st.multiselect("Selecione as colunas que deseja visualizar:", colunas_disponiveis, default=["Descrição Tipo", "Descrição Area", "Ex/NEX","OCA"])

st.dataframe(df_filtrado[colunas_selecionadas])
