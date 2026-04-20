import streamlit as st
import pandas as pd
import plotly.express as px

# Configuración de la página
st.set_page_config(page_title="NASA POWER - Agro Analytics", layout="wide")

# Carga de datos
@st.cache_data
def load_data():
    df = pd.read_csv('clima_dataset_final.csv')
    df['DATE'] = pd.to_datetime(df['DATE'])
    return df

df = load_data()

# Título y Descripción
st.title("🛰️ NASA POWER: Visualizador de Variables Exógenas")
st.markdown("Dashboard para el análisis de resiliencia en PYMEs agroindustriales.")

# Filtros en la barra lateral
st.sidebar.header("Configuración de Filtros")
dept = st.sidebar.selectbox("Seleccione Departamento", sorted(df['departamento'].unique()))
df_dept = df[df['departamento'] == dept]

prov = st.sidebar.selectbox("Seleccione Provincia", sorted(df_dept['provincia'].unique()))
df_final = df_dept[df_dept['provincia'] == prov].sort_values('DATE')

# 1. Métricas Principales
m1, m2, m3, m4 = st.columns(4)
m1.metric("Temperatura Media (T2M)", f"{df_final['T2M'].mean():.2f} °C")
m2.metric("Precipitación Max", f"{df_final['PRECTOTCORR'].max():.2f} mm/d")
m3.metric("Humedad Relativa", f"{df_final['RH2M'].mean():.2f} %")
m4.metric("Velocidad Viento", f"{df_final['WS2M'].mean():.2f} m/s")

# 2. Mapa y Gráfico Principal
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("📍 Ubicación Geográfica")
    if 'latitud' in df_final.columns:
        # Streamlit requiere específicamente los nombres 'lat' y 'lon' (o latitude/longitude en inglés)
        df_map = df_final[['latitud', 'longitud']].drop_duplicates().rename(columns={'latitud': 'lat', 'longitud': 'lon'})
        st.map(df_map)
    else:
        st.info("Coordenadas no disponibles en este dataframe filtrado.")

with col2:
    st.subheader("📈 Evolución Temporal Multivariante")
    var_selected = st.multiselect("Parámetros a visualizar", 
                                  ['T2M', 'PRECTOTCORR', 'RH2M', 'WS2M'], 
                                  default=['T2M', 'PRECTOTCORR'])
    
    fig = px.line(df_final, x='DATE', y=var_selected, 
                  title=f"Serie de Tiempo: {prov}",
                  template="plotly_dark")
    st.plotly_chart(fig, use_container_width=True)

# 3. Análisis de Estacionalidad (Seno/Coseno)
st.subheader("🔄 Features del Modelo LSTM (Ciclicidad)")
c1, c2 = st.columns(2)
with c1:
    fig_sin = px.scatter(df_final, x='DATE', y='month_sin', title="Feature: Month SIN", color_discrete_sequence=['#ff4b4b'])
    st.plotly_chart(fig_sin, use_container_width=True)
with c2:
    fig_cos = px.scatter(df_final, x='DATE', y='month_cos', title="Feature: Month COS", color_discrete_sequence=['#0068c9'])
    st.plotly_chart(fig_cos, use_container_width=True)

st.divider()
st.caption("Data source: NASA/POWER | Desarrollado para Tesis: LSTM+Attention with XAI")
