import streamlit as st
from utils.ui import setup_page, header, sidebar

setup_page(title="La Source")
sidebar()

# Header
header("Welcome to La Source")

# Main introduction section
st.markdown("""
<div style='background: linear-gradient(135deg, #0047AB 0%, #1e5bb8 100%); padding: 2rem; border-radius: 1rem; margin-bottom: 2rem; color: white;'>
    <h2 style='color: white; border: none; margin: 0; font-size: 1.8rem;'>Transform Data Into Strategic Advantage</h2>
    <p style='font-size: 1.1rem; margin: 0.5rem 0; opacity: 0.9;'>
        Centralized platform for operational efficiency and strategic decision-making at SKZ Oberle
    </p>
</div>
""", unsafe_allow_html=True)

# Personas section
col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    ### 💻 For Analysts
    
    **From Data Collector to Strategic Analyst**
    
    Stop spending hours on manual data reconciliation. Our platform eliminates the pain of scattered sources, giving you:
    
    - **Unified Data View**: All financial data centralized in one place
    - **Automated Processing**: No more manual collection and cleaning
    - **Quality Insights**: Focus on analysis, not data preparation
    - **Real-time Access**: Fresh data whenever you need it
    """)

with col2:
    st.markdown("""
    ### 💼 For Directors
    
    **From Static Reports to Dynamic Intelligence**
    
    Make confident, data-driven decisions with real-time insights. Get the strategic advantage you need:
    
    - **Executive Dashboard**: High-level KPIs at your fingertips
    - **Client Intelligence**: Identify risks and opportunities instantly
    - **Operational Metrics**: Track performance across all dimensions
    - **Strategic Planning**: Reliable data for expansion decisions
    
    """)

st.markdown("---")

# Platform capabilities
st.markdown("### Platform Capabilities")

cap1, cap2, cap3 = st.columns(3)

with cap1:
    st.markdown("""
    #### 📊 Data Quality Assurance
    - **94.2% Quality Score** across all datasets
    - Automated validation and processing
    - Comprehensive error detection
    - Real-time data integrity monitoring
    """)

with cap2:
    st.markdown("""
    #### 🔄 Real-Time Processing
    - Live data ingestion from multiple sources
    - Instant document processing
    - Dynamic reporting and analytics
    - Zero-lag strategic insights
    """)

with cap3:
    st.markdown("""
    #### 🎯 Business Intelligence
    - Client profitability analysis
    - Risk assessment and churn prediction
    - Operational efficiency tracking
    - Strategic growth opportunities
    """)

st.markdown("---")

# Navigation section
st.markdown("### Explore the Platform")

nav_col1, nav_col2, nav_col3 = st.columns(3)

with nav_col1:
    st.markdown("""
    <div style='background-color: #f8f9fa; padding: 1.5rem; border-radius: 0.5rem; border-left: 4px solid #0047AB; height: 200px;'>
        <h4 style='color: #0047AB; margin-top: 0;'>📈 Executive Report</h4>                
        <p>High-level dashboard with key performance indicators, data quality metrics, and strategic insights for executive decision-making.</p> 
        <p><em>Start here for strategic overview</em></p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("Go to Executive Report", key="exec_report", use_container_width=True):
        st.switch_page("pages/1_Executive_Report.py")

with nav_col2:
    st.markdown("""
    <div style='background-color: #f8f9fa; padding: 1.5rem; border-radius: 0.5rem; border-left: 4px solid #FFC107; height: 200px;'>
        <h4 style='color: #0047AB; margin-top: 0;'>🏢 Client Analysis</h4>
        <p>Deep-dive into individual client data, document analysis, and detailed financial information for operational insights.</p>
        <p><em>Ideal for detailed analysis work</em></p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("Go to Client Analysis", key="client_analysis", use_container_width=True):
        st.switch_page("pages/2_Client_Analysis.py")

with nav_col3:
    st.markdown("""
    <div style='background-color: #f8f9fa; padding: 1.5rem; border-radius: 0.5rem; border-left: 4px solid #10B981; height: 200px;'>
        <h4 style='color: #0047AB; margin-top: 0;'>🔍 Data Explorer</h4>
        <p>Comprehensive data exploration tools, advanced search capabilities, and raw data access for custom analysis.</p>
        <p><em>Explore all available data</em></p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("Go to Data Explorer", key="data_explorer", use_container_width=True):
        st.switch_page("pages/3_Data_Explorer.py")


# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #6b7280; padding: 1rem;'>
    <p><strong>La Source</strong> | Empowering data-driven decisions across all organizational levels</p>
</div>
""", unsafe_allow_html=True)