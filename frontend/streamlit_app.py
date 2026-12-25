
import os
import uuid

import requests
import streamlit as st

# -----------------------------
# Configuration
# -----------------------------

API_URL = os.getenv(
    "SHOPSMART_API_URL",
    "http://127.0.0.1:8000"
)

# DEMO ONLY:
# In production, obtain customer identity from
# a verified login session or authentication token.
DEMO_CUSTOMER_ID = "CUST-001"


# -----------------------------
# Page configuration
# -----------------------------

st.set_page_config(
    page_title="ShopSmart AI Support",
    page_icon="🛍️",
    layout="centered"
)

st.title("🛍️ ShopSmart Support")
st.caption("Your AI-powered shopping assistant")


# -----------------------------
# Session state
# -----------------------------

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []


# -----------------------------
# Sidebar
# -----------------------------

with st.sidebar:
    st.header("Support settings")
    st.caption("Demo customer: CUST-001")

    if st.button("＋ New conversation", use_container_width=True):
        st.session_state.conversation_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("ShopSmart AI Support")
    st.caption("Powered by LangGraph + Groq + RAG")


# -----------------------------
# Display conversation history
# -----------------------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# -----------------------------
# Send message to FastAPI
# -----------------------------

user_input = st.chat_input("Ask about your order, shipping, or returns...")

if user_input:
    # Display and save the customer's message.
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Call our backend.
    with st.chat_message("assistant"):
        with st.spinner("ShopSmart is thinking..."):
            try:
                response = requests.post(
                    f"{API_URL}/api/v1/chat",
                    json={
                        "customer_id": DEMO_CUSTOMER_ID,
                        "conversation_id": st.session_state.conversation_id,
                        "message": user_input
                    },
                    timeout=90
                )

                response.raise_for_status()
                data = response.json()
                answer = data["answer"]

            except requests.exceptions.Timeout:
                answer = "The support agent took too long to respond. Please try again."

            except requests.exceptions.ConnectionError:
                answer = (
                    "I couldn't connect to the support server. "
                    "Please check whether the FastAPI backend is running."
                )

            except requests.exceptions.HTTPError:
                answer = (
                    "The support server returned an error. "
                    "Please try again later."
                )

            except (ValueError, KeyError):
                answer = (
                    "I received an unexpected response from the server. "
                    "Please try again."
                )

            except requests.exceptions.RequestException:
                answer = "A network error occurred. Please try again."

        st.markdown(answer)

    # Save the assistant response.
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })
