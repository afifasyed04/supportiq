import streamlit as st


def apply_styles():

    st.markdown("""
    <style>

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1500px;
    }

    [data-testid="stMetric"] {
        background-color: #141E2C;
        border: 1px solid #263449;
        padding: 20px;
        border-radius: 12px;
    }

    [data-testid="stMetricValue"] {
        font-size: 32px;
        font-weight: 700;
        color: #E2E8F0;
    }

    [data-testid="stMetricLabel"] {
        color: #94A3B8;
    }

    [data-testid="stSidebar"] {
        background-color: #101925;
        border-right: 1px solid #263449;
    }

    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        border-color: #14B8A6;
        color: #5EEAD4;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #263449;
        border-radius: 10px;
    }

    h1, h2, h3 {
        letter-spacing: -0.5px;
    }

    </style>
    """, unsafe_allow_html=True)