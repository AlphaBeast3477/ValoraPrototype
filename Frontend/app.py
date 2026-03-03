import streamlit as st
import pandas as pd
import requests

# Page Config
st.set_page_config(page_title="Restaurant AI Insights", layout="wide")

st.title("Valora: Your AI Restaurant Partner")

# --- SECTION 1: PERSONAL CONTEXT (ONBOARDING) ---
with st.expander("🏨 Restaurant Profile & Context", expanded=False):
    st.info("Tell Valora about your business so your insights are targeted.")
    with st.form("context_form"):
        res_name = st.text_input("Restaurant Name", placeholder="e.g., The Daily Grind")
        city = st.text_input("Location", placeholder="e.g., Urbana-Champaign, IL")
        
        col1, col2 = st.columns(2)
        with col1:
            cuisine = st.selectbox("Cuisine Type", 
                                 ["Fast Casual", "Fine Dining", "Cafe/Bakery", "Pub/Bar", "Family Style"])
        with col2:
            service = st.selectbox("Service Style", 
                                 ["Dine-in Only", "Takeout/Delivery Heavy", "Food Truck", "Hybrid"])
            
        audience = st.text_area("Who is your target customer?", 
                              placeholder="e.g., College students looking for late-night snacks...")
        monthly_rent = st.number_input("Monthly Fixed Costs (Rent, Utilities, etc.)", 
                               min_value=0.0, 
                               help="Valora uses this to calculate your daily break-even point.")
        challenge = st.text_area("What is your biggest current challenge?", 
                               placeholder="e.g., High staff turnover, rising cost of flour...")
        

        if st.form_submit_button("Save Profile"):
            profile_payload = {
                "restaurant_name": res_name,
                "location_city": city,
                "cuisine_type": cuisine,
                "service_style": service,
                "target_audience": audience,
                "monthly_fixed_costs": monthly_rent,
                "current_biggest_challenge": challenge
            }
            # Sending to your new context_manager endpoint
            try:
                # Using 1 as a placeholder restaurant_id for the prototype
                res = requests.post("http://localhost:8000/update-profile/1", json=profile_payload)
                if res.status_code == 200:
                    st.success("Profile saved! Valora now understands your context.")
                else:
                    st.error("Failed to save profile.")
            except Exception as e:
                st.error(f"Connection error: {e}")

st.divider()

#Financial file Upload
st.markdown("Upload your financial export to generate AI-powered growth pathways.")

# --- Sidebar Configuration ---
with st.sidebar:
    st.header("Settings")
    # In a prototype, users can input their own key or use your backend default
    api_endpoint = st.text_input("Backend URL", value="http://localhost:8000/upload-and-analyze/")
    st.info("This prototype connects to a FastAPI middleware to process data.")

# --- File Upload Section ---
uploaded_file = st.file_uploader("Upload Restaurant Data (Excel or CSV)", type=["xlsx", "csv"])

if uploaded_file is not None:
    # 1. Preview the Data
    st.subheader("📊 Data Preview")
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        
        st.dataframe(df.head(10), use_container_width=True)
        
        # 2. Trigger Analysis
        if st.button("Generate AI Insights 🚀"):
            with st.spinner("Analyzing margins and trends..."):
                # Prepare file for the FastAPI backend
                files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                
                # Send to your FastAPI backend
                response = requests.post(api_endpoint, files=files)
                
                if response.status_code == 200:
                    results = response.json().get("analysis")
                    
                    st.success("Analysis Complete!")
                    st.divider()
                    
                    # 3. Display Insights in Columns
                    st.subheader("💡 Strategic Pathways")
                    col1, col2, col3 = st.columns(3)
                    
                    # Assuming the AI returns JSON with these keys
                    col1.metric("Pathway A", "Efficiency")
                    col1.write(results.get("pathway_1", "No data"))
                    
                    col2.metric("Pathway B", "Revenue")
                    col2.write(results.get("pathway_2", "No data"))
                    
                    col3.metric("Pathway C", "Labor")
                    col3.write(results.get("pathway_3", "No data"))
                else:
                    st.error(f"Backend Error: {response.status_code}")
                    
    except Exception as e:
        st.error(f"Error processing file: {e}")

