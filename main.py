import os
import pandas as pd
import plotly.express as px
import streamlit as st
from analysis import prepare, select_period, summarize, METRICS, DAILY

SOURCE_URL = "https://raw.githubusercontent.com/wcota/covid19br/master/cases-brazil-states.csv"
SOURCE = os.environ.get("COVID_DATA_SOURCE", SOURCE_URL)
st.set_page_config(page_title="COVID-19 Brasil | Análise de dados", page_icon="📊", layout="wide")

@st.cache_data(ttl=3600, show_spinner="Carregando base pública...")
def load_data():
    return prepare(pd.read_csv(SOURCE))

st.title("COVID-19 no Brasil")
st.caption("Projeto exploratório de portfólio | Séries temporais por unidade federativa")
st.markdown("Compare indicadores, investigue tendências e confira a cobertura dos dados.")

try:
    data, quality = load_data()
except Exception as exc:
    st.error("Não foi possível carregar ou validar a base. Confira a conexão e a fonte.")
    st.caption(str(exc))
    st.stop()

if data.empty:
    st.warning("A fonte não contém registros válidos.")
    st.stop()

states = sorted(data["state"].unique())
selected = st.sidebar.multiselect("Unidades federativas", states, default=["SP"] if "SP" in states else states[:1])
metric = st.sidebar.selectbox("Indicador", list(METRICS), format_func=METRICS.get)
first, last = data["date"].min().date(), data["date"].max().date()
period = st.sidebar.date_input("Período", (first, last), min_value=first, max_value=last)
if not selected or len(period) != 2:
    st.info("Selecione pelo menos uma UF e um intervalo completo.")
    st.stop()

filtered = select_period(data, selected, *period)
if filtered.empty:
    st.warning("Não há registros no recorte selecionado.")
    st.stop()

summary = summarize(filtered, metric)
observed = int(filtered[metric].notna().sum())
a, b, c = st.columns(3)
a.metric("UFs com registros", filtered["state"].nunique())
b.metric("Observações válidas", f"{observed:,}".replace(",", "."))
c.metric("Dias no recorte", (period[1] - period[0]).days + 1)

st.subheader(METRICS[metric])
if not observed:
    st.warning("Não há valores disponíveis para este indicador no período.")
else:
    fig = px.line(filtered, x="date", y=metric, color="state",
                  labels={"date": "Data", metric: METRICS[metric], "state": "UF"},
                  template="plotly_white")
    fig.update_traces(connectgaps=False)
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Resumo por UF")
st.caption("Soma dos valores diários observados (não implica cobertura completa)." if metric in DAILY
           else "Último valor acumulado disponível por UF no período; confira a data antes de comparar.")
st.dataframe(summary, use_container_width=True, hide_index=True)
st.download_button("Exportar dados filtrados (CSV)", filtered.to_csv(index=False).encode("utf-8-sig"),
                   file_name="covid19_recorte.csv", mime="text/csv")

with st.expander("Qualidade dos dados e metodologia"):
    st.json(quality)
    st.write("Datas inválidas e agregados fora das 27 UFs são excluídos. Duplicatas exatas são removidas. "
             "Conflitos entre UF e data interrompem o processamento. Ausências não são preenchidas com zero. "
             "Valores negativos podem refletir revisões de notificação.")
    st.write("Totais diários somam somente registros observados; não extrapolam lacunas. "
             "Indicadores acumulados usam a última observação disponível.")
if SOURCE != SOURCE_URL:
    st.caption("Modo reprodução: arquivo de origem local configurado para esta execução.")
st.caption("Fonte: [wcota/covid19br](https://github.com/wcota/covid19br). "
           "A cobertura depende da fonte. Este projeto não é uma ferramenta oficial de vigilância.")
