import streamlit as st
from library.load_data import load_scenarios

scenario_list = load_scenarios("library/scenarios_FSA.csv")

def scenario_menu():
    background_color = "#c9b7d2"

    st.markdown(
        f"""
        <style>
        .st-key-scenario_title_container {{
            background-color: {background_color};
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

    with st.container(key ="scenario_title_container", vertical_alignment="center"):
        st.markdown("# Scenario", text_alignment="center")

    selected_scenario = st.selectbox(
        label="Select a scenario",
        options=[scenario.title for scenario in scenario_list]
    )

    selected_scenario_obj = next((scenario for scenario in scenario_list if scenario.title == selected_scenario), None)
    selected_scenario_obj.display()