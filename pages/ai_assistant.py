import streamlit as st
import time
from services.ai_service import AIService

def render_ai_assistant():
    """Renders the advanced AI Business Advisor page."""
    st.markdown("""
        <div style="margin-bottom: 2rem;">
            <h1 style="margin: 0; color: var(--text-primary); font-size: 2rem;">🧠 AI Copilot</h1>
            <p style="color: var(--text-secondary); margin-top: 0.5rem;">Your intelligent business advisor powered by real-time analytics.</p>
        </div>
    """, unsafe_allow_html=True)

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I am your ChurnSense AI Business Advisor. You can ask me about our current MRR, churn rates, customer segments, or for retention recommendations."}
        ]

    # Custom CSS for chat bubbles
    st.markdown("""
    <style>
    .stChatMessage {
        background-color: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)

    # Display chat messages from history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Suggested Prompts (Chips)
    st.markdown("<br>", unsafe_allow_html=True)
    cols = st.columns(4)
    suggested_prompts = [
        "What is our current MRR and ARR?",
        "Show me the customer segment distribution.",
        "What is our estimated churn rate?",
        "What retention actions do you recommend?"
    ]
    
    for i, col in enumerate(cols):
        if col.button(suggested_prompts[i], key=f"chip_{i}", use_container_width=True):
            st.session_state.chat_input = suggested_prompts[i]
            st.rerun()

    # Get input from chat_input or suggested prompt chip
    prompt = st.chat_input("Ask about revenue, churn, or recommendations...")
    if "chat_input" in st.session_state:
        prompt = st.session_state.chat_input
        del st.session_state.chat_input

    if prompt:
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Display assistant response
        with st.chat_message("assistant"):
            with st.spinner("Analyzing business metrics..."):
                response = AIService.query_business_advisor(prompt)
                
                # Stream the response
                message_placeholder = st.empty()
                full_response = ""
                for chunk in response.split():
                    full_response += chunk + " "
                    time.sleep(0.05)
                    # Add a blinking cursor to simulate typing
                    message_placeholder.markdown(full_response + "▌")
                message_placeholder.markdown(full_response)
        
        st.session_state.messages.append({"role": "assistant", "content": full_response})
