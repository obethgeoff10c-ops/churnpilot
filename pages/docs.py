import streamlit as st

def render_docs():
    """Renders the About and System Documentation page."""
    st.markdown('<h1 style="color: #1B365D; margin-bottom: 8px;">Platform Documentation</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color: #64748B; margin-bottom: 28px;">ChurnSense AI Architecture, REST API Reference, and Deployment Guides</p>', unsafe_allow_html=True)

    tab_overview, tab_api, tab_deploy, tab_catalog = st.tabs(["🏗️ Architecture Overview", "🔌 REST API Reference", "🚀 Installation & Deployment", "🎨 UI Component Catalog"])

    # --- TAB 1: ARCHITECTURE OVERVIEW ---
    with tab_overview:
        st.markdown("### ChurnSense AI Architecture")
        st.write("ChurnSense AI is designed with a decoupled modular architecture. It separates database structures, machine learning training grids, and explainability controllers from the presentation layout:")
        
        st.markdown(
            """
            ```
            [ Streamlit Web Portal ] <---> [ FastAPI REST API Server ]
                         |                         |
                         +------------+------------+
                                      |
                                      v
                             [ Services Layer ]
                        (Auth, DB, ML, NBA, Report, SHAP)
                                      |
                         +------------+------------+
                         |                         |
                         v                         v
                   [ SQLite DB ]            [ Serialized Pickles ]
               (Customers, Audits, Logs)      (Model, Scaler, Encoder)
            ```
            """
        )
        
        st.markdown("#### Directory Responsibilities")
        st.markdown("- **`app.py`**: Presentation layer entrypoint.")
        st.markdown("- **`services/db_service.py`**: Persists records, user session tokens, manager logs, and configurations.")
        st.markdown("- **`services/model_service.py`**: Orchestrates pipelines, removes negative outliers, scales numerical fields, dummy-encodes variables, and Retrains champion models.")
        st.markdown("- **`services/explain_service.py`**: Resolves local feature attribution indicators for explainability.")
        st.markdown("- **`services/retention_service.py`**: Evaluates active client features to yield Next-Best-Action marketing plans.")

    # --- TAB 2: API REFERENCE ---
    with tab_api:
        st.markdown("### REST API Integration Reference")
        st.write("Integrate your external CRM, billing system, or backend platforms directly with ChurnSense AI. All endpoints require standard content negotiation (`application/json`):")
        
        st.markdown("#### 1. Authentication Token")
        st.markdown("`POST /api/v1/auth/login`")
        st.markdown("**Request Body:**")
        st.code("""{
  "username": "analyst",
  "password": "analyst123"
}""", language="json")
        st.markdown("**Response:**")
        st.code("""{
  "status": "success",
  "token": "churnsense_session_token_xyz123",
  "role": "Analyst"
}""", language="json")

        st.markdown("#### 2. Single Customer Assessment")
        st.markdown("`POST /api/v1/predict/single`")
        st.markdown("**Request Headers:**")
        st.code("Authorization: Bearer churnsense_session_token_xyz123")
        st.markdown("**Request Body (Customer Attributes):**")
        st.code("""{
  "genero": "Feminino",
  "idoso": 0,
  "parceiro": "Sim",
  "dependentes": "Não",
  "tempoDeServico": 18,
  "ServicoTelefone": "Sim",
  "MultiLinhas": "Sim",
  "ServicoInternet": "Fibra óptica",
  "ServicoSegurancaCyber": "Não",
  "ServicoBackup": "Sim",
  "SeguroDispositivos": "Não",
  "ServicoSuporteTecnico": "Não",
  "StreamingTV": "Sim",
  "StreamingFilmes": "Não",
  "Contrato": "Mensal",
  "BillingDigital": "Sim",
  "MetodoPagamento": "Cheque Eletrônico",
  "FaturaMensal": 84.50,
  "FaturaTotal": 1521.00,
  "NumTickets": 2,
  "NumTicketsTecnico": 1
}""", language="json")
        st.markdown("**Response:**")
        st.code("""{
  "customer_id": "CS-API-1029",
  "churn_probability": 0.7482,
  "risk_tier": "High Risk",
  "health_score": 25.18,
  "segment": "Standard",
  "recommended_action": "Contract Upgrade Discount",
  "recommended_offer": "Offer a 20% discount on a 1-Year or 2-Year contract renewal."
}""", language="json")

        st.markdown("#### 3. Health check")
        st.markdown("`GET /api/v1/health`")
        st.markdown("**Response:**")
        st.code("""{
  "status": "online",
  "version": "1.0.0",
  "active_model": "Decision Tree"
}""", language="json")

    # --- TAB 3: DEPLOYMENT ---
    with tab_deploy:
        st.markdown("### Deployment Guide")
        
        st.markdown("#### 1. Setup Local Environment")
        st.code("""# Clone repository and change directory
cd Customer-Churn-Prediction-Using-Machine-Learning-Techniques-main

# Install required packages
python3 -m pip install -r requirements.txt

# Run initialization to seed database and train champion model
python3 -c "import services.db_service as d; import services.auth_service as a; import services.model_service as m; d.init_db(); a.seed_default_users(); d.seed_customers_from_csv('train_churn.csv'); m.train_and_select_model()"

# Start streamlit application
streamlit run app.py
""", language="bash")

        st.markdown("#### 2. Run API Server")
        st.code("uvicorn api.main:app --port 8000 --reload", language="bash")

        st.markdown("#### 3. Deployment Targets")
        st.markdown("- **Streamlit Community Cloud**: Connect your repository directly to Streamlit Sharing. Add dependencies to `requirements.txt` and set the entrypoint file to `app.py`.")
        st.markdown("- **Hugging Face Spaces**: Select Streamlit space SDK, upload files, and push to spaces branch.")
        st.markdown("- **Render / Heroku**: Deploy with a standard Python buildpack, exposing port 8501 for Streamlit and launching with a `Procfile`:")
        st.code("web: streamlit run app.py --server.port $PORT --server.address 0.0.0.0", language="text")
        st.markdown("- **Dockerization**: A Dockerfile configuration example:")
        st.code("""FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python3 -c "import services.db_service as d; import services.auth_service as a; import services.model_service as m; d.init_db(); a.seed_default_users(); d.seed_customers_from_csv('train_churn.csv'); m.train_and_select_model()"
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
""", language="dockerfile")

    # --- TAB 4: COMPONENT CATALOG ---
    with tab_catalog:
        st.markdown("### Reusable SaaS UI Components Catalog")
        st.write("We build corporate SaaS layout constructs using custom HTML code snippets styled by `styles/main.css`. Here is how they are structured and implemented:")
        
        # 1. Metric Card
        st.markdown("#### 1. Metric KPI Card (`.kpi-card`)")
        st.write("**Purpose:** Displays individual numeric key metrics (such as MRR, user count) inside a clean glassmorphism card that supports hover translateY animation offsets.")
        st.code("""<div class="kpi-card">
    <div class="kpi-title">Revenue at Risk</div>
    <div class="kpi-value">$2,450.00</div>
    <div class="kpi-subtext text-negative">▼ 18.2% of Total MRR</div>
</div>""", language="html")

        # 2. Risk Status Badges
        st.markdown("#### 2. Risk Status Badges (`.badge`)")
        st.write("**Purpose:** Renders colorful, rounded tags to represent customer segments (VIP, Premium, Loyal) and churn risk tiers.")
        st.code("""<!-- Risk levels tags -->
<span class="badge badge-high-risk">High Risk</span>
<span class="badge badge-medium-risk">Medium Risk</span>
<span class="badge badge-low-risk">Low Risk</span>

<!-- Segments tags -->
<span class="badge badge-vip">VIP</span>
<span class="badge badge-premium">Premium</span>
<span class="badge badge-loyal">Loyal</span>""", language="html")

        # 3. Interactive Chronological Timelines
        st.markdown("#### 3. Chronological Milestones Timeline (`.timeline`)")
        st.write("**Purpose:** Traces a user profile's milestone records (Signup, Plan change, Prediction run, Manager outreach) vertically.")
        st.code("""<div class="timeline">
    <div class="timeline-item">
        <div class="timeline-marker"></div>
        <div class="timeline-date">Assessed: 2026-06-28</div>
        <div class="timeline-content">
            <b>Risk Assessment Run</b>: Churn risk calculated at 74.8%.
        </div>
    </div>
</div>""", language="html")

        # 4. Global navigation items
        st.markdown("#### 4. Top Navigation Bar (`.global-navbar`)")
        st.write("**Purpose:** Establishes the global search simulations bar, notification indicators, user role badge widgets, and profile avatar initials.")
        st.code("""<div class="global-navbar">
    <div class="nav-left">
        <span>Portal > DASHBOARD</span>
    </div>
    <div class="nav-right">
        <div class="search-simulation">🔍 Global Search...</div>
        <div class="icon-button">
            🔔 <span class="notification-badge"></span>
        </div>
        <div class="profile-menu">
            <div class="user-avatar">A</div>
        </div>
    </div>
</div>""", language="html")