else:
    st.info("Please upload a file to begin.")

# --Daily Questionaaire logic
st.header("📋 Daily Business Check-in")
st.info("Fill this out to see your health metrics. Don't worry about the math; we handle that!")

# We use a form so the app doesn't refresh until the "Submit" button is clicked
with st.form("survey_form"):
    st.subheader("📊 Business Snapshot")
    
    # Row 1: The Basics
    col1, col2 = st.columns(2)
    with col1:
        total_sales = st.number_input("Total Sales Today ($)", min_value=0.0, help="Cash + Credit Card + Delivery Apps total.")
    with col2:
        cust_count = st.number_input("Total Customer Count", min_value=1, step=1, help="Total number of tickets/covers.")

    # Row 2: The "Hidden" Costs (To satisfy Gemini's realism)
    st.markdown("---")
    st.subheader("💸 Operational Costs")
    c1, c2, c3 = st.columns(3)
    with c1:
        inventory_spend = st.number_input("Inventory/Groceries ($)", min_value=0.0, help="How much did you spend on ingredients today?")
    with c2:
        employee_costs = st.number_input("Daily Payroll ($)", min_value=0.0, help="Total wages for staff working today.")
    with c3:
        ads_spend = st.number_input("Marketing Spend ($)", min_value=0.0, help="Daily ad budget or social media promos.")

    # Row 3: Growth Metrics
    st.markdown("---")
    new_cust_count = st.slider("How many of these were New Customers?", 0, int(cust_count), 5)

    submitted = st.form_submit_button("Submit Daily Report 🚀")

if submitted:
    # Prepare the payload for the FastAPI /submit-survey/ endpoint
    payload = {
        "total_sales": total_sales,
        "cust_count": cust_count,
        "new_cust_count": new_cust_count,
        "inventory_spend": inventory_spend,
        "employee_costs": employee_costs,
        "ads_spend": ads_spend
    }
    
    with st.spinner("Computing your metrics..."):
        try:
            # Update the URL to your local or deployed FastAPI address
            response = requests.post("http://localhost:8000/submit-survey/1", json=payload)
            
            if response.status_code == 200:
                full_response = response.json()
                results = full_response.get("kpis") if "kpis" in full_response else full_response
                
                # Visual Feedback for the Owner
                if results:
                    st.divider()
                    kpi_col1, kpi_col2, kpi_col3 = st.columns(3)
                
                    kpi_col1.metric("Avg Spend", f"${results['avg_rev_per_cust']:.2f}")
                    kpi_col2.metric("Gross Margin", f"{results['gross_margin_pct']*100:.1f}%")
                    kpi_col3.metric("CAC", f"${results['cac']:.2f}")

                    if results['gross_margin_pct'] < 0.3:
                        st.warning("⚠️ Your margins are thin. Consider reviewing menu prices.")

                else:
                    st.error("Backend returned empty results.")
                
            else:
                st.error("Backend error. Please check if your FastAPI server is running.")
        except Exception as e:
            st.error(f"Could not connect to backend: {e}")

if st.button("Generate Insights 🪄"):
    with st.spinner("Valora is analyzing your last 10 days..."):
        # We pass the restaurant_id (hardcoded for now as 1 for your prototype)
        res = requests.post("http://localhost:8000/generate-insights/1")
        
        if res.status_code == 200:
            st.markdown("### 🎯 Valora's Strategic Advice")
            st.write(res.json()["ai_insight"])

# --- Test Sandbox Section ---
st.header("🧪 AI Sandbox")
with st.expander("Test Gemini Pipeline Directly"):
    user_input = st.text_input("Ask a business question (e.g., 'How do I reduce food waste?')")
    if st.button("Send to Gemini"):
        if user_input:
            with st.spinner("Gemini is thinking..."):
                payload = {"message": user_input}
                # Connects to the FastAPI /chat endpoint we just made
                res = requests.post("http://localhost:8000/chat/", json=payload)
                
                if res.status_code == 200:
                    st.write("**Gemini says:**")
                    st.info(res.json().get("response"))
                else:
                    st.error("Failed to connect to backend.")

st.divider()