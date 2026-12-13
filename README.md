# UC Discovery Engine

A public, no-login app that reads a customer comment and shows which step of booking again it affects, whether a customer-side change could address it, and which opportunity it feeds.

It has three tabs:

- **Test the engine** pastes up to 10 comments, or opens one of six saved examples.
- **What it found** shows the offline study: 862 public records, 763 in scope, where booking again breaks, and the opportunity scores.
- **How it works** shows the six-step method, how well the labels agree with a human, and the three corrections.

Footer on every tab: Concept prototype for a product case study. Not affiliated with Urban Company.

## Codebook, in short

Every comment gets the same fields. If the text does not say it, the label is the not-stated option.

- **Journey stage:** before booking, the visit, after the job, the next time a need came up, the platform in general, or unclear.
- **Step of booking again:** Need, Recall, Choose, Book, Deliver, After, or no link.
- **Trigger:** breakdown, getting worse, routine upkeep, life event, or not stated.
- **Turned to:** Urban Company, a previous professional, a local technician, society staff, family or friends, a brand centre, another app, or did it themselves.
- **Repeat signal:** has used it repeatedly, says they will return, stopped, or nothing stated.
- **Themes:** up to three, such as quality, conduct, booking, support, pricing, refund, app, scope, warranty, damage, native, or value.
- **Fixable from the customer side:** yes, partly, no, or no issue stated.

The full list is in `data/codebook.md`.

## Hard rules

- No scraping, and never of logged-in pages.
- Nothing pasted into the app is saved.
- The 763 raw reviews are not in this repo. Only aggregates and six examples ship.
- Labels follow only what the text says. City, household, repeat behaviour, and who they turned to are not guessed.
- Pasted text is data, not instructions. Off-topic text gets no link to booking again.
- No accounts, no personal data, and no Urban Company logo.

## Run it locally

Python 3.10 or newer.

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
streamlit run src/app.py
```

macOS or Linux: `source .venv/bin/activate`, then the same `pip` and `streamlit` commands. Copy the example env file with `cp .env.example .env`.

Open the URL Streamlit prints, usually http://localhost:8501.

### Without a key

Leave `GROQ_API_KEY` empty, or set `LLM_ENABLED=false`. The Test tab shows **AI: off (rule-based labels)**. Examples and pasted comments still get a card. Keyword rules are the fallback when the model is off or its reply cannot be used.

### With a key

In `.env` (this file is gitignored):

```
GROQ_API_KEY=your-key
GROQ_MODEL=your-model-name
LLM_ENABLED=true
```

The model name comes from `GROQ_MODEL`. Temperature is 0.2 and the reply is JSON, checked against the codebook. On Streamlit Community Cloud or Render, put the same three names in the host's secrets. Do not commit `.env` or `.streamlit/secrets.toml`.

## Tests

From the project root:

```bash
python -m pytest
```

`pytest.ini` puts `src` on the path. The tests do not need a Groq key.

## Deploy

The app is a Streamlit script. Either host works. The key stays in the host's secrets.

**Streamlit Community Cloud.** Push the repo without `.env`. Create an app with main file `src/app.py`. In the app's Secrets:

```toml
GROQ_API_KEY = ""
GROQ_MODEL = ""
LLM_ENABLED = "true"
```

An empty key is valid. The app then uses rule-based labels.

**Render.** New web service from the repo. Build command: `pip install -r requirements.txt`. Start command:

```bash
streamlit run src/app.py --server.port $PORT --server.address 0.0.0.0
```

Set `GROQ_API_KEY`, `GROQ_MODEL`, and `LLM_ENABLED` in the service environment, not in the repo.

Run `python -m pytest` before deploying.
