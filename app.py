import streamlit as st

from gui.scales import scales_menu
from gui.scenario import scenario_menu
from gui.crises import crises_menu
from gui.interventions import interventions_menu
from gui.status import status_menu

st.set_page_config(
    layout='wide',
    initial_sidebar_state="collapsed",
    page_title="Barefood shock explorer",
)

with open('utils/style.css') as f:
    st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

round_names = ["Round 1", "Round 2", "Round 3"]

crisis_round_keys = {
    "Round 1": "selected_crisis_round_1",
    "Round 2": "selected_crisis_round_2",
    "Round 3": "selected_crisis_round_3",
}
intervention_round_keys = {
    "Round 1": "selected_interventions_round_1",
    "Round 2": "selected_interventions_round_2",
    "Round 3": "selected_interventions_round_3",
}

for round_key in crisis_round_keys.values():
    if round_key not in st.session_state:
        st.session_state[round_key] = []

for round_key in intervention_round_keys.values():
    if round_key not in st.session_state:
        st.session_state[round_key] = []

if "active_round" not in st.session_state:
    st.session_state["active_round"] = "Round 1"

if "selected_crisis_active" not in st.session_state:
    st.session_state["selected_crisis_active"] = list(
        st.session_state[crisis_round_keys[st.session_state["active_round"]]]
    )

if "selected_intervention_active" not in st.session_state:
    st.session_state["selected_intervention_active"] = list(
        st.session_state[intervention_round_keys[st.session_state["active_round"]]]
    )

def change_active_round():
    old_round = st.session_state["previous_active_round"]
    st.session_state[crisis_round_keys[old_round]] = list(
        st.session_state["selected_crisis_active"]
    )
    st.session_state[intervention_round_keys[old_round]] = list(
        st.session_state["selected_intervention_active"]
    )

    new_round = st.session_state["active_round"]
    st.session_state["previous_active_round"] = new_round
    st.session_state["selected_crisis_active"] = list(
        st.session_state[crisis_round_keys[new_round]]
    )
    st.session_state["selected_intervention_active"] = list(
        st.session_state[intervention_round_keys[new_round]]
    )

if "previous_active_round" not in st.session_state:
    st.session_state["previous_active_round"] = st.session_state["active_round"]

with st.sidebar:
    st.segmented_control(
        label="Active round",
        options=round_names,
        key="active_round",
        on_change=change_active_round,
    )
    status_menu()

scenario, crises, scales, interventions = st.columns((0.7, 1, 0.7, 1), border=True)

with scenario:
    scenario_menu()

with crises:
    crises_menu()

with scales:
    scales_menu()

with interventions:
    interventions_menu()
