import streamlit as st

@st.fragment
def collapsable_text(
        text,
        key,
        max_lines=10,
        start_expanded=False,
):
    
    # Initialize values
    if key+"_is_open" not in st.session_state:
        st.session_state[key+"_is_open"] = start_expanded

    if st.session_state[key+"_is_open"]:
        button_label = "Show less"
        display_text = text

    else:
        button_label = ":material/Help:"
        if text.startswith("**"):
            display_text = " ".join(text.split()[:max_lines]) + "**..."
        else:
            display_text = " ".join(text.split()[:max_lines]) + "..."

    if st.session_state[key+"_is_open"]:
        st.caption(" ")
        st.caption(display_text)

        if st.button(
            label=button_label,
            type="tertiary",
            key=key+"_opener_button"):

            st.session_state[key+"_is_open"] = not st.session_state[key+"_is_open"]
            st.rerun(scope="fragment")

    else:
        col_text, col_button = st.columns([4, 1], vertical_alignment="center")
        with col_text:
            st.caption(display_text)

        with col_button:
            if st.button(
                label=button_label,
                type="tertiary",
                key=key+"_opener_button"):

                st.session_state[key+"_is_open"] = not st.session_state[key+"_is_open"]
                st.rerun(scope="fragment")


def support_counters(
        stakeholder_name,
        financial_tokens=4,
        political_tokens=4,
        background_color="#ffffff"
):

    # Configure session state
    if stakeholder_name not in st.session_state:
        st.session_state[stakeholder_name] = {
            "financial_tokens": financial_tokens,
            "political_tokens": political_tokens
        }


    # Generate token strings for display
    financial_tokens_string = "🟡" * st.session_state[stakeholder_name]["financial_tokens"] + "⚪️" * (financial_tokens - st.session_state[stakeholder_name]["financial_tokens"])
    political_tokens_string = "🟩" * st.session_state[stakeholder_name]["political_tokens"] + "⬜️" * (political_tokens - st.session_state[stakeholder_name]["political_tokens"])

    main_container_key = stakeholder_name.lower().replace(" ", "_").replace("+", "_").replace("&", "_")+"_container"

    st.markdown(
        f"""
        <style>
        .st-key-{main_container_key} {{
            border: 2px solid #ccc;
            background-color: {background_color};
            padding-top: 0px;
            padding-bottom: 0px;
            border-radius: 5px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
        )


    # Display the stakeholder name and token counters
    with st.container(border=True, gap=None, key=main_container_key):
        st.markdown(f"### {stakeholder_name}")

        cols_financial = st.columns((1,3,1), vertical_alignment="center", gap=None)
        with cols_financial[2]:
            if st.button("➕", key=stakeholder_name+"_increment", type="tertiary"):
                if st.session_state[stakeholder_name]["financial_tokens"] < financial_tokens:
                    st.session_state[stakeholder_name]["financial_tokens"] += 1
                    st.rerun()
        with cols_financial[1]:
            st.markdown(financial_tokens_string)
        with cols_financial[0]:
            if st.button("➖", key=stakeholder_name+"_decrement", type="tertiary"):
                if st.session_state[stakeholder_name]["financial_tokens"] > 0:
                    st.session_state[stakeholder_name]["financial_tokens"] -= 1
                    st.rerun()

        cols_political = st.columns((1,3,1), vertical_alignment="center", gap=None)
        with cols_political[2]:
            if st.button("➕", key=stakeholder_name+"_increment_political", type="tertiary"):
                if st.session_state[stakeholder_name]["political_tokens"] < political_tokens:
                    st.session_state[stakeholder_name]["political_tokens"] += 1
                    st.rerun()
        with cols_political[1]:
            st.markdown(political_tokens_string)
        with cols_political[0]:
            if st.button("➖", key=stakeholder_name+"_decrement_political", type="tertiary"):
                if st.session_state[stakeholder_name]["political_tokens"] > 0:
                    st.session_state[stakeholder_name]["political_tokens"] -= 1
                    st.rerun()
    