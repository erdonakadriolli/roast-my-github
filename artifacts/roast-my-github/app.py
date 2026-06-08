import streamlit as st
import requests
import os
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

st.set_page_config(
    page_title="Roast My GitHub",
    page_icon="🔥",
    layout="centered",
)

st.title("🔥 Roast My GitHub")
st.markdown("Enter a GitHub username and get mercilessly roasted by AI.")

def fetch_github_data(username: str) -> dict | None:
    headers = {"Accept": "application/vnd.github+json"}
    user_url = f"https://api.github.com/users/{username}"
    repos_url = f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated"

    user_resp = requests.get(user_url, headers=headers)
    if user_resp.status_code == 404:
        return None
    if user_resp.status_code != 200:
        st.error(f"GitHub API error: {user_resp.status_code}")
        return None

    user_data = user_resp.json()

    repos_resp = requests.get(repos_url, headers=headers)
    repos = repos_resp.json() if repos_resp.status_code == 200 else []

    languages = {}
    for repo in repos:
        lang = repo.get("language")
        if lang:
            languages[lang] = languages.get(lang, 0) + 1

    top_langs = sorted(languages.items(), key=lambda x: x[1], reverse=True)[:5]

    repo_names = [r["name"] for r in repos[:10]]
    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    total_forks = sum(r.get("forks_count", 0) for r in repos)

    readme_repos = [r["name"] for r in repos if not r.get("fork") and r.get("description")]

    return {
        "login": user_data.get("login"),
        "name": user_data.get("name") or user_data.get("login"),
        "bio": user_data.get("bio") or "No bio. Very mysterious.",
        "company": user_data.get("company") or "Unemployed (apparently)",
        "location": user_data.get("location") or "The void",
        "public_repos": user_data.get("public_repos", 0),
        "followers": user_data.get("followers", 0),
        "following": user_data.get("following", 0),
        "created_at": user_data.get("created_at", "")[:4],
        "top_languages": top_langs,
        "total_stars": total_stars,
        "total_forks": total_forks,
        "recent_repos": repo_names,
        "repos_with_desc": readme_repos[:5],
        "hireable": user_data.get("hireable"),
    }


def build_roast_prompt(data: dict) -> str:
    lang_str = ", ".join(f"{l} ({c} repos)" for l, c in data["top_languages"]) or "nothing recognizable"
    repos_str = ", ".join(data["recent_repos"]) or "none"

    return f"""You are a savage but funny roast comedian who specializes in roasting developers based on their GitHub profiles. 
Your roasts are brutally honest, witty, and specific to their actual stats. Be merciless but funny — no personal attacks, just dev-culture humor.

Here is the GitHub profile data for {data['login']}:

- Name: {data['name']}
- Bio: {data['bio']}
- Location: {data['location']}
- Company: {data['company']}
- Account created: {data['created_at']}
- Public repos: {data['public_repos']}
- Followers: {data['followers']}
- Following: {data['following']}
- Total stars: {data['total_stars']}
- Total forks by others: {data['total_forks']}
- Top languages: {lang_str}
- Recent repos: {repos_str}
- Repos with descriptions: {len(data['repos_with_desc'])} out of {data['public_repos']}
- Open to work (hireable): {data['hireable']}

Write a sharp, hilarious roast of this developer. Make specific jokes about:
- Their most-used languages (or lack thereof)
- The ratio of followers to following
- The number of repos vs stars (are they prolific but unnoticed? Or do they have 2 repos with 0 stars?)
- Their bio or lack of one
- How long they've been on GitHub and what they have to show for it
- Their repo names if they're funny
- Whether they bother writing descriptions for their repos

Keep it to 3-4 punchy paragraphs. Be specific. Be savage. Be funny. No emojis."""


with st.form("roast_form"):
    username = st.text_input("GitHub Username", placeholder="e.g. torvalds")
    submitted = st.form_submit_button("🔥 Roast Me", use_container_width=True)

if submitted and username.strip():
    username = username.strip().lstrip("@")

    with st.spinner(f"Fetching {username}'s GitHub profile..."):
        data = fetch_github_data(username)

    if data is None:
        st.error(f"User **{username}** not found on GitHub. Either they don't exist or they deleted their account out of shame.")
    else:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Repos", data["public_repos"])
        col2.metric("Followers", data["followers"])
        col3.metric("Stars", data["total_stars"])
        col4.metric("Member since", data["created_at"])

        st.divider()

        with st.spinner("Cooking up the roast..."):
            prompt = build_roast_prompt(data)
            try:
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=800,
                    temperature=1,
                )
                roast = response.choices[0].message.content
            except Exception as e:
                st.error(f"OpenAI error: {e}")
                roast = None

        if roast:
            st.subheader(f"🔥 Roasting @{data['login']}")
            st.markdown(roast)
            st.divider()
            st.caption("No developers were permanently harmed in the making of this roast.")

elif submitted:
    st.warning("Please enter a GitHub username.")
