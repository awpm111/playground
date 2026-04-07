import streamlit as st
import pandas as pd

# Page Config
st.set_page_config(page_title="Restaurant Feasibility Tool", layout="wide")

st.title("Restaurant Feasibility & Payback Model")

# --- SIDEBAR: INPUTS ---
with st.sidebar:
    st.header("🏢 1. Startup Investment")
    buildout = st.number_input("Construction & Decor ($)", value=200000, step=10000)
    equipment = st.number_input("Kitchen & Bar Equipment ($)", value=75000, step=5000)
    liquor_lic = st.number_input("Liquor License & Permits ($)", value=4500, help="Standard Lexington All-Alcohol fee is ~$3,500.")
    working_cap = st.number_input("Working Capital (3 mo. buffer) ($)", value=40000)
    total_investment = buildout + equipment + liquor_lic + working_cap

    st.header("📈 2. Revenue Drivers")
    seats = st.slider("Total Seats", 10, 100, 45)
    avg_check = st.slider("Average Check per Guest ($)", 25, 150, 65)
    turns = st.slider("Daily Table Turns", 0.5, 4.0, 1.5, step=0.1)
    days_open = st.number_input("Days Open per Month", value=26)
    
    # Calculate revenue early so we can use it for the labor percentage display
    monthly_rev = seats * turns * avg_check * days_open

    st.header("⚖️ 3. Operating Costs")
    cogs_pct = st.slider("COGS % (Food & Beverage)", 15, 45, 28)
    
    labor_monthly = st.number_input("Monthly Labor Costs ($)", value=24000, help="Assume $15/hr minimum + payroll taxes.")
    
    # NEW: Calculate and display Labor % right here in the sidebar
    labor_pct = (labor_monthly / monthly_rev * 100) if monthly_rev > 0 else 0
    st.sidebar.markdown(f"📊 **Labor is {labor_pct:.1f}% of Revenue**")
    
    rent_monthly = st.number_input("Monthly Rent (NNN) ($)", value=8000, help="Lexington avg retail is ~$33/sq ft.")
    misc_fixed = st.number_input("Utilities & Marketing ($)", value=2500)

# --- CALCULATIONS ---
# Contribution Margin (Revenue - Variable Costs)
monthly_cogs = monthly_rev * (cogs_pct / 100)
contribution_margin = monthly_rev - monthly_cogs
cm_ratio = (contribution_margin / monthly_rev) * 100 if monthly_rev > 0 else 0

# Net Profit (Contribution Margin - Fixed Costs)
total_fixed = labor_monthly + rent_monthly + misc_fixed
monthly_net = contribution_margin - total_fixed
payback_months = total_investment / monthly_net if monthly_net > 0 else 0

# --- DASHBOARD DISPLAY ---
m1, m2, m3, m4 = st.columns(4)
m1.metric("Monthly Revenue", f"${monthly_rev:,.0f}")
m2.metric("Contribution Margin", f"${contribution_margin:,.0f}", f"{cm_ratio:.1f}%")
# NEW: Added Labor % as a sub-metric to the profit
m3.metric("Monthly Net Profit", f"${monthly_net:,.0f}", f"Labor: {labor_pct:.1f}%") 
m4.metric("Payback Period", f"{payback_months:.1f} Mo" if payback_months > 0 else "N/A")

st.divider()

# --- CONTRIBUTION MARGIN & BREAK-EVEN ---
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("📊 Profitability Structure")
    st.write("This shows how much of your MONTHLY revenue is 'consumed' by food costs vs. what is left for overhead.")
    chart_data = pd.DataFrame({
        "Category": ["COGS (Variable Cost)", "Contribution Margin"],
        "Value": [monthly_cogs, contribution_margin]
    })
    st.bar_chart(chart_data.set_index("Category"))

with col_right:
    st.subheader("🏁 Break-Even Analysis")
    be_rev = total_fixed / (cm_ratio / 100) if cm_ratio > 0 else 0
    st.info(f"""
    **Monthly Break-Even Sales:** `${be_rev:,.0f}`  
    You need to serve roughly **{int(be_rev / (avg_check * days_open))} guests per day** just to cover your operating expenses.
    """)

st.divider()

# --- PAYBACK GRAPH ---
#
if monthly_net > 0:
    st.subheader("📅 Payback Timeline (36 Months)")
    months = list(range(0, 37))
    cash_flow = [(-total_investment + (monthly_net * m)) for m in months]
    st.area_chart(pd.DataFrame({"Cumulative Cash Flow": cash_flow}, index=months))

    if payback_months <= 24:
        st.success(f"**Feasibility High:** Payback in {payback_months:.1f} months.")
    else:
        st.warning(f"**Feasibility Moderate:** Payback in {payback_months:.1f} months.")
else:
    st.error("🚨 **Concept Unfeasible:** Expenses exceed revenue. Try increasing 'Average Check' or 'Table Turns'.")
