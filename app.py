
import streamlit as st
import requests
import time
import sqlite3

from uuid import uuid4
from feedback_store import save_feedback, get_feedback_stats
from performance_store import save_performance, get_performance_stats

st.set_page_config(
    page_title="HR Copilot AI",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 HR Copilot AI")
st.caption("Horizon Technologies | Employee Support Assistant")

# Initialize conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar
with st.sidebar:
    st.header("HR Copilot AI")
    st.caption("Employee Support Assistant")

    if st.button("Clear Conversation"):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.subheader("System Information")

    st.write("**AI Model:** Llama 3.2 (3B)")
    st.write("**Embedding Model:** Nomic Embed Text")
    st.write("**Vector Database:** ChromaDB")
    st.write("**Backend:** FastAPI")
    st.write("**Deployment:** Local")

    # Backend health monitoring
    st.divider()
    st.subheader("System Status")

    try:
        health = requests.get(
            "http://127.0.0.1:8000/health",
            timeout=3
        )

        if health.status_code == 200:
            st.success("Backend Online")
        else:
            st.error("Backend Unavailable")

    except requests.exceptions.RequestException:
        st.error("Backend Offline")

    # Feedback analytics
    st.divider()
    st.subheader("Feedback Analytics")

    try:
        stats = get_feedback_stats()

        st.metric("Total Ratings", stats["total"])
        st.metric("👍 Helpful", stats["positive"])
        st.metric("👎 Not Helpful", stats["negative"])

        if stats["total"] > 0:
            st.metric(
                "Positive Feedback",
                f"{stats['satisfaction']:.1f}%"
            )

            st.progress(stats["satisfaction"] / 100)
        else:
            st.caption("No feedback collected yet.")

    except sqlite3.Error:
        st.warning("Feedback analytics unavailable.")

    # AI performance analytics
    st.divider()
    st.subheader("Performance Analytics")

    try:
        performance = get_performance_stats()

        st.metric(
            "Successful Requests",
            performance["total"]
        )

        if performance["total"] > 0:
            st.metric(
                "Average Response Time",
                f"{performance['average']:.2f} s"
            )

            st.metric(
                "Fastest Response",
                f"{performance['fastest']:.2f} s"
            )

            st.metric(
                "Slowest Response",
                f"{performance['slowest']:.2f} s"
            )
        else:
            st.caption("No performance data collected yet.")

    except sqlite3.Error:
        st.warning("Performance analytics unavailable.")

    st.divider()
    st.caption("Version 0.1.0 | Portfolio Project")


# Display conversation history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):

        if message.get("is_error", False):
            st.error(message["content"])
        else:
            st.write(message["content"])

        # Display individual response time
        if message.get("response_time") is not None:
            st.caption(
                f"⏱️ Response time: "
                f"{message['response_time']:.2f} seconds"
            )

        if message.get("performance_error", False):
            st.warning("Unable to save performance data.")

        # Display and save feedback
        if (
            message["role"] == "assistant"
            and not message.get("is_error", False)
        ):

            if "response_id" not in message:
                message["response_id"] = str(uuid4())

            feedback = st.feedback(
                "thumbs",
                key=f"feedback_{message['response_id']}"
            )

            if feedback is not None:
                if feedback != message.get("saved_feedback"):
                    try:
                        save_feedback(
                            message["response_id"],
                            feedback
                        )

                        message["feedback"] = feedback
                        message["saved_feedback"] = feedback

                        st.rerun()

                    except sqlite3.Error:
                        st.warning("Unable to save feedback.")


# Chat input
question = st.chat_input("Ask an HR question...")

# Process employee question
if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    response_id = str(uuid4())
    response_time = None
    is_error = False
    performance_error = False

    with st.chat_message("assistant"):
        with st.spinner("Searching company policies..."):
            try:
                # Start performance timer
                start_time = time.perf_counter()

                response = requests.post(
                    "http://127.0.0.1:8000/ask",
                    json={"question": question},
                    timeout=180
                )

                response.raise_for_status()
                answer = response.json()["answer"]

                if not isinstance(answer, str):
                    raise ValueError("Invalid answer format")

                # Calculate elapsed response time
                response_time = (
                    time.perf_counter() - start_time
                )

                # Save performance data
                try:
                    save_performance(
                        response_id,
                        response_time
                    )

                except sqlite3.Error:
                    performance_error = True

                st.write(answer)

                st.caption(
                    f"⏱️ Response time: "
                    f"{response_time:.2f} seconds"
                )

            except requests.exceptions.Timeout:
                answer = (
                    "The AI service is taking too long. "
                    "Please try again."
                )
                is_error = True
                st.error(answer)

            except (KeyError, ValueError, TypeError):
                answer = (
                    "The AI service returned an unexpected response."
                )
                is_error = True
                st.error(answer)

            except requests.exceptions.RequestException:
                answer = (
                    "The AI service is currently unavailable. "
                    "Please try again later."
                )
                is_error = True
                st.error(answer)

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "response_id": response_id,
        "response_time": response_time,
        "is_error": is_error,
        "performance_error": performance_error
    })

    st.rerun()
