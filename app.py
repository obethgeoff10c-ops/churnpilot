import streamlit as st
import os

# Set page configurations as the VERY FIRST streamlit call
st.set_page_config(
    page_title="ChurnSense AI — Customer Retention Intelligence Platform",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_resource
def startup_init():
    """Initializes the database, seeds default users, and seeds customer data. Runs once per server session."""
    from services.db_service import init_db, seed_customers_from_csv
    from services.auth_service import seed_default_users
    
    init_db()
    seed_default_users()
    
    csv_path = os.path.join(os.path.dirname(__file__), 'train_churn.csv')
    seed_customers_from_csv(csv_path)
    return True

# Run startup initialization
startup_init()

# Load CSS Styles helper
def load_css(theme: str = "light"):
    css_path = os.path.join(os.path.dirname(__file__), 'styles', 'main.css')
    if os.path.exists(css_path):
        with open(css_path, 'r', encoding='utf-8') as f:
            css_data = f.read()
            
        theme_class = "theme-dark" if theme == "dark" else "theme-light"
        
        # Inject styling and wrap container in the selected theme scope
        st.markdown(
            f"""
            <style>
                {css_data}
            </style>
            <div class="{theme_class}" style="background-color: var(--bg-primary); min-height: 100vh; padding: 1px;">
            """, 
            unsafe_allow_html=True
        )

def main():
    # 1. Session State Initialization
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "Dashboard"
    if 'show_login' not in st.session_state:
        st.session_state.show_login = False
    if 'theme' not in st.session_state:
        st.session_state.theme = "light"

    # Load custom variables styling
    load_css(st.session_state.theme)

    # 2. Authentication check
    if st.session_state.user is None:
        if st.session_state.show_login:
            render_login()
        else:
            from pages.landing import render_landing
            render_landing()
            
        st.markdown("</div>", unsafe_allow_html=True) # Close theme wrapper div
        return

    # 3. Authenticated Layout Sidebar Navigation
    from components.sidebar import render_sidebar
    selected_page = render_sidebar()

    # Renders the corporate Global Top Navigation Bar
    username = st.session_state.user.get('username', 'User')
    st.markdown(
        f"""
        <div class="global-navbar">
            <div class="nav-left">
                <span style="font-size: 13px; font-weight: 600; color: var(--text-secondary);">
                    Portal &nbsp;&gt;&nbsp; <span style="color: var(--accent-color); font-weight: 700;">{selected_page.upper()}</span>
                </span>
            </div>
            <div class="nav-right">
                <div class="search-simulation">🔍 Global Search...</div>
                <div class="icon-button" title="3 Alerts Pending">
                    🔔 <span class="notification-badge"></span>
                </div>
                <div class="profile-menu">
                    <div class="user-avatar">{username[0].upper()}</div>
                    <span style="font-size: 13px; font-weight: 600; color: var(--text-primary);">{username.title()}</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Render dynamic page content
    if selected_page == "Dashboard":
        from pages.dashboard import render_dashboard
        render_dashboard()
    elif selected_page == "Customers":
        from pages.customer_explorer import render_customer_explorer
        render_customer_explorer()
    elif selected_page == "Predictor":
        from pages.predictions import render_predictions
        render_predictions()
    elif selected_page == "Analytics":
        from pages.analytics import render_analytics
        render_analytics()
    elif selected_page == "Batch":
        from pages.batch_predict import render_batch_predict
        render_batch_predict()
    elif selected_page == "Retention":
        from pages.retention_center import render_retention_center
        render_retention_center()
    elif selected_page == "Assistant":
        from pages.ai_assistant import render_ai_assistant
        render_ai_assistant()
    elif selected_page == "Reports":
        from pages.reports import render_reports
        render_reports()
    elif selected_page == "Admin":
        from pages.admin import render_admin
        render_admin()
    elif selected_page == "Docs":
        from pages.docs import render_docs
        render_docs()
    elif selected_page == "Help":
        from pages.help import render_help
        render_help()

    # Close top level theme wrapper div
    st.markdown("</div>", unsafe_allow_html=True)

def render_login():
    """Renders a premium centered login card wrapper."""
    from services.auth_service import authenticate_user
    
    # Add a Return to Home button
    if st.button("⬅️ Return to Homepage", key="back_to_home"):
        st.session_state.show_login = False
        st.rerun()

    _, col_center, _ = st.columns([1, 1.5, 1])
    
    with col_center:
        st.markdown("<div style='height: 30px;'></div>", unsafe_allow_html=True)
        st.markdown(
            """
            <div style="text-align: center; margin-bottom: 24px;">
                <h1 style="color: #1B365D; font-size: 36px; font-weight: 700; margin-bottom: 4px;">ChurnSense AI</h1>
                <p style="color: #64748B; font-weight: 500; letter-spacing: 0.15em;">Predict &bull; Explain &bull; Retain</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        with st.container():
            st.markdown('<div class="form-container">', unsafe_allow_html=True)
            st.markdown("<h3 style='color: var(--text-primary); margin-top:0; margin-bottom: 15px;'>Account Sign In</h3>", unsafe_allow_html=True)
            
            with st.form("login_form"):
                username_input = st.text_input("Username", placeholder="e.g. admin, manager, analyst, viewer")
                password_input = st.text_input("Password", type="password", placeholder="••••••••")
                submit_btn = st.form_submit_button("Sign In to ChurnSense AI", use_container_width=True)
                
            if submit_btn:
                if not username_input or not password_input:
                    st.error("Please enter both username and password.")
                else:
                    user = authenticate_user(username_input, password_input)
                    if user:
                        st.session_state.user = user
                        st.session_state.current_page = "Dashboard"
                        st.success(f"Success! Welcome back, {user['username']}.")
                        st.rerun()
                    else:
                        st.error("Invalid username or password. Please try again.")
                        
            st.markdown('</div>', unsafe_allow_html=True)
            
        st.markdown(
            """
            <div style="background-color: var(--card-bg); border: 1px dashed var(--border-color); border-radius: 8px; padding: 12px; margin-top: 20px; font-size: 12px; color: var(--text-secondary);">
                <b>🔑 Evaluation Accounts (Seeded Defaults):</b><br/>
                &bull; <b>Admin:</b> admin / admin123 (Full privileges & retraining)<br/>
                &bull; <b>Manager:</b> manager / manager123 (Retention campaigns & outreach)<br/>
                &bull; <b>Analyst:</b> analyst / analyst123 (Inference, batch run, & analytics)<br/>
                &bull; <b>Viewer:</b> viewer / viewer123 (Read-only dashboard metrics)
            </div>
            """,
            unsafe_allow_html=True
        )

if __name__ == "__main__":
    main()
