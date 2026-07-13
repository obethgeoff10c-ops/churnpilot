import streamlit as st
from services.auth_service import check_permission

def render_sidebar():
    """Renders the custom sidebar navigation and returns the selected page."""
    with st.sidebar:
        # Title & Branding
        st.markdown(
            """
            <div style="text-align: center; padding: 10px 0;">
                <h1 style="color: #1B365D; font-size: 28px; margin-bottom: 2px;">ChurnSense AI</h1>
                <p style="color: #64748B; font-size: 12px; font-weight: 500; letter-spacing: 0.1em; margin-bottom: 20px;">PREDICT &bull; EXPLAIN &bull; RETAIN</p>
            </div>
            """, 
            unsafe_allow_html=True
        )

        # Logged in User Profile Info
        user = st.session_state.get('user')
        if not user:
            return None

        st.markdown(
            f"""
            <div class="sidebar-role-indicator">
                Logged in as: <br/>
                <span class="sidebar-user">{user['username'].upper()}</span> <br/>
                <span style="font-size: 10px; font-weight: 700; color: #1B365D;">ROLE: {user['role'].upper()}</span>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("### Navigation")

        # Dynamic Pages list based on Role Permissions
        pages = []
        
        # All roles can access Dashboard and Customers
        pages.append(("📊 Dashboard", "Dashboard"))
        pages.append(("👥 Customers", "Customers"))
        
        # Analysts, Managers and Admins can access Predictions, Analytics, Batch, and Assistant
        if check_permission(user['role'], "Analyst"):
            pages.append(("🔮 Churn Predictor", "Predictor"))
            pages.append(("📈 Advanced Analytics", "Analytics"))
            pages.append(("📤 Batch Prediction", "Batch"))
            pages.append(("🤖 AI Assistant", "Assistant"))
            
        # Managers and Admins can access Retention Center
        if check_permission(user['role'], "Manager"):
            pages.append(("💼 Retention Center", "Retention"))
            
        pages.append(("📝 Reports & Export", "Reports"))
        
        # Only Admins can access Admin Panel
        if check_permission(user['role'], "Admin"):
            pages.append(("⚙️ Admin & Settings", "Admin"))
            
        pages.append(("📖 System Docs", "Docs"))
        pages.append(("❓ Help & Support", "Help"))

        # Render theme toggle inside sidebar for convenience
        st.markdown("---")
        theme_options = ["Light ☀️", "Dark 🌙"]
        current_theme_idx = 0 if st.session_state.get('theme', 'light') == 'light' else 1
        
        selected_theme = st.selectbox(
            "Interface Style Theme:",
            theme_options,
            index=current_theme_idx
        )
        new_theme = "light" if selected_theme == "Light ☀️" else "dark"
        if new_theme != st.session_state.theme:
            st.session_state.theme = new_theme
            st.rerun()

        st.markdown("---")

        # Render radio buttons for navigation (styled using sidebar theme)
        page_labels = [p[0] for p in pages]
        page_values = [p[1] for p in pages]
        
        # Sync with session state selected page
        current_idx = 0
        if 'current_page' in st.session_state and st.session_state.current_page in page_values:
            current_idx = page_values.index(st.session_state.current_page)
            
        selected_label = st.radio(
            "Go to page:",
            page_labels,
            index=current_idx,
            label_visibility="collapsed"
        )
        
        selected_page = page_values[page_labels.index(selected_label)]
        st.session_state.current_page = selected_page
        
        st.markdown("---")
        
        # Logout button
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()
            
        return selected_page
