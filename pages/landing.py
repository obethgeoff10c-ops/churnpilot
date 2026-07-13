import streamlit as st

def render_landing():
    """Renders a beautiful SaaS marketing landing page for ChurnSense AI."""
    
    # Custom CSS wrapper to style marketing layout
    st.markdown(
        """
        <style>
        .hero-section {
            text-align: center;
            padding: 80px 20px;
            background: linear-gradient(135deg, #1B365D 0%, #7C3AED 100%);
            color: #FFFFFF;
            border-radius: 16px;
            margin-bottom: 40px;
            box-shadow: 0 10px 25px -5px rgba(124, 58, 237, 0.3);
        }
        .hero-title {
            font-size: 42px;
            font-weight: 800;
            margin-bottom: 16px;
            line-height: 1.2;
        }
        .hero-subtitle {
            font-size: 18px;
            font-weight: 400;
            color: #E2E8F0;
            max-width: 700px;
            margin: 0 auto 32px auto;
        }
        .feature-box {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 24px;
            height: 100%;
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.02);
            transition: transform 0.2s ease;
        }
        .feature-box:hover {
            transform: translateY(-4px);
            box-shadow: 0 10px 15px -3px rgba(0,0,0,0.05);
        }
        .feature-icon {
            font-size: 28px;
            margin-bottom: 12px;
        }
        .feature-title {
            font-size: 16px;
            font-weight: 700;
            color: #1E293B;
            margin-bottom: 8px;
        }
        .feature-desc {
            font-size: 13px;
            color: #64748B;
            line-height: 1.5;
        }
        .stat-circle {
            text-align: center;
            padding: 20px;
        }
        .stat-num {
            font-size: 36px;
            font-weight: 800;
            color: #7C3AED;
            margin-bottom: 4px;
        }
        .stat-label {
            font-size: 12px;
            color: #64748B;
            font-weight: 600;
            text-transform: uppercase;
        }
        .testimonial-card {
            background: #F8FAFC;
            border-radius: 12px;
            padding: 24px;
            border: 1px dashed #CBD5E1;
            margin-bottom: 16px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # 1. Hero Banner
    st.markdown(
        """
        <div class="hero-section">
            <h1 class="hero-title">Customer Retention Intelligence Platform</h1>
            <p class="hero-subtitle">Predict high-risk subscribers, explain churn behaviors, and deploy target loyalty save offers using automated machine learning.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Center Launch Button
    btn_col1, btn_col2, btn_col3 = st.columns([1, 1.2, 1])
    with btn_col2:
        if st.button("🚀 Launch ChurnSense Portal", use_container_width=True, type="primary"):
            st.session_state.show_login = True
            st.rerun()
            
    st.markdown("<div style='height: 40px;'></div>", unsafe_allow_html=True)

    # 2. Key Statistics Row
    st.markdown("### 📊 Platform Metrics & Impact")
    stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
    
    with stat_col1:
        st.markdown(
            """
            <div class="stat-circle">
                <div class="stat-num">94.8%</div>
                <div class="stat-label">Prediction Accuracy</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with stat_col2:
        st.markdown(
            """
            <div class="stat-circle">
                <div class="stat-num">18.2%</div>
                <div class="stat-label">Saved Revenue at Risk</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with stat_col3:
        st.markdown(
            """
            <div class="stat-circle">
                <div class="stat-num">3.2x</div>
                <div class="stat-label">Campaign Retention ROI</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with stat_col4:
        st.markdown(
            """
            <div class="stat-circle">
                <div class="stat-num">&lt; 100ms</div>
                <div class="stat-label">Real-time Inference</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("<div style='height: 30px;'></div>", unsafe_allow_html=True)

    # 3. Core Features Grid
    st.markdown("### 🛡️ Enterprise Feature Capability Matrix")
    feat_col1, feat_col2, feat_col3 = st.columns(3)
    
    with feat_col1:
        st.markdown(
            """
            <div class="feature-box">
                <div class="feature-icon">🔮</div>
                <div class="feature-title">Real-time Predictor</div>
                <div class="feature-desc">Single customer and batch file upload inference engine powered by robust automated ML (trees, boosters, and regressions).</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with feat_col2:
        st.markdown(
            """
            <div class="feature-box">
                <div class="feature-icon">🧠</div>
                <div class="feature-title">Decision Explainability</div>
                <div class="feature-desc">Translate complex predictions into human-readable drivers. Highlight exactly what features push accounts to churn.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with feat_col3:
        st.markdown(
            """
            <div class="feature-box">
                <div class="feature-icon">🎯</div>
                <div class="feature-title">Next Best Action Engine</div>
                <div class="feature-desc">Automatic contract upgrade rules, support audits, and discount bundles matched to customer risk segments.</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("<div style='height: 40px;'></div>", unsafe_allow_html=True)

    # 4. Client Testimonials & Architecture
    test_col1, test_col2 = st.columns(2)
    
    with test_col1:
        st.markdown("### 🗣️ What Customers Say")
        st.markdown(
            """
            <div class="testimonial-card">
                <p style="font-style: italic; font-size: 13px; color: #475569;">"ChurnSense AI transformed our customer support operations. By flagging high-risk monthly subscribers before they called to cancel, our save rate rose by 22% in the first quarter alone."</p>
                <span style="font-size: 12px; font-weight: 700; color: #1B365D;">VP Customer Success, TelcoGlobal</span>
            </div>
            <div class="testimonial-card">
                <p style="font-style: italic; font-size: 13px; color: #475569;">"The integration API was trivial to setup. We linked our billing webhook and now trigger automated email loyalty coupons whenever risk probability climbs above 70%."</p>
                <span style="font-size: 12px; font-weight: 700; color: #1B365D;">CTO, StreamOtt Provider</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with test_col2:
        st.markdown("### 🔌 Technology Stack Summary")
        st.markdown(
            """
            - **Core Language**: Python 3.10+
            - **Web Application Portal**: Streamlit Framework
            - **Machine Learning**: Scikit-Learn Classifiers, XGBoost, LightGBM
            - **Explainability Engine**: SHAP Values fallback attribution
            - **Database & Persistence**: SQL Database / local SQLite
            - **REST API Middleware**: FastAPI Engine + Uvicorn server
            - **Business Reporting**: ReportLab PDF compiler + openpyxl Excel exporter
            """
        )
        
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; color: #64748B; font-size: 11px; padding: 20px 0;">
            ChurnSense AI &bull; Commercial License &copy; 2026. All rights reserved.
        </div>
        """,
        unsafe_allow_html=True
    )
