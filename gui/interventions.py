import streamlit as st
from library.load_data import load_shock_list

intervention_list = load_shock_list("library/interventions_FSA.csv", "intervention")
intervention_title_list = [intervention.title for intervention in intervention_list]

def interventions_menu():

    title_background_color = "#5dff7b"
    st.markdown(
        f"""
        <style>
        .st-key-interventions_title_container {{
            background-color: {title_background_color};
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

    with st.container(key ="interventions_title_container", vertical_alignment="center"):
        st.markdown("# Interventions", text_alignment="center")

    selected_intervention_keys = {
        "Round 1": "selected_interventions_round_1",
        "Round 2": "selected_interventions_round_2",
        "Round 3": "selected_interventions_round_3",
    }

    def save_active_interventions():
        active_round = st.session_state["active_round"]
        st.session_state[selected_intervention_keys[active_round]] = (
            list(st.session_state["selected_intervention_active"])
        )

    selected_intervention = st.multiselect(
        label="Select an intervention",
        options=intervention_title_list,
        key="selected_intervention_active",
        on_change=save_active_interventions
    )

    cols_interventions = st.columns(2)

    for i, selected_intervention in enumerate(selected_intervention):
        selected_intervention_obj = next((intervention for intervention in intervention_list if intervention.title == selected_intervention), None)
        if selected_intervention_obj:
            with cols_interventions[i % 2]:
                selected_intervention_obj.display()