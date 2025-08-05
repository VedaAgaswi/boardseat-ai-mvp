# BoardSeat AI Marketplace MVP
# Streamlit app connecting experienced retirees with startups for advisory roles

import streamlit as st
import pandas as pd
import openai
import os

# Data files for persisted registrations
ADVISORS_CSV = "advisors.csv"
STARTUPS_CSV = "startups.csv"


def load_csv(path, list_fields=None):
    """Load registration data from a CSV file."""
    if os.path.exists(path):
        df = pd.read_csv(path)
        if list_fields:
            for field in list_fields:
                df[field] = df[field].fillna("").apply(lambda x: x.split(";") if x else [])
        return df.to_dict("records")
    return []


def save_csv(path, records, list_fields=None):
    """Persist registration data to a CSV file."""
    df = pd.DataFrame(records)
    if list_fields:
        for field in list_fields:
            df[field] = df[field].apply(lambda lst: ";".join(lst))
    df.to_csv(path, index=False)

# Ensure you set your OpenAI API key in Streamlit secrets or environment variable
# Streamlit: go to Settings → Secrets, add OPENAI_API_KEY
try:
    openai.api_key = st.secrets["OPENAI_API_KEY"]
except Exception:
    openai.api_key = os.getenv("OPENAI_API_KEY")

# Initialize session state with persisted data
if "advisors" not in st.session_state:
    st.session_state.advisors = load_csv(ADVISORS_CSV, ["Expertise"])
if "startups" not in st.session_state:
    st.session_state.startups = load_csv(STARTUPS_CSV, ["Advisory Needed"])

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
    tab_advisor, tab_startup = st.tabs(["Advisor", "Startup"])

    with tab_advisor:
        with st.form("advisor_form"):
            adv_name = st.text_input("Full Name")
            adv_email = st.text_input("Email Address")
            expertise = st.multiselect(
                "Expertise Areas",
                ["Finance", "Legal", "Marketing", "Operations", "Strategy", "HR", "Tech"],
            )
            background = st.selectbox("Background", ["Government", "Private"])
            location = st.text_input("City / Location")
            exp_years = st.slider("Years of Experience", 1, 60, 25)
            availability = st.number_input("Available Hours/Week", 1, 40, 5)
            rate = st.number_input("Hourly Rate (₹)", min_value=0, value=1000, step=100)
            submitted = st.form_submit_button("Register as Advisor")
            if submitted:
                record = {
                    "Name": adv_name,
                    "Email": adv_email,
                    "Expertise": expertise,
                    "Background": background,
                    "Location": location,
                    "Experience Years": exp_years,
                    "Availability (hrs/week)": availability,
                    "Hourly Rate (₹)": rate,
                }
                st.session_state.advisors.append(record)
                save_csv(ADVISORS_CSV, st.session_state.advisors, ["Expertise"])
                st.success("✅ Advisor registered successfully!")

    with tab_startup:
        with st.form("startup_form"):
            contact = st.text_input("Contact Person")
            startup_email = st.text_input("Email Address")
            startup_name = st.text_input("Startup Name")
            industry = st.selectbox("Industry", ["Fintech", "Healthtech", "Edtech", "E-commerce", "Other"])
            stage = st.selectbox("Stage", ["Ideation", "MVP", "Growth", "Scale"])
            advisory_needed = st.multiselect(
                "Advisory Needed In",
                ["Finance", "Legal", "Marketing", "Operations", "Strategy", "HR", "Tech"],
            )
            preferred_background = st.selectbox(
                "Preferred Advisor Background", ["Any", "Government", "Private"]
            )
            location = st.text_input("City / Location")
            budget = st.number_input(
                "Budget for Advisory (₹/month)", min_value=0, value=50000, step=5000
            )
            submitted = st.form_submit_button("Register as Startup")
            if submitted:
                record = {
                    "Contact Person": contact,
                    "Email": startup_email,
                    "Startup Name": startup_name,
                    "Industry": industry,
                    "Stage": stage,
                    "Advisory Needed": advisory_needed,
                    "Preferred Background": preferred_background,
                    "Location": location,
                    "Budget (₹/month)": budget,
                }
                st.session_state.startups.append(record)
                save_csv(STARTUPS_CSV, st.session_state.startups, ["Advisory Needed"])
                st.success("✅ Startup registered successfully!")

elif menu == "Dashboard":
    st.header("Registered Advisors")
    if st.session_state.advisors:
        advisors_df = pd.DataFrame(st.session_state.advisors)
        query = st.text_input("Search advisors by city or expertise")
        if query:
            advisors_df = advisors_df[
                advisors_df["Location"].str.contains(query, case=False)
                | advisors_df["Expertise"].apply(
                    lambda e: query.lower() in ", ".join(e).lower()
                )
            ]
        st.dataframe(advisors_df)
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
            advisors_text = "\n".join(
                [
                    f"{i+1}. {adv['Name']} - {adv['Background']} - {adv['Location']} - Expertise: {', '.join(adv['Expertise'])} - Rate: ₹{adv['Hourly Rate (₹)']}"
                    for i, adv in enumerate(st.session_state.advisors)
                ]
            )
            startups_text = "\n".join(
                [
                    f"{i+1}. {s['Startup Name']} ({s['Contact Person']}) - {s['Location']} - Needs: {', '.join(s['Advisory Needed'])} - Prefers: {s['Preferred Background']}"
                    for i, s in enumerate(st.session_state.startups)
                ]
            )
            prompt = f"""
Match advisors to startups based on expertise and background:

Advisors:
{advisors_text}

Startups:
{startups_text}

Provide matches in 'Advisor ↔ Startup' format.
"""

            try:
                response = openai.ChatCompletion.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=200,
                )
                matches = response.choices[0].message.content.strip()
                st.subheader("🤝 Matches Suggested by GPT")
                st.code(matches)
            except Exception as e:
                st.error(f"OpenAI API call failed: {e}")

# Deployment instructions:
# 1. Install dependencies: pip install streamlit pandas openai
# 2. Save this file as app.py
# 3. Run: streamlit run app.py
# 4. Add your OpenAI API key in Streamlit secrets or as an env var.
