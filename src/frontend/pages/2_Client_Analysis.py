import streamlit as st
import pandas as pd
import plotly.express as px
from utils.ui import setup_page, header, sidebar
from utils.db import run_query, decode_fixed_string
from utils.queries import QUERY_ALL_CLIENTS, QUERY_CLIENT_DOCS, QUERY_DOC_DETAILS

setup_page(title="Client Analysis")
sidebar()
header("Client Analysis", "Deep dive into client data")

# Client Selector
clients_df = run_query(QUERY_ALL_CLIENTS)
clients_df = decode_fixed_string(clients_df, ['razao_social', 'cnpj', 'segmento', 'porte', 'status', 'id'])

if not clients_df.empty:
    # Create a label for the selectbox
    clients_df['label'] = clients_df['cnpj'] + " - " + clients_df['razao_social']
    
    selected_client_label = st.selectbox(
        "🔍 Select a Client:",
        options=clients_df['label'].tolist()
    )
    
    # Get selected client data
    selected_client = clients_df[clients_df['label'] == selected_client_label].iloc[0]
    client_id = selected_client['id']
    
    # Client Card
    st.markdown("### Client Data")
    col1, col2, col3 = st.columns(3)
    col1.text_input("Company Name", value=selected_client['razao_social'], disabled=True)
    col2.text_input("CNPJ", value=selected_client['cnpj'], disabled=True)
    col3.text_input("Status", value="ACTIVE" if not selected_client['status'] else selected_client['status'], disabled=True)
    
    # Client Documents
    st.markdown("---")
    st.markdown("### Client Documents")
    
    docs_df = run_query(QUERY_CLIENT_DOCS, {'client_id': client_id})
    docs_df = decode_fixed_string(docs_df, ['tipo', 'status', 'id'])
    
    if not docs_df.empty:
        # Metrics
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Documents", len(docs_df))
        c2.metric("Last Processed", str(docs_df['processed_at'].max()))
        c3.metric("Unique Types", docs_df['tipo'].nunique())
        
        # Charts
        col1, col2 = st.columns([1, 2])
        with col1:
            st.markdown("#### Distribution by Type")
            fig_pie = px.pie(
                docs_df, 
                names='tipo', 
                hole=0.4,
                color_discrete_sequence=['#0047AB', '#FFC107', '#10B981', '#60A5FA', '#F59E0B'], # La Source Palette
                height=300
            )
            fig_pie.update_layout(margin=dict(l=0, r=0, t=0, b=0))
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with col2:
            st.markdown("#### Document Portfolio Composition")
            st.caption("Hierarchical view of document types. Larger blocks indicate higher volume, helping to identify the client's primary operational focus.")
            
            # Treemap to replace Timeline
            # We group by Type to show hierarchy
            treemap_df = docs_df.groupby('tipo').size().reset_index(name='count')
            
            fig_treemap = px.treemap(
                treemap_df, 
                path=['tipo'], 
                values='count',
                color='count',
                color_continuous_scale='Blues',
                title="Document Type Hierarchy",
                height=300
            )
            fig_treemap.update_layout(margin=dict(l=0, r=0, t=30, b=0))
            st.plotly_chart(fig_treemap, use_container_width=True)
            
        # Documents Table
        st.dataframe(
            docs_df[['tipo', 'data_emissao', 'processed_at', 'status']],
            use_container_width=True,
            hide_index=True
        )
        
        # Document Details Modal (Simulated with expander for now)
        st.markdown("### Document Details")
        selected_doc_id = st.selectbox("Select a document to view details:", options=docs_df['id'].tolist(), format_func=lambda x: f"Doc {x} - {docs_df[docs_df['id']==x]['tipo'].values[0]}")
        
        if selected_doc_id:
            # Ensure doc_id is a string, not bytes, before passing to query
            if isinstance(selected_doc_id, bytes):
                selected_doc_id = selected_doc_id.decode('utf-8')
                
            doc_details = run_query(QUERY_DOC_DETAILS, {'doc_id': selected_doc_id})
            if not doc_details.empty:
                doc = doc_details.iloc[0]
                
                with st.expander("📋 View Extracted Fields (EAV)", expanded=True):
                    st.json(doc['data_value'])
                    
                    st.markdown("#### Metadata")
                    st.write(f"**Source File:** {doc['arquivo_origem']}")
                    st.write(f"**Processed At:** {doc['processed_at']}")
    else:
        st.info("This client has no processed documents.")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #6b7280; padding: 1rem;'>
    <p><strong>La Source</strong> | Empowering data-driven decisions across all organizational levels</p>
</div>
""", unsafe_allow_html=True)