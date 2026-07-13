import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from services.model_service import load_active_champion, get_db_conn

def render_analytics():
    """Renders the Advanced Analytics page containing correlation heatmaps, feature importances, and distribution graphs."""
    st.markdown('<h1 style="color: #1B365D; margin-bottom: 8px;">Advanced Analytics</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color: #64748B; margin-bottom: 28px;">Deep Dive Cohort Risk Distributions, Correlation Heatmaps, and Model Drivers</p>', unsafe_allow_html=True)

    # 1. Load active model
    champion_payload = load_active_champion()
    if not champion_payload:
        st.warning("⚠️ No active machine learning model found. Please go to Settings/Admin page to train a model first.")
        return

    model = champion_payload['model']
    feature_names = champion_payload['feature_names']
    model_name = champion_payload['model_name']

    # Load customers data
    conn = get_db_conn()
    df_cust = pd.read_sql_query("SELECT * FROM customers", conn)
    df_pred = pd.read_sql_query("""
        SELECT p.churn_probability, p.risk_tier, c.* 
        FROM predictions p 
        JOIN customers c ON p.customer_id = c.customer_id
    """, conn)
    conn.close()

    if df_cust.empty:
        st.info("No data available for analytical review.")
        return

    # Tabs: 1. Model Drivers, 2. Correlation Matrix, 3. Demographic Cohorts
    tabs = st.tabs(["🔑 Model Feature Drivers", "🔀 Metric Correlations", "👥 Demographic Cohorts"])

    # --- TAB 1: MODEL DRIVERS ---
    with tabs[0]:
        st.markdown(f"### Champion Model Feature Importance Drivers: **{model_name}**")
        st.write("These features carry the highest mathematical weights in ChurnSense AI classification determinations:")

        # Extract importances or coefficients
        try:
            if hasattr(model, 'feature_importances_'):
                importances = model.feature_importances_
                imp_title = "Feature Importance Weight"
            elif hasattr(model, 'coef_'):
                importances = np.abs(model.coef_[0])
                imp_title = "Coefficient absolute value"
            else:
                st.info("Feature importance display unsupported by active classifier type.")
                return
                
            # Create df and filter
            df_imp = pd.DataFrame({'Feature': feature_names, 'Importance': importances})
            df_imp = df_imp.sort_values(by='Importance', ascending=True).tail(15) # Show top 15
            
            # Map technical column names to readable names
            from services.explain_service import get_readable_feature_name
            df_imp['Feature'] = df_imp['Feature'].apply(get_readable_feature_name)
            
            # Group identical clean names from OHE duplicates
            df_imp = df_imp.groupby('Feature')['Importance'].sum().reset_index().sort_values(by='Importance', ascending=True)

            fig_imp = px.bar(
                df_imp,
                x='Importance',
                y='Feature',
                orientation='h',
                color_continuous_scale=px.colors.sequential.Plotly3
            )
            fig_imp.update_layout(
                margin=dict(t=10, b=10, l=10, r=10),
                height=400,
                xaxis_title=imp_title,
                yaxis_title=""
            )
            st.plotly_chart(fig_imp, use_container_width=True)
        except Exception as e:
            st.error(f"Error calculating feature drivers: {e}")

    # --- TAB 2: METRIC CORRELATIONS ---
    with tabs[1]:
        st.markdown("### Metric Correlation Matrix Heatmap")
        st.write("Understand the linear relationships between numeric vectors. Heat colors indicate standard Pearson correlation coefficients:")

        # Filter numeric variables for correlation matrix
        num_cols = ['tempo_de_servico', 'fatura_mensal', 'fatura_total', 'num_tickets', 'num_tickets_tecnico', 'health_score']
        present_cols = [c for c in num_cols if c in df_cust.columns]
        
        df_corr = df_cust[present_cols].corr()
        
        # Friendly labels
        friendly_labels = {
            'tempo_de_servico': 'Tenure',
            'fatura_mensal': 'Monthly Charge',
            'fatura_total': 'Total Charges',
            'num_tickets': 'Support Tickets',
            'num_tickets_tecnico': 'Tech Tickets',
            'health_score': 'Health Score'
        }
        df_corr.index = [friendly_labels.get(i, i) for i in df_corr.index]
        df_corr.columns = [friendly_labels.get(c, c) for c in df_corr.columns]

        fig_heat = px.imshow(
            df_corr,
            text_auto=".2f",
            color_continuous_scale='RdBu_r',
            aspect="auto"
        )
        fig_heat.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=350)
        st.plotly_chart(fig_heat, use_container_width=True)

    # --- TAB 3: DEMOGRAPHIC COHORTS ---
    with tabs[2]:
        st.markdown("### Demographic Risk Analysis")
        st.write("Compare risk scores across customer profiles and payment methods:")
        
        if df_pred.empty:
            st.info("Demo risk plots require active predictions history. Log some predictions first.")
        else:
            col_d1, col_d2 = st.columns(2)
            
            with col_d1:
                st.markdown("##### Churn Risk by Payment Channel")
                df_pay = df_pred.groupby('metodo_pagamento')['churn_probability'].mean().reset_index().sort_values(by='churn_probability')
                df_pay['metodo_pagamento'] = df_pay['metodo_pagamento'].replace({
                    'Transferência Bancária (Automática)': 'Bank Transfer (Auto)',
                    'Cartão de Crédito (Automático)': 'Credit Card (Auto)',
                    'Cheque Eletrônico': 'Electronic Check',
                    'Cheque por Carta': 'Mailed Check'
                })
                fig_pay = px.bar(
                    df_pay,
                    x='churn_probability',
                    y='metodo_pagamento',
                    orientation='h',
                    color='churn_probability',
                    color_continuous_scale=px.colors.sequential.Reds,
                    labels={'churn_probability': 'Average Risk', 'metodo_pagamento': ''}
                )
                fig_pay.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=280, showlegend=False)
                st.plotly_chart(fig_pay, use_container_width=True)
                
            with col_d2:
                st.markdown("##### Risk: Seniors vs. Non-Seniors")
                df_age = df_pred.groupby('idoso')['churn_probability'].mean().reset_index()
                df_age['idoso'] = df_age['idoso'].replace({0.0: 'Non-Senior Citizen', 1.0: 'Senior Citizen'})
                fig_age = px.bar(
                    df_age,
                    x='idoso',
                    y='churn_probability',
                    color='idoso',
                    color_discrete_sequence=['#1B365D', '#EF4444'],
                    labels={'churn_probability': 'Average Risk', 'idoso': ''}
                )
                fig_age.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=280, showlegend=False)
                st.plotly_chart(fig_age, use_container_width=True)
