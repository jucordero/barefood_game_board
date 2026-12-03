import streamlit as st

class ScenarioCard:
    def __init__(self, title, headlines, summaries):
        self.title = title
        self.headlines = headlines
        self.summaries = summaries

    def display(self):
        # st.markdown(f"### {self.title}")
        for headline, summary in zip(self.headlines, self.summaries):
            st.markdown(f"**{headline}**")
            st.caption(summary)