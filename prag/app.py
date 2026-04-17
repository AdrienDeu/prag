"""Interface web Streamlit pour l'agent PME.

Lancement :
    streamlit run app.py
"""

import streamlit as st

from agent import creer_agent, interroger_agent

st.set_page_config(page_title="Agent PME", page_icon=None, layout="wide")


@st.cache_resource(show_spinner="Initialisation de l'agent...")
def _get_agent():
    return creer_agent()


def _reset_conversation() -> None:
    st.session_state.messages = []
    _get_agent.clear()  # type: ignore[attr-defined]


if "messages" not in st.session_state:
    st.session_state.messages = []

agent = _get_agent()

with st.sidebar:
    st.header("Outils disponibles")
    for tool in agent.tools:
        st.markdown(f"**{tool.name}**  \n{tool.description}")
    st.divider()
    st.button(
        "Reinitialiser la conversation", on_click=_reset_conversation, use_container_width=True
    )

st.title("Agent PME")
st.caption("Assistant LangChain : clients, produits, finance, portefeuille, recherche, calculs.")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

question = st.chat_input("Pose ta question...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Reflexion..."):
            try:
                reponse = interroger_agent(agent, question)
            except Exception as exc:
                reponse = f"Erreur : {exc}"
        st.markdown(reponse)
    st.session_state.messages.append({"role": "assistant", "content": reponse})
