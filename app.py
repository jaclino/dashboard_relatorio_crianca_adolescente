import streamlit as st
import pandas as pd
import plotly.express as px

# --- Configuração da Página ---
# Define o título da página, o ícone e o layout para ocupar a largura inteira.
st.set_page_config(
    page_title="Dashboard do Orçamento da Criança e Adolescentes PMC - Anos2022 e 2025",
    page_icon="📊",
    layout="wide",
)

# --- Carregamento dos dados ---
df = pd.read_excel('https://mid.curitiba.pr.gov.br/2025/00461800.xlsx',sheet_name='Origem dos dados OCA SGP')

# --- Barra Lateral (Filtros) ---
st.sidebar.header("🔍 Filtros")

# Filtro de Ano
anos_disponiveis = sorted(df['Ano'].unique())
anos_selecionados = st.sidebar.multiselect("Ano", anos_disponiveis, default=anos_disponiveis)

# Filtro de Senioridade
programas_disponiveis = sorted(df['Descrição Tipo'].unique())
programas_selecionados = st.sidebar.multiselect("Descrição Tipo", programas_disponiveis, default=programas_disponiveis)

# Filtro por Tipo de Contrato
orgaos_selecionados = sorted(df['Órgão'].unique())
orgaos_selecionados = st.sidebar.multiselect("Tipo de Órgão", orgaos_selecionados, default=orgaos_selecionados)

# Filtro por Tamanho da Empresa
acoes_oca_disponiveis = sorted(df['Cód. Acao'].unique())
acoes_oca_selecionadas = st.sidebar.multiselect("Cód. Acao", acoes_oca_disponiveis, default=acoes_oca_disponiveis)

# --- Filtragem do DataFrame ---
# O dataframe principal é filtrado com base nas seleções feitas na barra lateral.
df_filtrado = df[
    (df['Ano'].isin(anos_selecionados)) &
    (df['Descrição Tipo'].isin(programas_selecionados)) &
    (df['Órgão'].isin(orgaos_selecionados)) &
    (df['Cód. Acao'].isin(acoes_oca_selecionadas))
]

# --- Conteúdo Principal ---
st.title("🎲 Dashboard de Análise dos valores Orçados e Liquidados")
st.markdown("Explore os dados dos valores Orçados e Liquidados nos últimos anos. Utilize os filtros à esquerda para refinar sua análise.")

# --- Métricas Principais (KPIs) ---
st.subheader("Métricas gerais (Orçado em R$)")

if not df_filtrado.empty:
    total_orcado = df_filtrado['OCA_ORCADO'].sum()
    total_liquidado = df_filtrado['Valor Liquidado'].max()
    total_registros = df_filtrado.shape[0]
    dotacoes_mais_frequente = df_filtrado["Cód. Acao"].mode()[0]
else:
    total_orcado, total_liquidado, total_registros, dotacoes_mais_frequente = 0, 0, 0, ""

# Força formatação no padrão americano (ponto decimal, vírgula para milhar)
import locale
locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')
col1, col2, col3, col4 = st.columns(4)
# Exibe com separador de milhar como ponto (substitui vírgula por ponto)
col1.metric("Total Orçado", f"R$ {total_orcado:,.2f}".replace(",", "."))
col2.metric("Total Liquidado", f"R$ {total_liquidado:,.2f}".replace(",", "."))
col3.metric("Total de registros", f"{total_registros:,}".replace(",", "."))
col4.metric("Dotações mais frequentes", dotacoes_mais_frequente)

st.markdown("---")

# --- Análises Visuais com Plotly ---
st.subheader("Gráficos")

col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    if not df_filtrado.empty:
        top_cargos = df_filtrado.groupby('Órgão')['OCA_ORCADO'].mean().nlargest(10).sort_values(ascending=True).reset_index()
        grafico_orgaos = px.bar(
            top_cargos,
            x='OCA_ORCADO',
            y='Órgão',
            orientation='h',
            title="Top 10 órgãos por orçado médio",
            labels={'OCA_ORCADO': 'Soma por órgão do orçado médio (OCA_ORCADO)', 'Órgão': ''}
        )
        grafico_orgaos.update_layout(title_x=0.1, yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(grafico_orgaos, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de cargos.")

with col_graf2:
    if not df_filtrado.empty:
        grafico_hist = px.histogram(
            df_filtrado,
            x='Valor Liquidado',
            nbins=30,
            title="Distribuição dos valores anuais",
            labels={'Liquidado': 'Faixa salarial (USD)', 'count': ''}
        )
        grafico_hist.update_layout(title_x=0.1)
        st.plotly_chart(grafico_hist, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de distribuição.")

col_graf3, col_graf4 = st.columns(2)

with col_graf3:
    if not df_filtrado.empty:
        # Agrupa pela descrição e soma os valores orçados
        soma_orcado = df_filtrado.groupby('Descrição Tipo', as_index=False)['OCA_ORCADO'].sum()

        grafico_soma_orcado = px.pie( # Grafico Piza
            soma_orcado,
            names='Descrição Tipo',
            values='OCA_ORCADO',
            title='Valores Orçados por Eixo',
            hole=0.5
        )

        grafico_soma_orcado.update_traces(textinfo='percent+label')
        grafico_soma_orcado.update_layout(title_x=0.1)
        st.plotly_chart(grafico_soma_orcado, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico dos tipos de trabalho.")


with col_graf4:
    if not df_filtrado.empty:
        # Agrupa pela descrição e soma os valores orçados
        soma_liquidado = df_filtrado.groupby('Descrição Tipo', as_index=False)['Valor Liquidado'].sum()

        grafico_soma_liquidado = px.pie( # Grafico Piza
            soma_liquidado,
            names='Descrição Tipo',
            values='Valor Liquidado',
            title='Valores Liquidados por Eixo',
            hole=0.5
        )

        grafico_soma_liquidado.update_traces(textinfo='percent+label')
        grafico_soma_liquidado.update_layout(title_x=0.1)
        st.plotly_chart(grafico_soma_liquidado, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico dos tipos de trabalho.")

# --- Tabela de Dados Detalhados ---
st.subheader("Dados Detalhados")
st.dataframe(df_filtrado)