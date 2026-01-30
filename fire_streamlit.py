import streamlit as st
import ee
import geemap.foliumap as geemap
#import geemap
from datetime import date

# Autenticação e Inicialização do Earth Engine
# Nota: Você precisará de uma conta no Google Earth Engine
try:
    ee.Initialize(project="ee-passeionamatamapas")
except Exception as e:
    ee.Authenticate()
    ee.Initialize(project="ee-passeionamatamapas")

st.title("🔥 Monitoramento de Severidade de Incêndios")
st.markdown("Cálculo do dNBR (Delta Normalized Burn Ratio) usando Sentinel-2.")

# --- BARRA LATERAL: ENTRADA DE DADOS ---
st.sidebar.header("Configurações da Análise")

# 1. Localização (Coordenadas)
lat = st.sidebar.number_input("Latitude", value=-15.7938, format="%.4f")
lon = st.sidebar.number_input("Longitude", value=-47.8828, format="%.4f")
point = ee.Geometry.Point([lon, lat])

# 2. Datas (Antes e Depois do Incêndio)
col1, col2 = st.sidebar.columns(2)
pre_fire_start = col1.date_input("Início Pré-Fogo", date(2023, 5, 1))
pre_fire_end = col2.date_input("Fim Pré-Fogo", date(2023, 6, 1))

post_fire_start = col1.date_input("Início Pós-Fogo", date(2023, 9, 1))
post_fire_end = col2.date_input("Fim Pós-Fogo", date(2023, 10, 1))

# --- PROCESSAMENTO DOS DADOS ---
def get_s2_collection(start, end, area):
    return (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
            .filterBounds(area)
            .filterDate(str(start), str(end))
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
            .median())

if st.sidebar.button("Gerar Mapa de Severidade"):
    # Buscar imagens
    pre_image = get_s2_collection(pre_fire_start, pre_fire_end, point)
    post_image = get_s2_collection(post_fire_start, post_fire_end, point)

    # Cálculo do NBR (B8 = NIR, B12 = SWIR2)
    # NBR = (NIR - SWIR2) / (NIR + SWIR2)
    nbr_pre = pre_image.normalizedDifference(['B8', 'B12'])
    nbr_post = post_image.normalizedDifference(['B8', 'B12'])

    # Cálculo do dNBR (Diferença de NBR)
    dnbr = nbr_pre.subtract(nbr_post)

    # --- VISUALIZAÇÃO ---
    Map = geemap.Map(center=[lat, lon], zoom=12)
    
    # Parâmetros de cores para severidade
    dnbr_viz = {
        'min': -0.1, 
        'max': 0.66, 
        'palette': ['#7a8737', '#acbe4d', '#0ae042', '#fff70b', '#ffaf38', '#ff641b', '#a41fd6']
    }

    Map.addLayer(pre_image, {'bands': ['B4', 'B3', 'B2'], 'max': 3000}, "Imagem Pré-Fogo")
    Map.addLayer(post_image, {'bands': ['B4', 'B3', 'B2'], 'max': 3000}, "Imagem Pós-Fogo")
    Map.addLayer(dnbr, dnbr_viz, "Severidade (dNBR)")
    
    Map.to_streamlit(height=600)
    st.success("Mapa gerado com sucesso!")
