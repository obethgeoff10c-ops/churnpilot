import streamlit as st
import pandas as pd
from services.db_service import search_customers, get_customer_by_id, get_manager_notes, add_manager_note, get_db_connection
from services.auth_service import check_permission
from datetime import datetime, timedelta

def render_customer_explorer():
    """Renders the Customer Explorer page containing customer profiles, notes, and milestones."""
    st.markdown('<h1 style="color: #1B365D; margin-bottom: 8px;">Customer Explorer</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color: #64748B; margin-bottom: 28px;">Query Customer Profiles, Log Notes, and Browse Historical Milestones</p>', unsafe_allow_html=True)

    # 1. Sidebar Search & Filter
    search_col1, search_col2 = st.columns([3, 1])
    with search_col1:
        query = st.text_input("Search Customer ID, Payment Method, or Contract...", placeholder="e.g. CS-10024, DSL, Cheque...")
    with search_col2:
        segment = st.selectbox("Filter Segment", ["All", "VIP", "Premium", "Loyal", "New", "Dormant", "Standard"])

    # 2. Query data
    customers = search_customers(query=query, segment=segment, limit=100)
    
    if not customers:
        st.info("No matching customers found.")
        return

    # Render results table
    df_grid = pd.DataFrame(customers)
    
    # Format grid display
    display_cols = {
        'customer_id': 'Customer ID',
        'contrato': 'Contract Type',
        'segment': 'Segment',
        'fatura_mensal': 'Monthly Charge',
        'fatura_total': 'Total Charges',
        'tempo_de_servico': 'Tenure (Mo)',
        'health_score': 'Health Score'
    }
    
    # Check if necessary columns exist
    present_cols = [c for c in display_cols.keys() if c in df_grid.columns]
    df_display = df_grid[present_cols].rename(columns=display_cols)
    
    st.markdown("##### Customer Accounts Directory (Click row checkbox to view profile details)")
    
    # Selection mechanism using streamlist dataframe selection or index selection box
    selected_idx = st.selectbox("Select Customer to inspect details:", df_display.index, format_func=lambda idx: f"{df_display.loc[idx, 'Customer ID']} | Segment: {df_display.loc[idx, 'Segment']} | MRR: ${df_display.loc[idx, 'Monthly Charge']:.2f}")
    
    selected_cust_id = df_display.loc[selected_idx, 'Customer ID']
    
    st.markdown("---")
    
    # 3. Customer Profile View
    cust_data = get_customer_by_id(selected_cust_id)
    if not cust_data:
        st.error("Error loading selected customer profile.")
        return
        
    st.markdown(f"### 👤 Customer Profile: **{selected_cust_id}**")
    
    col_details, col_timeline = st.columns(2)
    
    with col_details:
        st.markdown("#### 📑 Contract & Account Metadata")
        
        # Details grid
        st.write(f"**Gender / Senior Citizen**: {cust_data['genero']} / {'Yes' if cust_data['idoso'] == 1 else 'No'}")
        st.write(f"**Partner / Dependents**: {cust_data['parceiro']} / {cust_data['dependentes']}")
        st.write(f"**Tenure / Contract Type**: {cust_data['tempo_de_servico']:.0f} months / {cust_data['contrato']}")
        st.write(f"**Monthly Billing Charges**: ${cust_data['fatura_mensal']:.2f}/mo (Total Billed: ${cust_data['fatura_total']:.2f})")
        st.write(f"**Payment Setup**: {cust_data['metodo_pagamento']} (Paperless: {cust_data['billing_digital']})")
        
        st.markdown("#### 🔌 Subscribed Services")
        servs = []
        if cust_data['servico_telefone'] == 'Sim': 
            servs.append(f"Phone line ({cust_data['multi_linhas']})")
        if cust_data['servico_internet'] != 'Não': 
            servs.append(f"Internet connection ({cust_data['servico_internet']})")
        if cust_data['servico_seguranca_cyber'] == 'Sim': 
            servs.append("Online Security")
        if cust_data['servico_backup'] == 'Sim': 
            servs.append("Cloud Backup")
        if cust_data['seguro_dispositivos'] == 'Sim': 
            servs.append("Device Protection")
        if cust_data['servico_suporte_tecnico'] == 'Sim': 
            servs.append("Premium Tech Support")
        if cust_data['streaming_tv'] == 'Sim': 
            servs.append("Streaming TV Addon")
        if cust_data['streaming_filmes'] == 'Sim': 
            servs.append("Streaming Movies Addon")
            
        st.markdown(", ".join(servs) if servs else "No active subscriptions")
        
        # Manager Notes Section
        st.markdown("#### 💬 Account Manager Activity Logs")
        
        user_role = st.session_state.get('user', {}).get('role', 'Viewer')
        username = st.session_state.get('user', {}).get('username', 'viewer')
        
        # Add comment input - Restricted to Manager and Admin
        if check_permission(user_role, "Manager"):
            with st.form("new_note_form", clear_on_submit=True):
                new_note = st.text_area("Add retention note / comment:", placeholder="e.g. Called customer to offer 20% renewal discount. They requested time to consider...")
                submitted_note = st.form_submit_button("💾 Save Activity Note")
                
            if submitted_note and new_note:
                add_manager_note(selected_cust_id, new_note, username)
                st.success("Activity note saved!")
                st.rerun()
        else:
            st.warning("🔒 Viewer account has read-only access. Saving comments is restricted to Managers and Admins.")
            
        # Display existing comments
        notes = get_manager_notes(selected_cust_id)
        if notes:
            for note in notes:
                st.markdown(
                    f"""
                    <div style="background-color: #F8FAFC; border: 1px solid #F1F5F9; border-radius: 6px; padding: 10px; margin-bottom: 8px;">
                        <span style="font-size: 11px; font-weight: 700; color: #1B365D;">{note['created_by'].upper()}</span> &bull; 
                        <span style="font-size: 11px; color: #64748B;">{note['created_at']}</span><br/>
                        <span style="font-size: 13px; color: #334155;">{note['note']}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            st.info("No activity notes logged for this customer account.")

    with col_timeline:
        st.markdown("#### 🕒 Customer Milestones Timeline")
        
        # Formulate timeline events
        tenure_months = int(cust_data['tempo_de_servico'])
        join_date = (datetime.now() - timedelta(days=30 * tenure_months)).strftime('%Y-%m-%d')
        
        # Check prediction history for this customer
        predictions_history = []
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM predictions WHERE customer_id = ? ORDER BY prediction_date DESC", (selected_cust_id,))
            predictions_history = [dict(row) for row in cursor.fetchall()]
            conn.close()
        except Exception:
            pass
            
        st.markdown('<div class="timeline">', unsafe_allow_html=True)
        
        # Event 1: Last Risk prediction
        if predictions_history:
            last_pred = predictions_history[0]
            risk_color = "#EF4444" if last_pred['risk_tier'] == "High Risk" else "#F59E0B" if last_pred['risk_tier'] == "Medium Risk" else "#10B981"
            st.markdown(
                f"""
                <div class="timeline-item">
                    <div class="timeline-marker" style="background: {risk_color}; box-shadow: 0 0 0 2px {risk_color};"></div>
                    <div class="timeline-date">Assessed: {last_pred['prediction_date']}</div>
                    <div class="timeline-content">
                        <b>Risk Assessment Run</b>: Churn risk calculated at <span style="color: {risk_color}; font-weight: 700;">{last_pred['churn_probability']:.1%}</span>.<br/>
                        <b>Risk Tier</b>: {last_pred['risk_tier']}<br/>
                        <b>Suggested Next Offer</b>: {last_pred['recommended_action']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
        # Event 2: Tech support problems
        tech_tickets = int(cust_data['num_tickets_tecnico'])
        if tech_tickets > 0:
            st.markdown(
                f"""
                <div class="timeline-item">
                    <div class="timeline-marker" style="background: #D97706; box-shadow: 0 0 0 2px #D97706;"></div>
                    <div class="timeline-date">Recent Support Complaints</div>
                    <div class="timeline-content">
                        Customer reported <b>{tech_tickets} technical support issues</b>. Router issues or line dropouts reported. Support tickets total: {int(cust_data['num_tickets'])}.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
        # Event 3: Billing settings
        st.markdown(
            f"""
            <div class="timeline-item">
                <div class="timeline-marker" style="background: #1B365D; box-shadow: 0 0 0 2px #1B365D;"></div>
                <div class="timeline-date">Payment Channel Configuration</div>
                <div class="timeline-content">
                    Account configured with <b>{cust_data['metodo_pagamento']}</b>. Billing set to <b>{'Digital Paperless' if cust_data['billing_digital'] == 'Sim' else 'Physical invoices'}</b>.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Event 4: Contract change
        st.markdown(
            f"""
            <div class="timeline-item">
                <div class="timeline-marker" style="background: #1B365D; box-shadow: 0 0 0 2px #1B365D;"></div>
                <div class="timeline-date">Plan Contract Active</div>
                <div class="timeline-content">
                    Subscribed to a <b>{cust_data['contrato']}</b> plan. Monthly charges are billed at ${cust_data['fatura_mensal']:.2f}/mo.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Event 5: Signup
        st.markdown(
            f"""
            <div class="timeline-item">
                <div class="timeline-marker" style="background: #10B981; box-shadow: 0 0 0 2px #10B981;"></div>
                <div class="timeline-date">Joined Platform: {join_date}</div>
                <div class="timeline-content">
                    Account activated. Customer signed contract for services. Initial setup complete.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.markdown('</div>', unsafe_allow_html=True)
