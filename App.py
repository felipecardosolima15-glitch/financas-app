import streamlit as st
import pandas as pd
import os
from datetime import datetime
import plotly.express as px

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="Finanças Pro", layout="wide", page_icon="💰")

FILE_DB = ("dados_financeiros.csv")

# 1. FUNÇÃO DE CARREGAMENTO
def carregar_dados():
    if os.path.exists(FILE_DB):
        df = pd.read_csv(FILE_DB)
        # Converte para datetime garantindo que erros não quebrem o código
        df["Data_Hora"] = pd.to_datetime(df["Data_Hora"], errors='coerce')
        return df
    return pd.DataFrame(columns=["Data_Hora", "Categoria", "Tipo", "Valor", "Descricao"])

df = carregar_dados()

# 2. BARRA LATERAL (CADASTRO E EDIÇÃO)
st.sidebar.header("📥 Gestão de Dados")
tab_novo, tab_editar = st.sidebar.tabs(["Novo", "Editar"])

with tab_novo:
    with st.form("form_registro", clear_on_submit=True):
        st.write("### Novo Lançamento")
        tipo_input = st.selectbox("Tipo", ["Receita", "Despesa"])
        cat_input = st.selectbox("Categoria", ["Salário", "Alimentação", "Lazer", "Contas", "Transporte", "Outros"])
        valor_input = st.number_input("Valor (R$)", min_value=0.0, format="%.2f")
        desc_input = st.text_input("Descrição")
        
        if st.form_submit_button("Salvar"):
            agora = datetime.now()
            nova_linha = pd.DataFrame([[agora, cat_input, tipo_input, valor_input, desc_input]], 
                                     columns=["Data_Hora", "Categoria", "Tipo", "Valor", "Descricao"])
            df = pd.concat([df, nova_linha], ignore_index=True)
            df.to_csv(FILE_DB, index=False)
            st.rerun()

with tab_editar:
    if not df.empty:
        st.write("### Editar Registro")
        id_edicao = st.number_input("ID do Registro (ver na tabela)", min_value=0, max_value=len(df)-1, step=1)
        
        tipo_ed = st.selectbox("Novo Tipo", ["Receita", "Despesa"], key="tipo_ed")
        cat_ed = st.selectbox("Nova Categoria", ["Salário", "Alimentação", "Lazer", "Contas", "Transporte", "Outros"], key="cat_ed")
        val_ed = st.number_input("Novo Valor (R$)", min_value=0.0, format="%.2f", key="val_ed")
        desc_ed = st.text_input("Nova Descrição", key="desc_ed")

        if st.button("Atualizar Registro"):
            df.at[id_edicao, "Tipo"] = tipo_ed
            df.at[id_edicao, "Categoria"] = cat_ed
            df.at[id_edicao, "Valor"] = val_ed
            df.at[id_edicao, "Descricao"] = desc_ed
            df.at[id_edicao, "Data_Hora"] = datetime.now()
            
            df.to_csv(FILE_DB, index=False)
            st.success("Atualizado com sucesso!")
            st.rerun()
    else:
        st.write("Nenhum dado para editar.")

# 3. DASHBOARD PRINCIPAL
st.title("💰 Controle Financeiro")

# Cálculos
receitas = df[df["Tipo"] == "Receita"]["Valor"].sum()
despesas = df[df["Tipo"] == "Despesa"]["Valor"].sum()
saldo = receitas - despesas

c1, c2, c3 = st.columns(3)
c1.metric("Entradas", f"R$ {receitas:,.2f}")
c2.metric("Saídas", f"R$ {despesas:,.2f}", delta=f"-{despesas:,.2f}", delta_color="inverse")
c3.metric("Saldo Líquido", f"R$ {saldo:,.2f}", delta_color="normal" if saldo >= 0 else "inverse")

st.divider()

if not df.empty:
    col_tab, col_gra = st.columns([1.5, 1])
    
    with col_tab:
        st.subheader("📋 Histórico Detalhado")
        df_display = df.copy()
        # Formata a data para o padrão brasileiro DD/MM/AAAA HH:MM:SS
        df_display["Data e Hora"] = df_display["Data_Hora"].dt.strftime('%d/%m/%Y %H:%M:%S')
        df_display = df_display.reset_index().rename(columns={'index': 'ID'})
        
        cols_ordem = ["ID", "Data e Hora", "Categoria", "Tipo", "Valor", "Descricao"]
        st.dataframe(df_display[cols_ordem].sort_values(by="ID", ascending=False), 
                      use_container_width=True, hide_index=True)

    with col_gra:
        st.subheader("📊 Balanço Atual")
        
        df_grafico = pd.DataFrame({
            "Tipo": ["Receita", "Despesa"],
            "Total": [receitas, despesas]
        })
        
        fig = px.bar(
            df_grafico, 
            x="Tipo", 
            y="Total", 
            color="Tipo",
            color_discrete_map={
                "Receita": "#29b5e8",
                "Despesa": "#FF4B4B"   
            },
            text_auto='.2f'
        )

        fig.update_layout(
            showlegend=False,
            margin=dict(l=20, r=20, t=20, b=20),
            height=350,
            xaxis_title="",
            yaxis_title="Valor (R$)"
        )

        st.plotly_chart(fig, use_container_width=True)

else:
    st.info("👋🏻 Adicione dados na barra lateral para começar!")

# Opções de Limpeza
if st.sidebar.checkbox("⚙️ Configurações"):
    if st.sidebar.button("🗑️ Apagar tudo"):
        if os.path.exists(FILE_DB):
            os.remove(FILE_DB)
            st.rerun()