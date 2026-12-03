import streamlit as st
from library.load_data import load_shock_list

shock_list = load_shock_list("library/crises_FSA.csv", "crisis")
shock_title_list = [shock.title for shock in shock_list]

def crises_menu():
    selected_crisis_keys = {
        "Round 1": "selected_crisis_round_1",
        "Round 2": "selected_crisis_round_2",
        "Round 3": "selected_crisis_round_3",
    }

    def save_active_crises():
        active_round = st.session_state["active_round"]
        st.session_state[selected_crisis_keys[active_round]] = (
            list(st.session_state["selected_crisis_active"])
        )

    # Column title container
    title_background_color = "#ff5d5d"
    st.markdown(
        f"""
        <style>
        .st-key-crises_title_container {{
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

    with st.container(key ="crises_title_container", vertical_alignment="center"):
        st.markdown("# Crises", text_alignment="center")

    # Crisis selection
    st.markdown(
        """
        <style>
        .st-emotion-cache-1ykhcw4 {
            background-color: #9acd9a;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.container(key="crises_selector_container"):
        selected_crisis = st.multiselect(
        label="Select a crisis",
        options=shock_title_list,
        key="selected_crisis_active",
        on_change=save_active_crises
    )

    # Display selected crises in two columns
    cols_crises = st.columns(2)

    for i, selected_crisis in enumerate(selected_crisis):
        selected_crisis_obj = next((shock for shock in shock_list if shock.title == selected_crisis), None)
        if selected_crisis_obj:
            with cols_crises[i % 2]:
                selected_crisis_obj.display()