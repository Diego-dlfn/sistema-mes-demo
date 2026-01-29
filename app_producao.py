import streamlit as st
import pandas as pd
from datetime import datetime

# --- 1. CONFIGURAÇÃO PREMIUM ---
st.set_page_config(
    page_title="MES Pro | Gestão Industrial",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CSS HACK (Visual Limpo) ---
hide_st_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            </style>
            """
st.markdown(hide_st_style, unsafe_allow_html=True)

# --- 2. MEMÓRIA DO SISTEMA (A VOLTA DO BANCO DE DADOS) ---
if 'historico' not in st.session_state:
    st.session_state['historico'] = []

# --- 3. LÓGICA DE CÁLCULO ---
def calcular_oee(tempo_disp, tempo_parada, prod_total, refugos, ciclo):
    tempo_op = tempo_disp - tempo_parada
    disp = (tempo_op / tempo_disp) * 100 if tempo_disp > 0 else 0
    pecas_boas = prod_total - refugos
    qual = (pecas_boas / prod_total) * 100 if prod_total > 0 else 0
    prod_teorica = (tempo_op * 60) / ciclo if ciclo > 0 else 0
    perf = (prod_total / prod_teorica) * 100 if prod_teorica > 0 else 0
    oee = (disp/100) * (qual/100) * (perf/100) * 100
    return round(oee, 1), round(disp, 1), round(qual, 1), round(perf, 1)

# --- 4. INTERFACE VISUAL ---

# Sidebar
with st.sidebar:
    st.title("🏭 MES PRO v3.0")
    st.markdown("---")
    st.subheader("⚙️ Configuração")
    operador = st.text_input("ID do Operador", placeholder="Ex: OP-045")
    turno = st.selectbox("Selecione o Turno", ["Manhã (06h-14h)", "Tarde (14h-22h)", "Noite (22h-06h)"])
    st.info("💡 Dica: Dados são salvos temporariamente na sessão.")

# Cabeçalho
col_header1, col_header2 = st.columns([3, 1])
with col_header1:
    st.title(f"Painel de Controle - Célula 01")
    st.markdown(f"**Operador:** {operador if operador else '---'} | **Data:** {datetime.now().strftime('%d/%m/%Y')}")

# Área de Inputs
with st.container():
    st.markdown("### 📝 Registro de Produção")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        prod = st.number_input("Prod. Total", min_value=0, step=1)
    with c2:
        refugo = st.number_input("Refugos (NG)", min_value=0, step=1)
    with c3:
        parada = st.number_input("Paradas (min)", min_value=0, step=1)
    with c4:
        ciclo = st.number_input("Ciclo (seg)", value=12.0)

    # Botão de Ação
    if st.button("🚀 PROCESSAR E SALVAR", type="primary", use_container_width=True):
        if refugo > prod:
            st.error("🚨 ERRO: Refugo maior que produção total!")
        else:
            # Cálculo
            oee, disp, qual, perf = calcular_oee(480, parada, prod, refugo, ciclo)
            
            # --- SALVANDO NO HISTÓRICO (A parte que faltava) ---
            registro = {
                "Horário": datetime.now().strftime("%H:%M:%S"),
                "Operador": operador,
                "Turno": turno,
                "Produção": prod,
                "Refugo": refugo,
                "Parada (min)": parada,
                "OEE (%)": oee,
                "Disponibilidade (%)": disp,
                "Qualidade (%)": qual,
                "Performance (%)": perf
            }
            st.session_state['historico'].append(registro)
            
            st.success("✅ Dados registrados com sucesso!")
            
            # Dashboard Visual
            st.markdown("---")
            st.subheader("📊 Indicadores da Última Hora")
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("OEE GLOBAL", f"{oee}%", delta=f"{round(oee-85, 1)}%")
            k2.metric("Disponibilidade", f"{disp}%")
            k3.metric("Qualidade", f"{qual}%")
            k4.metric("Performance", f"{perf}%")
            st.progress(int(oee) if oee < 100 else 100)

# --- 5. ÁREA DE DADOS E EXPORTAÇÃO (O Retorno) ---
if st.session_state['historico']:
    st.markdown("---")
    st.subheader("📂 Histórico de Apontamentos")
    
    # Transformar lista em Tabela (DataFrame)
    df = pd.DataFrame(st.session_state['historico'])
    
    # Mostrar Tabela
    st.dataframe(df, use_container_width=True)
    
    # Botão de Download
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Baixar Relatório em Excel (CSV)",
        data=csv,
        file_name=f"producao_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv",
        type="secondary" # Botão cinza para não confundir com o principal
    )