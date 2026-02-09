import streamlit as st
import pandas as pd
from utils.ui import setup_page, header, sidebar
from utils.db import run_query, decode_fixed_string
from utils.queries import QUERY_ALL_DOCS, QUERY_SEARCH_DOCS

setup_page(title="Explorer & Dimensions")
sidebar()
header("Explorer & Dimensions", "Browse documents and reference tables")

# Create Tabs
tab_docs, tab_search, tab_dims = st.tabs(["📄 Processed Documents", "🔍 Advanced Search", "⚙️ Dimension Tables"])

# --- TAB 1: DOCUMENTS (Original Explorer Content) ---
with tab_docs:
    # Filters Sidebar (moved to main area for better UX in tabs or kept in sidebar)
    # Keeping original sidebar info
    with st.sidebar:
        st.markdown("### 🔍 Filters")
        st.info("Global filters in development")

    # Main Table
    docs_df = run_query(QUERY_ALL_DOCS)
    docs_df = decode_fixed_string(docs_df, ['tipo', 'cliente', 'cnpj', 'status'])

    if not docs_df.empty:
        st.markdown(f"### 📋 Results: {len(docs_df)} documents")
        
        # Interactive Table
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
        
        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                "📥 Export CSV",
                docs_df.to_csv(index=False).encode('utf-8'),
                "documents.csv",
                "text/csv",
                key='download-csv'
            )
    else:
        st.warning("No documents found.")

# --- TAB 2: ADVANCED SEARCH ---
with tab_search:
    st.markdown("### Search in Extracted Fields (EAV)")
    
    # Search Bar
    search_term = st.text_input("🔍 Type to search (CNPJ, Name, Value, etc):", placeholder="Ex: OFCDESK or 00.001.713/0001-70")

    if search_term:
        # Fetch all docs and filter in python (since EAV search in SQL is complex for this demo)
        # In production, this should be a WHERE mapContains or similar SQL query
        all_docs = run_query(QUERY_SEARCH_DOCS)
        all_docs = decode_fixed_string(all_docs, ['tipo', 'cliente'])
        
        results = []
        for _, row in all_docs.iterrows():
            # Search in basic fields
            basic_match = search_term.lower() in str(row['cliente']).lower() or search_term.lower() in str(row['tipo']).lower()
            
            # Search in EAV map
            eav_match = False
            matched_field = ""
            if isinstance(row['data_value'], dict):
                for key, value in row['data_value'].items():
                    if search_term.lower() in str(value).lower():
                        eav_match = True
                        matched_field = key
                        break
            
            if basic_match or eav_match:
                row['matched_field'] = matched_field if eav_match else "Metadata"
                results.append(row)
                
        if results:
            st.success(f"Found {len(results)} documents.")
            results_df = pd.DataFrame(results)
            
            for _, row in results_df.iterrows():
                with st.expander(f"📄 {row['tipo']} - {row['cliente']}"):
                    st.write(f"**Match found in:** {row['matched_field']}")
                    st.json(row['data_value'])
        else:
            st.warning("No results found.")

# --- TAB 3: DIMENSIONS (Merged Content) ---
with tab_dims:
    st.markdown("### System Reference Tables")
    
    subtab1, subtab2, subtab3, subtab4 = st.tabs(["👥 Clients", "📋 Document Types", "📁 Files", "📅 Dates"])

    with subtab1:
        st.subheader("Client Dimension (dim_client)")
        df = run_query("SELECT * FROM dim_client")
        df = decode_fixed_string(df, ['razao_social', 'cnpj', 'segmento', 'porte', 'status'])
        st.dataframe(df, use_container_width=True)

    with subtab2:
        st.subheader("Type Dimension (dim_document_type)")
        df = run_query("SELECT * FROM dim_document_type")
        df = decode_fixed_string(df, ['name', 'file_format'])
        st.dataframe(df, use_container_width=True)

    with subtab3:
        st.subheader("File Dimension (dim_file)")
        df = run_query("SELECT * FROM dim_file")
        df = decode_fixed_string(df, ['filename', 'file_type', 'source'])
        st.dataframe(df, use_container_width=True)

    with subtab4:
        st.subheader("Time Dimension (dim_time)")
        df = run_query("SELECT * FROM dim_time LIMIT 100")
        df = decode_fixed_string(df, ['month_name'])
        st.dataframe(df, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #6b7280; padding: 1rem;'>
    <p><strong>La Source</strong> | Empowering data-driven decisions across all organizational levels</p>
</div>
""", unsafe_allow_html=True)