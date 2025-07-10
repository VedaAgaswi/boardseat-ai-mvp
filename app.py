# BoardSeat AI Marketplace MVP
# Streamlit app connecting experienced retirees with startups for advisory roles

import streamlit as st
import pandas as pd
import openai

# Ensure you set your OpenAI API key in Streamlit secrets or environment variable
# Streamlit: go to Settings → Secrets, add OPENAI_API_KEY
openai.api_key = st.secrets.get("OPENAI_API_KEY") or "YOUR_OPENAI_KEY_HERE"

# Initialize session state
if "advisors" not in st.session_state:
    st.session_state.advisors = []
if "startups" not in st.session_state:
    st.session_state.startups = []

st.set_page_config(page_title="BoardSeat AI", layout="wide")
st.title("🚀 BoardSeat AI Marketplace (MVP)")

menu = st.sidebar.radio("Navigation", ["Home", "Sign Up", "Dashboard"])

if menu == "Home":
    st.markdown(
        """
        **Connect seasoned, educated retirees with startups in need of advisory expertise.**
        
        - Retired professionals find purposeful, paid advisory seats.
        - Startups get vetted guidance from industry veterans.
        
        **Get started by signing up or exploring the dashboard!**
        """
    )

elif menu == "Sign Up":
    role = st.selectbox("I am a:", ["Advisor", "Startup"])
    name = st.text_input("Full Name")
    email = st.text_input("Email Address")
    if role == "Advisor":
        expertise = st.multiselect("Expertise Areas", ["Finance", "Legal", "Marketing", "Operations", "Strategy", "HR", "Tech"])
        exp_years = st.slider("Years of Experience", 1, 60, 25)
        availability = st.number_input("Available Hours/Week", 1, 40, 5)
        if st.button("Register as Advisor"):
            st.session_state.advisors.append({
                "Name": name, "Email": email,
                "Expertise": expertise,
                "Experience Years": exp_years,
                "Availability (hrs/week)": availability
            })
            st.success("✅ Advisor registered successfully!")
    else:
        startup_name = st.text_input("Startup Name")
        industry = st.selectbox("Industry", ["Fintech", "Healthtech", "Edtech", "E-commerce", "Other"])
        stage = st.selectbox("Stage", ["Ideation", "MVP", "Growth", "Scale"])
        advisory_needed = st.multiselect("Advisory Needed In", ["Finance", "Legal", "Marketing", "Operations", "Strategy", "HR", "Tech"])
        budget = st.number_input("Budget for Advisory (₹/month)", min_value=0, value=50000, step=5000)
        if st.button("Register as Startup"):
            st.session_state.startups.append({
                "Contact Person": name, "Email": email,
                "Startup Name": startup_name,
                "Industry": industry,
                "Stage": stage,
                "Advisory Needed": advisory_needed,
                "Budget (₹/month)": budget
            })
            st.success("✅ Startup registered successfully!")

elif menu == "Dashboard":
    st.header("Registered Advisors")
    if st.session_state.advisors:
        st.dataframe(pd.DataFrame(st.session_state.advisors))
    else:
        st.info("No advisors registered yet.")

    st.header("Registered Startups")
    if st.session_state.startups:
        st.dataframe(pd.DataFrame(st.session_state.startups))
    else:
        st.info("No startups registered yet.")

    if st.button("Generate Matches"):
        if not st.session_state.advisors or not st.session_state.startups:
            st.warning("Add at least one advisor and one startup to match.")
        else:
            advisors_text = "\n".join([
                f"{i+1}. {adv['Name']} - Expertise: {', '.join(adv['Expertise'])}" 
                for i, adv in enumerate(st.session_state.advisors)
            ])
            startups_text = "\n".join([
                f"{i+1}. {s['Startup Name']} ({s['Contact Person']}) - Needs: {', '.join(s['Advisory Needed'])}" 
                for i, s in enumerate(st.session_state.startups)
            ])
            prompt = f"""
Match advisors to startups based on expertise:

Advisors:
{advisors_text}

Startups:
{startups_text}

Provide matches in 'Advisor ↔ Startup' format.
"""
            
            response = openai.ChatCompletion.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200
            )
            matches = response.choices[0].message.content.strip()
            st.subheader("🤝 Matches Suggested by GPT")
            st.code(matches)

# Deployment instructions:
# 1. Install dependencies: pip install streamlit pandas openai
# 2. Save this file as app.py
# 3. Run: streamlit run app.py
# 4. Add your OpenAI API key in Streamlit secrets or as an env var.
