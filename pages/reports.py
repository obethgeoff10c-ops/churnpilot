import streamlit as st
import os
import pandas as pd
from services.db_service import get_db_kpis, get_db_connection, add_audit_log
from services.report_service import generate_csv_report, generate_excel_report, generate_pdf_report
from datetime import datetime

def render_reports():
    """Renders the Reports and Exports compile page."""
    st.markdown('<h1 style="color: #1B365D; margin-bottom: 8px;">Reports & Exports</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color: #64748B; margin-bottom: 28px;">Compile and Download Executive PDF Summaries or Styled Excel Risk Registers</p>', unsafe_allow_html=True)

    # 1. Fetch recent predictions count
    prediction_count = 0
    predictions_list = []
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.*, c.fatura_mensal, c.contrato, c.segment, c.num_tickets, c.num_tickets_tecnico
            FROM predictions p 
            JOIN customers c ON p.customer_id = c.customer_id
            WHERE p.id IN (SELECT MAX(id) FROM predictions GROUP BY customer_id)
        """)
        predictions_list = [dict(row) for row in cursor.fetchall()]
        prediction_count = len(predictions_list)
        conn.close()
    except Exception as e:
        st.error(f"Error querying active prediction records: {e}")

    if prediction_count == 0:
        st.info("📊 No active predictions logged in database. Run single predictions or batch analyses first to compile records.")
        return

    # Reports controls
    st.write(f"The platform contains **{prediction_count}** unique customer predictions logs available for reporting.")
    
    st.markdown("### Select Report Format to Compile")
    
    col_pdf, col_xls, col_csv = st.columns(3)
    
    username = st.session_state.get('user', {}).get('username', 'viewer')
    
    with col_pdf:
        st.markdown(
            """
            <div style="background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 16px; text-align: center; margin-bottom: 12px;">
                <span style="font-size: 32px;">📄</span><br/>
                <span style="font-size: 14px; font-weight: 700; color: #1B365D;">Executive PDF Summary</span><br/>
                <span style="font-size: 11px; color: #64748B;">Includes KPIs and High Risk Outreach list.</span>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("Compile Executive PDF", use_container_width=True):
            with st.spinner("Generating document..."):
                kpis = get_db_kpis()
                
                # Fetch top high risk accounts
                top_risk = sorted(predictions_list, key=lambda x: x['churn_probability'], reverse=True)[:10]
                
                # Adapt columns matching report signature
                # get_db_kpis returns: total_customers, mrr, avg_tenure, dormant_count
                kpi_report_format = {
                    'Total MRR': f"${kpis['mrr']:,}",
                    'Avg Tenure': f"{kpis['avg_tenure']} Mo",
                    'Client Profiles': f"{kpis['total_customers']:,}",
                    'Risk Accounts': f"{len([p for p in predictions_list if p['risk_tier'] == 'High Risk'])}"
                }
                
                filepath = generate_pdf_report(kpi_report_format, top_risk)
                add_audit_log(username, "Compiled PDF Report", f"Path: {os.path.basename(filepath)}")
                
                with open(filepath, 'rb') as f:
                    st.download_button(
                        label="📥 Download PDF Document",
                        data=f.read(),
                        file_name=os.path.basename(filepath),
                        mime="application/pdf",
                        use_container_width=True
                    )
                st.success("Executive PDF ready!")

    with col_xls:
        st.markdown(
            """
            <div style="background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 16px; text-align: center; margin-bottom: 12px;">
                <span style="font-size: 32px;">📊</span><br/>
                <span style="font-size: 14px; font-weight: 700; color: #10B981;">Styled Excel Summary</span><br/>
                <span style="font-size: 11px; color: #64748B;">Includes risk tiers conditional formatting.</span>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("Compile Styled Excel", use_container_width=True):
            with st.spinner("Compiling workbook..."):
                filepath = generate_excel_report(predictions_list)
                add_audit_log(username, "Compiled Excel Report", f"Path: {os.path.basename(filepath)}")
                
                with open(filepath, 'rb') as f:
                    st.download_button(
                        label="📥 Download Excel Workbook",
                        data=f.read(),
                        file_name=os.path.basename(filepath),
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
                st.success("Excel summary ready!")

    with col_csv:
        st.markdown(
            """
            <div style="background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 16px; text-align: center; margin-bottom: 12px;">
                <span style="font-size: 32px;">📥</span><br/>
                <span style="font-size: 14px; font-weight: 700; color: #475569;">Raw Churn Dataset</span><br/>
                <span style="font-size: 11px; color: #64748B;">Full prediction attributes table (CSV).</span>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("Compile CSV Data", use_container_width=True):
            with st.spinner("Compiling data..."):
                filepath = generate_csv_report(predictions_list)
                add_audit_log(username, "Compiled CSV Report", f"Path: {os.path.basename(filepath)}")
                
                with open(filepath, 'rb') as f:
                    st.download_button(
                        label="📥 Download CSV Dataset",
                        data=f.read(),
                        file_name=os.path.basename(filepath),
                        mime="text/csv",
                        use_container_width=True
                    )
                st.success("CSV file ready!")
