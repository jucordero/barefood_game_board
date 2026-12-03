import streamlit as st
from utils.widgets import collapsable_text
import numpy as np

class ShockCard:
    def __init__(self, title, description, affordability, availability, sufficiency, resilience, trust, shock_type, financial_cost=0, political_cost=0):
        self.title = title
        self.description = description
        self.affordability = affordability
        self.availability = availability
        self.sufficiency = sufficiency
        self.resilience = resilience
        self.trust = trust
        self.shock_type = shock_type
        self.financial_cost = financial_cost
        self.political_cost = political_cost

    @st.fragment
    def display(self):

        # Define color codes for different card elements
        sector_effect_colors = {
            "–": ("#ffb4ba", "#842029"),
            np.nan: ("#e2e3e5", "#41464b"),
            "+": ("#93ffc2", "#0f5132"),
            "~": ("#ffecae", "#664d03")
            }

        card_type_colors = {
            "crisis": ("#ff0000", "#FFFFFF"),
            "intervention": ("#00BE3F", "#FFFFFF")
        }
        

        # Main card container and title
        title_card_key = f"crisis-card-title-{self.title.lower().replace(' ', '-')}"
        st.markdown(
            f"""
            <style>
            .st-key-{title_card_key}_main_container {{
                border: 2px solid #000000;
                background-color: #f0f0f0;
                color: #000000;
            }}
            </style>
            """,
            unsafe_allow_html=True,
        )
        with st.container(gap=None, border=True, key=f"{title_card_key}_main_container"):

            # Card title
            title_background_color, title_text_color = card_type_colors[self.shock_type]

            st.markdown(
                f"""
                <style>
                .st-key-{title_card_key} {{
                    background-color: {title_background_color};
                    border-radius: 0.25rem;
                    padding-top: 0.0rem;
                    padding-bottom: 0.0rem;
                }}
                .st-key-{title_card_key} p {{
                    color: {title_text_color};
                    font-size: 1rem;
                    font-weight: bold;
                }}
                </style>
                """,
                unsafe_allow_html=True,
            )

            with st.container(border=True, key=title_card_key, vertical_alignment="center"):
                st.markdown(self.title)

            # Financial and political costs
            if self.shock_type == "intervention":
                col_fin, col_pol = st.columns(2, gap=None, vertical_alignment="bottom")
                with col_fin:
                    st.caption("Financial Support")
                    st.markdown(self.financial_cost)
                with col_pol:
                    st.caption("Political Support")
                    st.markdown(self.political_cost)

            # Sector values
            element_titles = ["FOOD AFFORDABILITY", "FOOD AVAILABILITY", "SELF-SUFFICIENCY", "INFRASTRUCTURE RESILIENCE", "TRUST"]
            
            for val, sector in zip([
                self.affordability,
                self.availability,
                self.sufficiency,
                self.resilience,
                self.trust], element_titles):

                background_color, text_color = sector_effect_colors[val]
                card_key = f"crisis-card-{sector.lower().replace(' ', '-')}-{self.title.lower().replace(' ', '-')}"

                st.markdown(
                    f"""
                    <style>
                    .st-key-{card_key} {{
                        background-color: {background_color};
                        color: {text_color};
                        border-radius: 0.5rem;
                        padding-top: 0.2rem;
                        padding-bottom: 0.2rem;
                    }}
                    .st-key-{card_key} p {{
                        font-size: 0.85rem;
                    }}
                    </style>
                    """,
                    unsafe_allow_html=True,
                )

                # Sector effects with color-coded value and sector name
                with st.container(border=True, key=card_key, height="content"):
                    cols_card_vals = st.columns((1, 10), vertical_alignment="center")

                    with cols_card_vals[0]:
                        if val == "–":
                            st.write(":heavy_minus_sign:")
                        elif val == "~":
                            st.write(":wavy_dash:")
                        elif val == "+":
                            st.write(":heavy_plus_sign:")
                        elif val == np.nan:
                            st.write("")

                    with cols_card_vals[1]:
                        st.markdown(
                            f'<p style="font-size: 10px;">{sector}</p>',
                            unsafe_allow_html=True
                        )

            # Description of the shock/intervention
            collapsable_text(
                text=self.description,
                key=f"crisis-card-description-{self.title.lower().replace(' ', '-')}",
                max_lines=4
            )