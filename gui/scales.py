import streamlit as st
from utils.scales import scale_menu as sm

def scales_menu():
    
    gradient_start = "#ff5d5d"
    gradient_end = "#5dff7b"

    st.markdown(
        f"""
        <style>
        .st-key-scales_title_container {{
            background: linear-gradient(90deg, {gradient_start}, {gradient_end});
            color: #000000;
            border-radius: 0.5rem;
            padding-top: 0.0rem;
            padding-bottom: 1rem;
            border: 1px solid #000000;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key ="scales_title_container", vertical_alignment="center"):
        st.markdown("# Scales", text_alignment="center")

    scale_value = sm()
