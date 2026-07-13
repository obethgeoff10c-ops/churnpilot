import streamlit as st
import pandas as pd
from services.db_service import get_retention_campaigns, get_db_connection, add_manager_note, add_audit_log
from services.auth_service import check_permission

def render_retention_center():
    """Renders the Retention Center manager workflow page."""
    st.markdown('<h1 style="color: #1B365D; margin-bottom: 8px;">Retention Operations Center</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color: #64748B; margin-bottom: 28px;">Manage Active Loyalty Campaigns, Track High-Risk Pipelines, and Log Customer Interventions</p>', unsafe_allow_html=True)

    user_role = st.session_state.get('user', {}).get('role', 'Viewer')
    username = st.session_state.get('user', {}).get('username', 'viewer')

    # Tab 1: Active Campaigns, Tab 2: High Risk Pipeline, Tab 3: Campaign Setup
    tabs_list = ["🎯 Active Loyalty Campaigns", "🚨 High Risk Outreach Pipeline"]
    if check_permission(user_role, "Manager"):
        tabs_list.append("➕ Configure New Campaign")
        
    tabs = st.tabs(tabs_list)
    
    # --- TAB 1: ACTIVE CAMPAIGNS ---
    with tabs[0]:
        st.markdown("### Active Loyalty & Save Offers")
        st.write("These offers are currently integrated into the AI next-best-action rules engine matching algorithms:")
        
        campaigns = get_retention_campaigns()
        if campaigns:
            for camp in campaigns:
                st.markdown(
                    f"""
                    <div style="background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 20px; margin-bottom: 14px; box-shadow: 0 1px 3px rgba(0,0,0,0.02);">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <span style="font-size: 16px; font-weight: 700; color: #1B365D;">{camp['name']}</span>
                            <span class="badge badge-vip" style="font-size: 10px; padding: 4px 8px;">ACTIVE</span>
                        </div>
                        <p style="color: #334155; font-size: 14px; margin-top: 8px; margin-bottom: 12px;">{camp['description']}</p>
                        <div style="font-size: 12px; color: #64748B; font-weight: 500;">
                            Offer discount: <b style="color: #10B981;">{camp['discount_percent']}% off</b> | 
                            Required Contract Commitment: <b style="color: #1B365D;">{camp['contract_required']}</b>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            st.info("No active retention campaigns registered in database.")
            
    # --- TAB 2: HIGH RISK OUTREACH ---
    with tabs[1]:
        st.markdown("### High Churn-Risk Outreach Dashboard")
        st.write("The following customer accounts are marked as High Risk. Outbound client save calls are recommended:")
        
        # Load high risk accounts from predictions table
        high_risk_list = []
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.customer_id, p.churn_probability, p.recommended_action, p.prediction_date, c.fatura_mensal, c.contrato, c.segment
                FROM predictions p 
                JOIN customers c ON p.customer_id = c.customer_id
                WHERE p.risk_tier = 'High Risk' AND p.id IN (
                    SELECT MAX(id) FROM predictions GROUP BY customer_id
                )
                ORDER BY p.churn_probability DESC
            """)
            high_risk_list = [dict(row) for row in cursor.fetchall()]
            conn.close()
        except Exception as e:
            st.error(f"Error loading outreach pipeline: {e}")
            
        if high_risk_list:
            for item in high_risk_list:
                cust_id = item['customer_id']
                st.markdown(
                    f"""
                    <div style="background-color: #FFF5F5; border-left: 5px solid #EF4444; border-radius: 4px 8px 8px 4px; padding: 16px; margin-bottom: 12px;">
                        <div style="display: flex; justify-content: space-between;">
                            <span style="font-size: 15px; font-weight: 700; color: #991B1B;">Account: {cust_id} ({item['segment'].upper()})</span>
                            <span style="font-size: 14px; font-weight: 700; color: #EF4444;">Risk: {item['churn_probability']:.1%}</span>
                        </div>
                        <div style="font-size: 13px; color: #334155; margin-top: 6px;">
                            Active Plan: <b>{item['contrato']}</b> | Monthly Revenue Value: <b>${item['fatura_mensal']:.2f}/mo</b><br/>
                            Assessed Date: <i>{item['prediction_date']}</i>
                        </div>
                        <div style="margin-top: 10px; background-color: #FFFFFF; border: 1px solid #FCA5A5; border-radius: 6px; padding: 10px; font-size: 13px;">
                            💡 <b>Next Best Offer Action:</b> {item['recommended_action']}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
                # Expand action form for Managers and Admins
                if check_permission(user_role, "Manager"):
                    with st.expander(f"📞 Log Action Outcomes for {cust_id}"):
                        with st.form(f"action_form_{cust_id}"):
                            status_outcome = st.selectbox(
                                "Contact Resolution Status",
                                ["Offered Contract Renewal - Accepted", "Offered Contract Renewal - Rejected", "Technical Issue Escalated", "Customer Callback Scheduled"],
                                key=f"status_{cust_id}"
                            )
                            action_note = st.text_area("Customer feedback details / comments:", key=f"note_{cust_id}")
                            
                            sub_action = st.form_submit_button("Log Outreach Outcome")
                            if sub_action and action_note:
                                log_note_msg = f"Outreach Resolution: [{status_outcome}] - {action_note}"
                                add_manager_note(cust_id, log_note_msg, username)
                                add_audit_log(username, "Logged Churn Save Outreach Outcome", f"Cust ID: {cust_id} | Status: {status_outcome}")
                                st.success("Outreach outcome logged to timeline history!")
                                st.rerun()
                else:
                    st.caption("🔒 Logging outreach actions is restricted to Managers and Admins.")
        else:
            st.success("🎉 Excellent! No accounts are flagged as High Risk currently. All customer churn vectors are stabilized.")

    # --- TAB 3: CONFIGURE CAMPAIGN (MANAGERS ONLY) ---
    if check_permission(user_role, "Manager"):
        with tabs[2]:
            st.markdown("### Create New Retention Offer / Campaign")
            st.write("Add a new promotional campaign. Once submitted, this promotion becomes live in the next-best-action rules mapping:")
            
            with st.form("new_campaign_form"):
                camp_name = st.text_input("Campaign Name:", placeholder="e.g. Fiber Upgrade Loyalty Incentive")
                camp_desc = st.text_area("Campaign Description:", placeholder="e.g. Offer high-risk copper DSL internet subscribers a free fiber installation and $10 loyalty discount if they sign a 2-Year Contract.")
                
                col1, col2 = st.columns(2)
                with col1:
                    camp_disc = st.number_input("Discount Percent (%)", min_value=0.0, max_value=100.0, value=15.0, step=1.0)
                with col2:
                    camp_contract = st.selectbox("Required Contract commitment", ["Month-to-month", "1 Ano", "2 Anos"])
                    
                sub_camp = st.form_submit_button("📢 Launch Active Campaign")
                
            if sub_camp and camp_name and camp_desc:
                try:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute("""
                        INSERT INTO retention_campaigns (name, description, discount_percent, contract_required)
                        VALUES (?, ?, ?, ?)
                    """, (camp_name, camp_desc, camp_disc, camp_contract))
                    conn.commit()
                    conn.close()
                    
                    add_audit_log(username, "Created Retention Campaign", f"Name: {camp_name} | Disc: {camp_disc}%")
                    st.success(f"Campaign '{camp_name}' is now active and live in the recommendation system!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error launching campaign: {e}")
