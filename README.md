# 🔥 Roast My GitHub

A Python web app that fetches a GitHub user's profile data and uses an LLM to generate a savage, style-specific roast — because your code deserves to be judged.

---

## What It Does

Enter any GitHub username and the app will:

1. Fetch their public profile data via the GitHub REST API (repos, stars, followers, languages, bio, account age, etc.)
2. Build a structured prompt from that data
3. Send it to Groq's LLM API and stream back a roast
4. Display the result along with key profile stats

Users can choose from three roast styles before generating:

| Style | Description |
|---|---|
| 🔥 Normal | Classic savage dev roast — brutally honest, dev-culture humour |
| 🏴‍☠️ Pirate | Full pirate dialect. Repos become sunken ships, stars become doubloons |
| 💼 Corporate | Passive-aggressive buzzword soup. Every insult wrapped in professional language |

---

## Tech Stack

| Layer | Technology |
|---|---|
| UI | [Streamlit](https://streamlit.io/) |
| LLM | [Groq API](https://console.groq.com/) — `llama-3.3-70b-versatile` |
| Data | [GitHub REST API v3](https://docs.github.com/en/rest) (unauthenticated) |
| Language | Python 3.11 |

---

## How to Run

### Prerequisites

- Python 3.11+
- A [Groq API key](https://console.groq.com/)

### Setup

```bash
# Install dependencies
pip install streamlit groq requests

# Set your Groq API key
export GROQ_API_KEY=your_key_here

# Run the app
streamlit run app.py --server.port 5000
```

Then open `http://localhost:5000` in your browser.

---

## The Prompts

Each roast style has its own system persona and instruction set. The prompt is built dynamically from live GitHub data:

**Data injected into every prompt:**
- Username, name, bio, location, company
- Account creation year
- Public repo count, follower/following counts
- Total stars and forks across all repos
- Top 5 languages (by repo count)
- 10 most recently updated repo names
- Number of repos that have a description written

**Normal style persona:**
> "You are a savage but funny roast comedian who specializes in roasting developers based on their GitHub profiles. Your roasts are brutally honest, witty, and specific to their actual stats. Be merciless but funny — no personal attacks, just dev-culture humor."

**Pirate style persona:**
> "You are a swashbuckling pirate captain who has somehow learned to read GitHub profiles and roasts developers in full pirate dialect. Use pirate slang (arr, ye, landlubber, scallywag, Davy Jones, the seven seas, etc.) throughout, but make the roast still specific to their actual GitHub stats."

**Corporate style persona:**
> "You are a passive-aggressive corporate middle manager who communicates exclusively in corporate buzzwords and business jargon. You roast developers by framing all their GitHub failures as 'opportunities for growth' and 'alignment challenges' while clearly implying they are terrible."

All styles instruct the model to cover: top languages, follower/following ratio, repos vs stars, bio (or lack thereof), account age vs output, and whether they write descriptions for their repos.

---

## What I Would Do With More Time

- **GitHub token support** — unauthenticated requests are rate-limited to 60/hour. Adding optional OAuth or a PAT would make the app viable for production traffic.
- **More roast styles** — Shakespeare, Valley Girl, Gordon Ramsay, academic peer review, etc.
- **Repo deep-dive** — fetch actual commit history, README content, and code quality signals (e.g. presence of tests, CI config, licence) to make roasts sharper and more specific.
- **Shareable roast cards** — generate a styled image of the roast that can be shared to social media directly.
- **Roast history** — persist previous roasts per username so you can compare styles side by side or see how a profile "improves" over time.
- **Rate limit handling** — show a user-friendly message and remaining quota when the GitHub API rate limit is hit.
- **Streaming output** — stream the LLM response token by token instead of waiting for the full completion, so the roast appears progressively.
- **Self-roast leaderboard** — let users opt into a public leaderboard of the most-roasted profiles, ranked by community votes.
