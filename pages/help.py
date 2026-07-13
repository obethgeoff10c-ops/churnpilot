import streamlit as st

def render_help():
    """Renders the Help and Support FAQ page."""
    st.markdown('<h1 style="color: #1B365D; margin-bottom: 8px;">Help & Support</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color: #64748B; margin-bottom: 28px;">Frequently Asked Questions, User Guide, and Operational Support</p>', unsafe_allow_html=True)

    st.markdown("### ❓ Frequently Asked Questions (FAQ)")
    
    with st.expander("🔍 How does ChurnSense AI calculate the risk probability?"):
        st.write("ChurnSense AI utilizes machine learning classifiers (such as Decision Trees or Random Forests) trained on historical subscriber billing, account contract structures, and tech support issue logs. The models assign a probability score between 0% and 100% representing churn likelihood.")

    with st.expander("⚙️ What is the 'Risk Threshold' settings option?"):
        st.write("The Risk Threshold (default 0.50) is the cut-off value used to classify customers into risk tiers. Any subscriber with a churn probability above the threshold is flagged as 'High Risk' and routed to the Outreach Pipeline.")

    with st.expander("📤 What format should the Batch Upload files follow?"):
        st.write("Batch uploads must be CSV or Excel files containing the exact column headers defined in our specifications. Download the input template on the Batch Prediction page to test formatting.")

    with st.expander("👤 What are the different user roles and privileges?"):
        st.markdown(
            """
            - **Admin**: Full access. Can configure thresholds, retrain models, inspect logs, edit users.
            - **Manager**: outreach management, adding manager notes, creating campaigns.
            - **Analyst**: run predictions, batch uploads, view analytics graphs.
            - **Viewer**: Read-only access to metrics.
            """
        )

    st.markdown("---")
    st.markdown("### 📞 Contact Corporate IT Operations")
    st.write("For help with API tokens, databases, or platform outages, contact System Administrators:")
    st.write("📧 Email Support: **support@churnsense.ai** | 📞 Hotline: **1-800-CHURN-HELP**")
