# Retiree Mentor Marketplace

This repository contains a simple prototype for a platform connecting retired professionals with startups seeking mentorship or freelance expertise. Advisors can specify whether they come from government or private backgrounds, share their city, and set their own hourly rates.
Startups register their needs and budget so both sides can connect.

## Components

- **Streamlit App (`app.py`)**: Interactive web application where mentors and startups can register, search, and view basic matches. Registrations persist in `advisors.csv` and `startups.csv`.
- **Static Website (`index.html`)**: Landing page describing the project and linking to the app.
- **WordPress Plugin (`wp-plugin/mentor-connect`)**: Example plugin providing mentor/startup registration forms, simple chat, updates with likes, and file uploads for a WordPress-based version of the platform.

## Getting Started

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Run the Streamlit app:

```bash
streamlit run app.py
```

3. Open `index.html` in your browser for a simple landing page.
4. Launch the Streamlit app to register advisors or startups and to search mentors by city or expertise.
5. For a WordPress deployment, copy the `wp-plugin/mentor-connect` directory into your WordPress installation's `wp-content/plugins` folder and activate the *Mentor Connect* plugin.
   - Use the `[mentor_signup_form]` and `[startup_signup_form]` shortcodes on pages to collect registrations.
   - The `[mentor_chat user="USER_ID"]` shortcode shows a basic chat interface between the logged-in user and another user.
   - The `[mentor_updates]` shortcode allows posting updates and liking posts in a simple feed.

## Notes

- Set your OpenAI API key in Streamlit secrets or as the `OPENAI_API_KEY` environment variable to enable AI-powered matching.
- Registration data is persisted to CSV files (`advisors.csv` and `startups.csv`) at the repository root.

Feel free to extend this project with persistent storage, authentication, and a richer front-end as needed.

