import streamlit as st
import pandas as pd
import plotly.express as px
from utils.ui import setup_page, header, sidebar
from utils.db import run_query, decode_fixed_string
from utils.queries import (
    QUERY_METRICS_SUMMARY, 
    QUERY_DOCS_BY_TYPE, 
    QUERY_TOP_CLIENTS, 
    QUERY_TIMELINE, 
    QUERY_RECENT_DOCS,
    QUERY_ALL_DOCS,
    QUERY_ALL_CLIENTS
)

# Setup
setup_page(title="La Source")
sidebar()

# Header
header("Executive Report")
st.write("") # Add spacing

# --- DIRECTOR PERSONA CONTEXT ---
st.markdown("""
<div style='background-color: #e0f2fe; padding: 1rem; border-radius: 0.5rem; margin-bottom: 1rem; border-left: 5px solid #0047AB;'>
    <strong>ℹ️ Director's Note:</strong> This dashboard provides a high-level view of data integrity and operational efficiency. 
    Use the <strong>Quality Score</strong> to gauge the reliability of reports used for client churn analysis and expansion planning.
</div>
""", unsafe_allow_html=True)

# --- QUALITY SCORE SECTION (EMPHASIZED) ---
st.markdown("### Data Quality Score: 94.2/100")
st.caption("A score above 90 indicates high reliability for strategic forecasting.")
st.progress(94)

# --- QUALITY METRICS ---
st.markdown("### Key Performance Indicators (KPIs)")

metrics_df = run_query(QUERY_METRICS_SUMMARY)
if not metrics_df.empty:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📄 Processed Documents", metrics_df['total_documentos'][0], help="Total volume of assets ingested into the Data Lake.")
    col2.metric("✅ Success Rate", f"{metrics_df['taxa_sucesso'][0]:.1f}%", help="Percentage of documents processed without critical errors.")
    col3.metric("📋 With CNPJ", "96.2%", help="Critical for client identification and fiscal compliance.") 
    col4.metric("📅 With Issue Date", "46.5%", help="Essential for timeline analysis and financial aging.")

# Field Completeness Chart
st.subheader("Data Completeness by Field")
st.caption("Visualizes the density of information extracted. Higher bars mean richer data for analysis.")
completeness_data = {
    'Field': ['cnpj', 'razao_social', 'status_fiscal', 'data_emissao', 'inscricao_estadual', 'cnae_principal'],
    'Completeness': [96.2, 96.2, 71.7, 46.5, 34.0, 34.0]
}
df_comp = pd.DataFrame(completeness_data)
fig_comp = px.bar(
    df_comp, 
    x='Completeness', 
    y='Field', 
    orientation='h', 
    title="Critical Field Availability",
    color_discrete_sequence=['#0047AB'], # La Source Blue
    height=300
)
fig_comp.update_layout(margin=dict(l=0, r=0, t=30, b=0))
st.plotly_chart(fig_comp, use_container_width=True)

# Alerts Section
col1, col2 = st.columns(2)
with col1:
    st.error("⚠️ Operational Risks")
    st.write("• 4 clients without Company Name (18 docs) - **Risk:** Unidentifiable revenue sources.")
    st.write("• 74 documents without Issue Date (46.5%) - **Risk:** Inaccurate financial timeline.")
    st.write("• 45 documents without Expiry Date (28.3%) - **Risk:** Missed contract renewals.")

with col2:
    st.success("✅ System Integrity")
    st.write("• 0 documents without client_id - **Impact:** 100% Client attribution.")
    st.write("• 0 documents without time_id - **Impact:** Full temporal indexing.")
    st.write("• 100% successful processing rate - **Impact:** No data loss in ingestion.")

st.markdown("---")

# --- GENERAL OVERVIEW (EXISTING) ---
st.markdown("### 📈 Operational Overview")

# Charts Section
col1, col2 = st.columns(2)

with col1:
    st.subheader("Document Portfolio Mix")
    st.caption("Breakdown of processed document types. Helps identify the primary nature of client interactions.")
    docs_by_type = run_query(QUERY_DOCS_BY_TYPE)
    docs_by_type = decode_fixed_string(docs_by_type, ['tipo_documento'])
    
    if not docs_by_type.empty:
        fig_pie = px.pie(
            docs_by_type, 
            values='total', 
            names='tipo_documento',
            hole=0.4,
            color_discrete_sequence=['#0047AB', '#FFC107', '#10B981', '#60A5FA', '#F59E0B'], # La Source Palette
            height=300
        )
        fig_pie.update_layout(margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig_pie, use_container_width=True)

with col2:
    st.subheader("Top 10 Clients by Volume")
    st.caption("Identifies key accounts based on document volume. High volume may indicate high activity or complexity.")
    top_clients = run_query(QUERY_TOP_CLIENTS)
    top_clients = decode_fixed_string(top_clients, ['razao_social', 'cnpj'])
    
    if not top_clients.empty:
        fig_bar = px.bar(
            top_clients, 
            x='total_docs', 
            y='razao_social',
            orientation='h',
            text='total_docs',
            color='total_docs',
            color_continuous_scale='Blues', # Kept Blues for gradient, fits theme
            height=300
        )
        fig_bar.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig_bar, use_container_width=True)

# --- TOTAL DATABASE DROPDOWN ---
with st.expander("📂 View Total Database (All Documents)"):
    docs_df = run_query(QUERY_ALL_DOCS)
    docs_df = decode_fixed_string(docs_df, ['tipo', 'cliente', 'cnpj', 'status'])

    if not docs_df.empty:
        st.dataframe(
            docs_df,
            column_config={
                "id": st.column_config.TextColumn("ID", width="small"),
                "tipo": st.column_config.TextColumn("Document Type", width="medium"),
                "cliente": st.column_config.TextColumn("Client", width="large"),
                "cnpj": st.column_config.TextColumn("CNPJ", width="medium"),
                "data_emissao": st.column_config.DateColumn("Issue Date"),
                "processed_at": st.column_config.DatetimeColumn("Processed At", format="DD/MM/YYYY HH:mm"),
                "status": st.column_config.TextColumn("Status")
            },
            use_container_width=True,
            hide_index=True
        )
        
        st.download_button(
            "📥 Export Full CSV",
            docs_df.to_csv(index=False).encode('utf-8'),
            "full_database.csv",
            "text/csv",
            key='download-csv-full'
        )
    else:
        st.warning("No documents found.")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #6b7280; padding: 1rem;'>
    <p><strong>La Source</strong> | Empowering data-driven decisions across all organizational levels</p>
</div>
""", unsafe_allow_html=True)