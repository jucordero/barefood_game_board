import streamlit as st
from utils.widgets import support_counters

def status_menu(location="sidebar"):

    with st.bottom_container if location == "bottom" else st.sidebar:
        sh_names = {
            "Finance":(0,5),
            "Government":(4,1),
            "Agri-tech & Bio-tech":(1,1),
            "Food production":(2,2),
            "Food distribution":(2,2),
            "Retail":(2,2),
            "Consumers + Third sector":(3,0)
        }


        if location == "bottom":
            sh_columns = st.columns(5, border=True)
            for i, sh_name in enumerate(sh_names.keys()):
                with sh_columns[i]:
                    st.markdown(f"### {sh_name}")
                    support_counters(
                        stakeholder_name=sh_name,
                        financial_tokens=sh_names[sh_name][0],
                        political_tokens=sh_names[sh_name][1]
                        )

        else:
            with st.container(gap=2):
                for sh_name in sh_names.keys():
                    if sh_name == "Finance":
                        bck_color = "#9ad47d"
                    elif sh_name == "Government":
                        bck_color = "#ebdb72"
                    else:
                        bck_color = "#ffffff"
                    support_counters(
                        stakeholder_name=sh_name,
                        financial_tokens=sh_names[sh_name][0],
                        political_tokens=sh_names[sh_name][1],
                        background_color=bck_color
                    )