import streamlit as st

def setup_page(title="La Source", layout="wide"):
    st.set_page_config(
        page_title=title,
        page_icon="assets/logo.png",
        layout=layout,
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for professional look
    st.markdown("""
        <style>
        /* Import Montserrat Font */
        @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700&display=swap');

        /* Hide default Streamlit Sidebar Navigation */
        [data-testid="stSidebarNav"] {
            display: none;
        }

        /* Apply Font Globally */
        html, body, .stApp {
            font-family: 'Montserrat', sans-serif !important;
        }

        /* Target specific text elements to ensure coverage */
        h1, h2, h3, h4, h5, h6, p, label, input, textarea {
            font-family: 'Montserrat', sans-serif !important;
        }
        
        /* Specific override for Material Icons to ensure they render correctly */
        .material-icons, .material-icons-outlined, .material-icons-round, .material-icons-sharp, .material-icons-two-tone {
            font-family: 'Material Icons' !important;
        }
        
        /* Streamlit specific icon protection */
        [data-testid="stSidebarNav"] i,
        [data-testid="stSidebar"] i,
        button i,
        [class*="st-"] i {
            font-family: 'Material Icons' !important;
        }

        /* Adjust Main Container Padding */
        .block-container {
            padding-top: 2rem !important;
            padding-bottom: 3rem !important;
            padding-left: 5rem !important;
            padding-right: 5rem !important;
        }
        
        /* Increase spacing between sections */
        div.stMarkdown, div.stPlotlyChart, div.stMetric {
            margin-bottom: 1.5rem;
        }

        /* Reduce Base Font Size */
        html {
            font-size: 14px;
        }
        
        /* Main container styling */
        .main {
            background-color: #f8f9fa;
        }
        
        /* Header styling */
        h1 {
            color: #0047AB; /* La Source Blue */
            font-weight: 700;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid #FFC107; /* La Source Yellow */
            margin-bottom: 1rem;
            font-size: 2rem;
        }
        
        h2, h3 {
            color: #1f2937;
            font-weight: 600;
            font-size: 1.2rem;
        }
        
        /* Card styling */
        .stMetric {
            background-color: white;
            padding: 0.5rem;
            border-radius: 0.5rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            border: 1px solid #e5e7eb;
            border-left: 4px solid #0047AB; /* La Source Blue Accent */
        }
        
        /* Table styling */
        .stDataFrame {
            border: 1px solid #e5e7eb;
            border-radius: 0.5rem;
        }
        
        /* Button styling */
        .stButton button {
            background-color: #0047AB; /* La Source Blue */
            color: white;
            border-radius: 0.375rem;
            border: none;
            padding: 0.4rem 0.8rem;
            font-weight: 500;
            font-size: 0.9rem;
        }
        .stButton button:hover {
            background-color: #003380; /* Darker Blue */
        }
        </style>
    """, unsafe_allow_html=True)

def header(title, subtitle=None):
    st.markdown(f"# {title}")
    if subtitle:
        st.markdown(f"### {subtitle}")

def sidebar():
    with st.sidebar:
        try:
            # Logo with adjusted width
            st.image("assets/logo.png", width=100)
        except:
            st.markdown("### La Source")
        
        st.markdown("---")
        
        # Navigation using st.page_link for a cleaner look
        st.markdown("### Navigation")
        st.page_link("app.py", label="Home")
        st.page_link("pages/1_Executive_Report.py", label="Executive Report")
        st.page_link("pages/2_Client_Analysis.py", label="Client Analysis")
        st.page_link("pages/3_Data_Explorer.py", label="Data Explorer")
        
        st.markdown("---")
        st.caption("Connected to DATABASE_G04")
