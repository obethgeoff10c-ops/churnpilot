import streamlit as st
import pandas as pd
import numpy as np
import io
from datetime import datetime
from services.model_service import load_active_champion
from services.retention_service import generate_retention_recommendations
from services.segmentation_service import classify_customer
from services.report_service import generate_csv_report, generate_excel_report
from services.db_service import add_audit_log

def render_batch_predict():
    """Renders the Batch Prediction page containing CSV file uploaders and predictors."""
    st.markdown('<h1 style="color: #1B365D; margin-bottom: 8px;">Batch Prediction Engine</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color: #64748B; margin-bottom: 28px;">Process Mass Customer Churn Risk Assessments & Compile Retention Offer Exports</p>', unsafe_allow_html=True)

    # 1. Check active champion model
    champion_payload = load_active_champion()
    if not champion_payload:
        st.warning("⚠️ No active machine learning model found. Please go to Settings/Admin page to train and select a champion model first.")
        return

    model = champion_payload['model']
    preprocessor = champion_payload['preprocessor']
    model_name = champion_payload['model_name']

    # 2. Offer template download
    st.markdown("#### 📂 Download CSV Input Template")
    st.write("Ensure your columns exactly match the naming structure in our database. Download a clean sample template to test:")
    
    # Construct a sample row
    sample_df = pd.DataFrame([{
        'genero': 'Feminino',
        'idoso': 0,
        'parceiro': 'Sim',
        'dependentes': 'Não',
        'tempoDeServico': 24.0,
        'ServicoTelefone': 'Sim',
        'MultiLinhas': 'Sim',
        'ServicoInternet': 'Fibra óptica',
        'ServicoSegurancaCyber': 'Sim',
        'ServicoBackup': 'Não',
        'SeguroDispositivos': 'Sim',
        'ServicoSuporteTecnico': 'Sim',
        'StreamingTV': 'Não',
        'StreamingFilmes': 'Sim',
        'Contrato': '1 Ano',
        'BillingDigital': 'Sim',
        'MetodoPagamento': 'Cartão de Crédito (Automático)',
        'FaturaMensal': 85.50,
        'FaturaTotal': 2052.00,
        'NumTickets': 1.0,
        'NumTicketsTecnico': 1.0
    }])
    
    csv_buffer = io.StringIO()
    sample_df.to_csv(csv_buffer, index=False)
    st.download_button(
        label="📥 Download Sample Template CSV",
        data=csv_buffer.getvalue(),
        file_name="churnsense_input_template.csv",
        mime="text/csv"
    )

    st.markdown("---")
    
    # 3. File Upload
    st.markdown("#### 📤 Upload Customer Data File")
    uploaded_file = st.file_uploader("Upload CSV or Excel file of customers:", type=['csv', 'xlsx'])
    
    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith('.csv'):
                # Try both separators
                try:
                    df_input = pd.read_csv(uploaded_file, sep=';')
                    if len(df_input.columns) <= 1:
                        df_input = pd.read_csv(uploaded_file, sep=',')
                except Exception:
                    df_input = pd.read_csv(uploaded_file)
            else:
                df_input = pd.read_excel(uploaded_file)
                
            st.success(f"File uploaded successfully! Loaded **{len(df_input)}** rows.")
            
            # Simple column validator
            required_cols = ['tempoDeServico', 'FaturaMensal', 'FaturaTotal']
            missing = [c for c in required_cols if c not in df_input.columns]
            if missing:
                st.error(f"Missing required numeric columns: {', '.join(missing)}. Please verify your file contains the template schema.")
                return
                
            # Submit action
            if st.button("🚀 Process Batch Churn Risk Analysis", use_container_width=True):
                with st.spinner("Processing batch pipeline (Cleaning, Scaling, Encoding, Classifying)..."):
                    
                    # Preprocess and Predict
                    X_encoded = preprocessor.transform(df_input)
                    probabilities = model.predict_proba(X_encoded)[:, 1]
                    predictions = model.predict(X_encoded)
                    
                    # Calculate segment, risk tier, health score, expected LTV, and action lists
                    results = []
                    
                    for i, (idx, row) in enumerate(df_input.iterrows()):
                        prob = float(probabilities[i])
                        pred = int(predictions[i])
                        
                        cust_dict = dict(row)
                        segment, tags = classify_customer(cust_dict, prob)
                        rec_data = generate_retention_recommendations(cust_dict, prob)
                        
                        risk_tier = rec_data['priority'] + " Risk"
                        health_score = max(0.0, min(100.0, (1 - prob) * 100 - float(row.get('NumTickets', 0)) * 10))
                        
                        # Set customer ID
                        cust_id = row.get('customer_id', row.get('Customer ID', f"CS-BATCH-{i + 20000}"))
                        
                        results.append({
                            'Customer ID': cust_id,
                            'Churn Risk (%)': f"{prob:.1%}",
                            'risk_tier': risk_tier,
                            'Health Score': round(health_score, 1),
                            'Segment': segment,
                            'Suggested Action': rec_data['actions'][0]['action'],
                            'Offer Details': rec_data['actions'][0]['detail'],
                            'Monthly Charges ($)': float(row.get('FaturaMensal', 0.0)),
                            'Revenue at Risk ($)': float(row.get('FaturaMensal', 0.0)) if risk_tier == "High Risk" else 0.0,
                            'Tenure (Mo)': int(row.get('tempoDeServico', 0))
                        })
                        
                    # Create results DataFrame
                    df_results = pd.DataFrame(results)
                    
                    # Audit logging
                    username = st.session_state.get('user', {}).get('username', 'analyst')
                    add_audit_log(username, "Batch Inference Run", f"File: {uploaded_file.name} | Records: {len(df_input)}")
                    
                    # Render results previews
                    st.markdown("---")
                    st.markdown("### 📊 Assessment Summary & Highlights")
                    
                    # Count high risk
                    high_risk_count = len(df_results[df_results['risk_tier'] == 'High Risk'])
                    rev_at_risk = df_results['Revenue at Risk ($)'].sum()
                    
                    res_col1, res_col2, res_col3 = st.columns(3)
                    with res_col1:
                        st.metric("Total Records Processed", len(df_results))
                    with res_col2:
                        st.metric("High Risk Accounts Flagged", high_risk_count, delta=f"{high_risk_count/len(df_results):.1%} of batch", delta_color="inverse")
                    with res_col3:
                        st.metric("Monthly Revenue at Risk", f"${rev_at_risk:,.2f}")
                        
                    # Data Preview table
                    st.markdown("##### Batch Results Preview (First 50 Rows)")
                    st.dataframe(df_results.head(50), use_container_width=True)
                    
                    # Exporter triggers
                    st.markdown("#### 📥 Download Compiled Output Spreadsheets")
                    st.write("Retrieve the finished analysis complete with health scores, risk segments, and next best action retention plans:")
                    
                    # Compile file paths using report service
                    csv_filename = f"batch_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                    xls_filename = f"batch_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                    
                    # We pass raw list dicts
                    csv_path = generate_csv_report(results, csv_filename)
                    xls_path = generate_excel_report(results, xls_filename)
                    
                    # Offer download downloads
                    col_dl1, col_dl2 = st.columns(2)
                    
                    with col_dl1:
                        with open(csv_path, 'rb') as f:
                            st.download_button(
                                label="📥 Download Batch Results (CSV)",
                                data=f.read(),
                                file_name=csv_filename,
                                mime="text/csv",
                                use_container_width=True
                            )
                            
                    with col_dl2:
                        with open(xls_path, 'rb') as f:
                            st.download_button(
                                label="📥 Download Styled Batch Results (Excel)",
                                data=f.read(),
                                file_name=xls_filename,
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                use_container_width=True
                            )
        except Exception as e:
            st.error(f"Error parsing uploaded file: {e}")
