import streamlit as st
import numpy as np

@st.fragment
def scale_menu():

    def update_civil_unrest_score():
        st.session_state["civil_unrest_score"] = float(np.mean([
            st.session_state["affordability_score"],
            st.session_state["availability_score"],
            st.session_state["selfsufficiency_score"],
            st.session_state["infrastructure_resilience_score"],
            st.session_state["trust_score"],
        ]))

    def reset_sliders():
        st.session_state["affordability_score"] = 6
        st.session_state["availability_score"] = 6
        st.session_state["selfsufficiency_score"] = 6
        st.session_state["infrastructure_resilience_score"] = 6
        st.session_state["trust_score"] = 6
        st.session_state["civil_unrest_score"] = 6.0


    affordability_score = st.slider("Food affordability", min_value=0, max_value=12, value=6, key="affordability_score", on_change=update_civil_unrest_score)
    availability_score = st.slider("Food availability", min_value=0, max_value=12, value=6, key="availability_score", on_change=update_civil_unrest_score)
    selfsufficiency_score = st.slider("Self-sufficiency", min_value=0, max_value=12, value=6, key="selfsufficiency_score", on_change=update_civil_unrest_score)
    infrastructure_resilience_score = st.slider("Infrastructure resilience", min_value=0, max_value=12, value=6, key="infrastructure_resilience_score", on_change=update_civil_unrest_score)
    trust_score = st.slider("Trust", min_value=0, max_value=12, value=6, key="trust_score", on_change=update_civil_unrest_score)

    average = np.mean([affordability_score, availability_score, selfsufficiency_score, infrastructure_resilience_score, trust_score])
    average_scale = 12 - int(average * 10 / 12)

    # st.divider()

    background_selected_color = "#140000"

    scale_options = [str(i) for i in reversed(range(2, 13))]
    n_options = len(scale_options)
    # Left-most (12) is red (hue 0), right-most (2) is green (hue 120)
    button_color_rules = "\n".join(
        f'.st-key-civil_unrest_score button:nth-of-type({i + 1}) '
        f'{{ background-color: hsl({120 * i / (n_options - 1):.0f}, 70%, 70%); }}'
        for i in range(n_options)
    )

    st.markdown("### Civil unrest in the UK?")
    st.markdown(
        f"""
        <style>
        .st-key-civil_unrest_score button {{
            padding-left: 0.25rem;
            padding-right: 0.25rem;
            padding-top: 0.1rem;
            padding-bottom: 0.1rem;
            min-height: 0;
            background-color: #ffffff;
        }}

        {button_color_rules}

        .st-key-civil_unrest_score button[data-selected="true"] {{
            background-color: #ff6666 !important;
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )

    final_scale = st.segmented_control(
        label="Civil unrest in the UK?",
        options=scale_options,
        key="civil_unrest_score",
        default=str(average_scale),
        width="stretch",
        label_visibility="collapsed"
    )

    reset_col, civil_unrest_col = st.columns(2)
    with reset_col:
        st.button("Reset sliders", on_click=reset_sliders)
    with civil_unrest_col:
        if st.button("Roll!"):
            random_val = np.random.randint(1, 7) + np.random.randint(1, 7)
            st.write(random_val)
            if random_val > int(final_scale):
                st.balloons()



    st.markdown("Roll 🎲🎲 If 🟥 > 🎲🎲 Trigger civil unrest")

    return final_scale
