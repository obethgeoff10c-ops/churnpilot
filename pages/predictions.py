import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from services.model_service import load_active_champion
from services.retention_service import generate_retention_recommendations
from services.segmentation_service import classify_customer
from services.explain_service import explain_prediction
from services.db_service import log_prediction, add_audit_log

def render_predictions():
    """Renders the single customer churn prediction and risk assessment page."""
    st.markdown('<h1 style="color: #1B365D; margin-bottom: 8px;">Customer Risk Predictor</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color: #64748B; margin-bottom: 28px;">Assess Churn Probabilities, Explain Drivers, and Action Retention Offers</p>', unsafe_allow_html=True)
    
    # 1. Load active champion model
    champion_payload = load_active_champion()
    if not champion_payload:
        st.warning("⚠️ No active machine learning model found. Please go to Settings/Admin page to train and select a champion model first.")
        return

    model_name = champion_payload['model_name']
    model_metrics = champion_payload['metrics']
    st.info(f"💡 Active Champion Model: **{model_name}** | Validation F1-Score: **{model_metrics['f1']:.2%}**")

    # 2. Render customer attributes input form
    with st.form("prediction_form"):
        st.markdown("### 📋 Enter Customer Profile Characteristics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### 👤 Demographics & Status")
            genero = st.selectbox("Gender (Gênero)", ["Masculino", "Feminino"])
            idoso = st.selectbox("Senior Citizen (Idoso)", ["Não", "Sim"])
            parceiro = st.selectbox("Has Partner (Parceiro)", ["Não", "Sim"])
            dependentes = st.selectbox("Has Dependents (Dependentes)", ["Não", "Sim"])
            
            st.markdown("##### 💼 Account Details")
            tempoDeServico = st.slider("Tenure in Months (Tempo de Serviço)", min_value=0, max_value=72, value=12)
            contrato = st.selectbox("Contract Type (Contrato)", ["Mensal", "1 Ano", "2 Anos"])
            billing_digital = st.selectbox("Paperless Billing (Faturamento Digital)", ["Sim", "Não"])
            metodo_pagamento = st.selectbox("Payment Method (Método de Pagamento)", [
                "Cheque Eletrônico", 
                "Cartão de Crédito (Automático)", 
                "Transferência Bancária (Automática)", 
                "Cheque por Carta"
            ])
            
        with col2:
            st.markdown("##### 🔌 Services Subscribed")
            servico_telefone = st.selectbox("Phone Service (Serviço de Telefone)", ["Sim", "Não"])
            multi_linhas = st.selectbox("Multiple Phone Lines", ["Não", "Sim"])
            servico_internet = st.selectbox("Internet Service Provider", ["Fibra óptica", "DSL", "Não"])
            
            st.markdown("##### 🔒 Add-on Value Services")
            servico_seguranca_cyber = st.selectbox("Cyber Security Service", ["Não", "Sim"])
            servico_backup = st.selectbox("Cloud Backup Service", ["Não", "Sim"])
            seguro_dispositivos = st.selectbox("Device Protection Plan", ["Não", "Sim"])
            servico_suporte_tecnico = st.selectbox("Premium Technical Support", ["Não", "Sim"])
            streaming_tv = st.selectbox("Streaming TV Service", ["Não", "Sim"])
            streaming_filmes = st.selectbox("Streaming Movies Service", ["Não", "Sim"])

            st.markdown("##### 💰 Billing & Friction")
            fatura_mensal = st.number_input("Monthly Charge ($) (Fatura Mensal)", min_value=0.0, max_value=250.0, value=75.0, step=1.0)
            fatura_total = st.number_input("Total Charges ($) (Fatura Total)", min_value=0.0, max_value=10000.0, value=fatura_mensal * tempoDeServico, step=10.0)
            num_tickets = st.slider("Number of Customer Support Tickets", min_value=0, max_value=10, value=0)
            num_tickets_tecnico = st.slider("Number of Tech Issue Tickets", min_value=0, max_value=10, value=0)

        # Form Submit
        submitted = st.form_submit_button("🔮 Run Churn Assessment", use_container_width=True)

    if submitted:
        # 3. Compile data
        input_data = {
            'genero': genero,
            'idoso': 1.0 if idoso == "Sim" else 0.0,
            'parceiro': parceiro,
            'dependentes': dependentes,
            'tempoDeServico': float(tempoDeServico),
            'ServicoTelefone': servico_telefone,
            'MultiLinhas': multi_linhas,
            'ServicoInternet': servico_internet,
            'ServicoSegurancaCyber': servico_seguranca_cyber,
            'ServicoBackup': servico_backup,
            'SeguroDispositivos': seguro_dispositivos,
            'ServicoSuporteTecnico': servico_suporte_tecnico,
            'StreamingTV': streaming_tv,
            'StreamingFilmes': streaming_filmes,
            'Contrato': contrato,
            'BillingDigital': billing_digital,
            'MetodoPagamento': metodo_pagamento,
            'FaturaMensal': float(fatura_mensal),
            'FaturaTotal': float(fatura_total),
            'NumTickets': float(num_tickets),
            'NumTicketsTecnico': float(num_tickets_tecnico)
        }

        # 4. Predict
        try:
            preprocessor = champion_payload['preprocessor']
            model = champion_payload['model']
            
            X_encoded = preprocessor.transform_dict(input_data)
            churn_prob = float(model.predict_proba(X_encoded)[0][1])
            churn_pred = int(model.predict(X_encoded)[0])
        except Exception as e:
            st.error(f"Error executing prediction pipeline: {e}")
            return

        # 5. Calculate segment and health
        segment, tags = classify_customer(input_data, churn_prob)
        rec_data = generate_retention_recommendations(input_data, churn_prob)
        risk_tier = rec_data['priority'] + " Risk"
        health_score = max(0.0, min(100.0, (1 - churn_prob) * 100 - num_tickets * 10))
        
        # Log to DB
        customer_id_mock = f"CS-NEW-{np.random.randint(1000, 9999)}"
        log_prediction(
            customer_id=customer_id_mock,
            churn_prob=churn_prob,
            churn_predicted=churn_pred,
            risk_tier=risk_tier,
            reason=", ".join([f"{f}: {v:.2f}" for f, v in explain_prediction(input_data)[:3]]),
            action=rec_data['actions'][0]['action'],
            confidence=0.85 if (churn_prob > 0.8 or churn_prob < 0.2) else 0.65,
            revenue=fatura_mensal
        )
        
        username = st.session_state.get('user', {}).get('username', 'analyst')
        add_audit_log(username, "Predict Single Customer", f"ID: {customer_id_mock} | Risk: {churn_prob:.1%}")

        # 6. Render premium results dashboard
        st.markdown("---")
        st.markdown(f"### 📈 Retention Risk Assessment: **{customer_id_mock}**")
        
        # KPI Row
        res_col1, res_col2, res_col3, res_col4 = st.columns(4)
        
        with res_col1:
            st.markdown(
                f"""
                <div class="kpi-card" style="border-top: 4px solid #1B365D;">
                    <div class="kpi-title">Customer Health Score</div>
                    <div class="kpi-value">{health_score:.1f}/100</div>
                    <div class="kpi-subtext">{'Excellent' if health_score > 80 else 'Healthy' if health_score > 60 else 'Critical Attention'}</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
        with res_col2:
            st.markdown(
                f"""
                <div class="kpi-card" style="border-top: 4px solid #4C1D95;">
                    <div class="kpi-title">Expected Lifetime Value</div>
                    <div class="kpi-value">${fatura_mensal * max(tempoDeServico, 1.0):,.2f}</div>
                    <div class="kpi-subtext">Segment: <b>{segment.upper()}</b></div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
        with res_col3:
            st.markdown(
                f"""
                <div class="kpi-card" style="border-top: 4px solid #B91C1C;">
                    <div class="kpi-title">Revenue Impact</div>
                    <div class="kpi-value">${fatura_mensal:,.2f}/mo</div>
                    <div class="kpi-subtext">At Risk MRR</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
        with res_col4:
            st.markdown(
                f"""
                <div class="kpi-card" style="border-top: 4px solid #0D9488;">
                    <div class="kpi-title">Risk Priority Level</div>
                    <div class="kpi-value">{rec_data['priority'].upper()}</div>
                    <div class="kpi-subtext">Tier: <b>{risk_tier.upper()}</b></div>
                </div>
                """,
                unsafe_allow_html=True
            )

        # 7. Render attributions explain chart & NBA offers
        col_gauge, col_chart = st.columns(2)
        
        with col_gauge:
            st.markdown("#### 🔮 Churn Probability Gauge Meter")
            # Render a premium Plotly Gauge
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=churn_prob * 100,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Churn Probability Risk", 'font': {'size': 16}},
                gauge={
                    'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
                    'bar': {'color': "#1B365D"},
                    'bgcolor': "white",
                    'borderwidth': 2,
                    'bordercolor': "gray",
                    'steps': [
                        {'range': [0, 30], 'color': '#D1FAE5'},   # green
                        {'range': [30, 70], 'color': '#FEF3C7'},  # yellow
                        {'range': [70, 100], 'color': '#FEE2E2'}  # red
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': churn_prob * 100
                    }
                }
            ))
            fig_gauge.update_layout(height=260, margin=dict(t=30, b=10, l=10, r=10))
            st.plotly_chart(fig_gauge, use_container_width=True)

        with col_chart:
            st.markdown("#### 🔍 Driver Analysis (Feature Contribution)")
            attributions = explain_prediction(input_data)
            if attributions:
                df_attr = pd.DataFrame(attributions, columns=['Feature', 'Contribution'])
                df_attr['Direction'] = df_attr['Contribution'].apply(lambda x: 'Risk Driver (Push Churn)' if x > 0 else 'Loyalty Factor (Reduces Churn)')
                
                fig_attr = px.bar(
                    df_attr,
                    x='Contribution',
                    y='Feature',
                    color='Direction',
                    color_discrete_map={'Risk Driver (Push Churn)': '#EF4444', 'Loyalty Factor (Reduces Churn)': '#10B981'},
                    orientation='h'
                )
                fig_attr.update_layout(
                    margin=dict(t=10, b=10, l=10, r=10),
                    height=260,
                    xaxis_title="Contribution Strength",
                    yaxis_title="",
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                )
                st.plotly_chart(fig_attr, use_container_width=True)
            else:
                st.info("Attributions chart unavailable.")

        # 8. Render NBA actions & Copyable Save Email Drafts
        st.markdown("---")
        col_nba, col_email = st.columns(2)
        
        with col_nba:
            st.markdown("#### 🛡️ AI Retention Action Plan")
            st.markdown(f"**Strategy Rationale**: {rec_data['explanation']}")
            
            st.markdown("**Next Best Action Recommendation:**")
            for act in rec_data['actions']:
                st.markdown(
                    f"""
                    <div style="background-color: var(--bg-primary); border: 1px solid var(--border-color); border-radius: 8px; padding: 14px; margin-bottom: 10px;">
                        <span style="font-size: 13px; font-weight: 700; color: var(--accent-color); text-transform: uppercase;">{act['action']}</span><br/>
                        <span style="font-size: 13px; color: var(--text-primary);">{act['detail']}</span><br/>
                        <span style="font-size: 11px; font-weight: 600; color: var(--text-secondary);">Financial Impact: {act['financial_impact']} | Historical Lift: {act['success_rate']}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
            # Quick Action Button to generate PDF report
            if st.button("📥 Compile Individual Assessment PDF", key=f"dl_pdf_{customer_id_mock}"):
                st.toast("PDF compiling on server...", icon="📄")
                # Compile using report service
                from services.report_service import generate_pdf_report
                from services.db_service import get_db_kpis
                kpis = get_db_kpis()
                kpi_report_format = {
                    'Total MRR': f"${kpis['mrr']:,}",
                    'Client Profiles': f"{kpis['total_customers']:,}",
                    'Customer Health': f"{health_score:.1f}/100",
                    'Churn Risk': f"{churn_prob:.1%}"
                }
                
                # Format single customer dictionary for table view
                cust_report = [{
                    'customer_id': customer_id_mock,
                    'churn_probability': churn_prob,
                    'risk_tier': risk_tier,
                    'segment': segment,
                    'fatura_mensal': fatura_mensal,
                    'num_tickets': num_tickets,
                    'num_tickets_tecnico': num_tickets_tecnico
                }]
                filepath = generate_pdf_report(kpi_report_format, cust_report, f"report_{customer_id_mock}.pdf")
                
                with open(filepath, 'rb') as f:
                    st.download_button(
                        label="📥 Click to Download PDF",
                        data=f.read(),
                        file_name=f"churnsense_report_{customer_id_mock}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )

        with col_email:
            st.markdown("#### 📧 Copyable Customer Save Email Draft")
            st.write("Below is a customer save template generated dynamically based on active rules. Review and copy to clipboard:")
            
            # Compose Custom Save Email Text
            email_offer = rec_data['actions'][0]['detail']
            email_subject = f"Special Loyalty Offer from ChurnSense | Exclusive Discount"
            email_body = f"""Subject: Special Loyalty Offer from ChurnSense | Exclusive Discount

Dear Customer,

We sincerely value your loyalty and partnership with ChurnSense AI. 

We are writing to you today to check on your service satisfaction and present a special promotion. Our records indicate you are currently using our {contrato} plan with monthly charges of ${fatura_mensal:.2f}.

As a token of our appreciation, we would love to offer you the following upgrade:
{email_offer}

If you would like to secure this promotion, please reply directly to this email or call our priority support line at 1-800-CHURNSENSE.

Thank you for choosing ChurnSense.

Best regards,

Loyalty & Account Save Team
ChurnSense AI
"""
            st.text_area("Copy email draft below:", value=email_body, height=220)
