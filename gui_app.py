import streamlit as st

from app import ask
from common import add_tokens, format_tokens


st.title("Study Coach")
st.caption("Ask for an explanation, ask for a quiz, or just reply.")

# Streamlit runs this file again on every click, so the data is kept in session_state
if "history" not in st.session_state:
    st.session_state.history = []
    st.session_state.chats = []
    st.session_state.session = {"input_tokens": 0, "output_tokens": 0, "reasoning_tokens": 0}

for question, answer, info in st.session_state.chats:
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        st.markdown(answer)
        st.caption(info)

user_input = st.chat_input("What are you studying?")
if user_input:
    with st.chat_message("user"):
        st.markdown(user_input)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                answer, category, tokens = ask(user_input, st.session_state.history)
            info = f"Route: {category} | {format_tokens(tokens)}"
            st.markdown(answer)
            st.caption(info)
            st.session_state.chats.append((user_input, answer, info))
            add_tokens(st.session_state.session, tokens)
        except Exception as e:
            st.error(f"Something went wrong, please try again: {e}")

with st.sidebar:
    st.header("Session tokens")
    for name, count in st.session_state.session.items():
        st.metric(name, count)
    if st.button("New conversation"):
        st.session_state.clear()
        st.rerun()
