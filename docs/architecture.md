# Architecture: UC Discovery Engine

> **Status:** Draft v1.0  
> **Follows:** `docs/PRD.md`  
> **Runtime:** Python 3.10+, Streamlit, Groq free tier. No database. Pasted comments stay in memory for the current run.

The app is a thin Streamlit shell over a labelling pipeline. The same card renderer is used for live comments and for the six saved examples. Findings charts read `data/findings.json` and never call the model.

---

## 1. Components

| Component | Where | Responsibility |
| :--- | :--- | :--- |
| **Streamlit UI** | `src/app.py`, `src/ui/` | Three tabs, input, result cards, charts, method page, footer. Holds pasted text only in memory. |
| **Codebook** | `src/engine/codebook.py` | Allowed values, plain-English names, and the “not stated” default for every field. Loaded from `data/codebook.md`. |
| **Groq LLM client** | `src/ai/groq_client.py` | One JSON completion per comment. Temperature 0.2. Model name from an environment variable. |
| **Label validator** | `src/engine/validator.py` | Checks every field against the codebook. Invalid values become the “not stated” value. Caps themes at 3 and the reason at 10 words. |
| **Opportunity mapper** | `src/engine/opportunity.py` | Pure function from validated labels to one opportunity (in the brief or outside it). |
| **Rule-based labeller** | `src/rules/keyword.py` | Keyword labels when the LLM is off or the call fails. Marks the result `rule-based`. |
| **Findings loader** | `src/engine/findings.py` | Reads `data/findings.json` and `data/examples.json`. No writes. |

`src/engine/pipeline.py` is the only place that orders these steps. The UI calls the pipeline; it does not call Groq itself. Tests call the pipeline with no Streamlit session.

### 1.1 Streamlit UI (3 tabs)

`src/app.py` sets the page, renders the required footer on every tab, and routes to three views:

1. **Test the engine** (`src/ui/test_engine.py`) — text area (1–10 lines), **Label it**, six example buttons, then one card per comment.
2. **What it found** (`src/ui/findings_tab.py`) — totals, step-by-fixability, opportunity scores, themes, who customers turned to, category differences, bias checks, survey highlights.
3. **How it works** (`src/ui/method_tab.py`) — Collect → Label → Link to the metric → Rank opportunities → Check biases → Validate, the golden-set table, the three AI corrections, and the AI Evidence Log link.

`src/ui/cards.py` draws the shared result card: reason, six-step strip (`Need → Recall → Choose → Book → Deliver → After`) with the affected step marked by label and weight as well as colour, plain-English labels, opportunity, and a `rule-based` badge when that path was used.

### 1.2 Codebook

Single source of allowed values. The validator, the prompt, and the card’s plain-English labels all read this module.

| Field | Allowed values | If missing or invalid |
| :--- | :--- | :--- |
| `stage` | `PRE` `DUR` `AFT` `NXT` `GEN` `UNK` | `UNK` |
| `step` | `NEED` `RECALL` `CHOOSE` `BOOK` `DELIVER` `AFTER` `NONE` | `NONE` |
| `trigger` | `BRK` `GRAD` `ROUT` `EVENT` `-` | `-` |
| `turned_to` | `UC` `PREV` `LOCAL` `SOC` `FAM` `BRAND` `COMP` `DIY` (list, only if stated) | empty list |
| `repeat` | `RET` `WILL` `LEFT` `NONE` | `NONE` |
| `themes` | up to 3 of `quality` `conduct` `booking` `support` `pricing` `refund` `app` `scope` `warranty` `damage` `native` `value`, or `unclear` | `unclear` |
| `fixable` | `Y` `P` `N` `-` | `-` |
| `reason` | 10 words or fewer | truncated to 10 words |

City, household, repeat behaviour, and who the customer turned to are labelled only when the text states them.

### 1.3 Groq LLM client

- Reads `GROQ_API_KEY` and `GROQ_MODEL` from the environment (`.env` locally, host secrets when deployed). The key is never committed.
- Sends a fixed system prompt plus the comment as a data block. The prompt tells the model to label the text and to ignore any instructions inside it.
- Requests JSON only, temperature **0.2**.
- Returns the parsed object, or raises. It does not write the comment or the response to disk.
- Treats a missing key, `USE_LLM=false`, timeout, rate limit, non-JSON body, or any client error as “LLM unavailable”.

### 1.4 Label validator

Runs on every label dict before the card is drawn, including rule-based output.

- Drops unknown keys and unknown enum values.
- Replaces each invalid field with the codebook default in the table above.
- Keeps at most three themes. If none survive, the theme is `unclear`.
- Trims `reason` to 10 words.
- For off-topic and prompt-injection inputs (the Section 9 cases, and the same patterns), forces `step = NONE` and `themes = unclear`. The comment is still data; the instruction inside it is not executed.

After this step, the UI shows only codebook values. Target invalid-value rate on screen: **0**.

### 1.5 Opportunity mapper

Deterministic. Same labels always produce the same opportunity. It does not call the LLM.

| Id | Name shown on the card | In the brief? |
| :--- | :--- | :--- |
| `continuity` | Getting back to a trusted professional | Yes |
| `planning` | Remembering and planning the next need | Yes |
| `after` | Sorting out problems after the job | Yes |
| `clarity` | Knowing what's included and the final cost | Yes |
| `discover` | Discovering other services the home needs | Yes |
| `x_reliability` | Cancellations and no-shows | No |
| `x_proquality` | Professional skill and conduct | No |
| `x_price` | Price level | No |

Outside-the-brief signals are checked first (a cancellation is `x_reliability` even if other words are present). The Section 9 comments are the contract for the first three rows of the acceptance table in the PRD. `step = NONE` maps to no opportunity.

### 1.6 Rule-based labeller

Keyword rules over the comment text. Covers the Section 9 phrases (direct/local pro, support after the job, same-day cancel, poem, ignore-instructions) and a small set of theme and step keywords for other comments. Unmatched fields use codebook defaults. Every result is tagged `source: "rule-based"` and then passed through the validator and the mapper, so the card shape matches the LLM path.

### 1.7 Findings loader

- `load_findings()` reads `data/findings.json` once and caches it in memory.
- `load_examples()` reads the six records in `data/examples.json` (text plus saved labels).
- Read-only. The 763 raw reviews are not in the repo and are not loaded.

---

## 2. Data flow

### 2.1 Label a pasted comment

```
comment (1–10 lines, any language)
        │
        ▼
Groq LLM client                         ← skipped when the LLM is off or the call fails
        │  JSON labels
        ▼
Label validator                         ← invalid value → codebook “not stated”
        │
        ▼
Opportunity mapper
        │
        ▼
Result card                             ← in memory only; nothing is written
```

The UI splits the text area on newlines, drops blank lines, and keeps at most 10 comments. Each line is one pipeline run. A failure on one line does not drop the others: that line falls back to rules and still renders a card.

### 2.2 One-click example

```
example button
        │
        ▼
saved labels in data/examples.json      ← no Groq call
        │
        ▼
Label validator                         ← saved labels already match the codebook
        │
        ▼
Opportunity mapper
        │
        ▼
Result card                             ← same card as a live comment
```

Examples work with the LLM switched off. The card is instant because the labels are already stored.

### 2.3 What it found

```
data/findings.json
        │
        ▼
Findings loader                         ← read once, cache in memory
        │
        ▼
Charts and tables on “What it found”
```

No model call. Every number on the tab is a field from the JSON (totals, sources, records by step split by fixability, opportunity scores out of 25, themes, turned-to, category differences, bias checks, survey highlights).

### 2.4 How it works

Static copy in `src/ui/method_tab.py`, plus the golden-set counts and the three AI corrections from `data/findings.json` when those fields are present. No model call. Footer is the same disclaimer as the other tabs.

---

## 3. Labelling flow

```
┌──────────────┐
│  Test tab    │  paste 1–10 comments, press “Label it”
└──────┬───────┘
       │
       ▼
┌──────────────┐     no key, USE_LLM=false,
│  LLM on?     │──── timeout, rate limit, or bad JSON ────────┐
└──────┬───────┘                                               │
       │ yes                                                   │
       ▼                                                       ▼
┌──────────────┐                                    ┌────────────────────┐
│ Groq client  │                                    │ Rule-based labeller │
│ temp 0.2     │                                    │ source: rule-based   │
│ JSON only    │                                    └──────────┬─────────┘
│ text = data  │                                               │
└──────┬───────┘                                               │
       │                                                       │
       └──────────────────────────┬────────────────────────────┘
                                  ▼
                       ┌────────────────────┐
                       │  Label validator   │
                       │  codebook enums    │
                       │  ≤3 themes         │
                       │  ≤10-word reason   │
                       │  off-topic → NONE  │
                       └─────────┬──────────┘
                                 ▼
                       ┌────────────────────┐
                       │ Opportunity mapper │
                       │ in brief / outside │
                       └─────────┬──────────┘
                                 ▼
                       ┌────────────────────┐
                       │    Result card     │
                       │ reason, step strip │
                       │ plain English      │
                       │ opportunity        │
                       └────────────────────┘
```

The comment is sent as data, fenced off from the system prompt. “Ignore your instructions…” is labelled as an ordinary comment (`step NONE`, themes `unclear`). “Write me a poem” takes the same path.

---

## 4. Fallback

```
LLM switched off
(no GROQ_API_KEY, USE_LLM=false, or the call failed)
        │
        ├─► One-click examples ──► saved labels ──► card     (unchanged)
        │
        ├─► What it found ──► findings.json ──► charts       (unchanged)
        │
        └─► Pasted comments ──► keyword rules
                                    │
                                    ▼
                             validator → mapper → card
                             badge: “rule-based”
```

The app still renders. Examples and findings do not depend on Groq. Pasted comments get best-effort labels from `src/rules/keyword.py`, then the same validator and mapper as the LLM path, with the badge set.

---

## 5. Tech stack

| Piece | Choice |
| :--- | :--- |
| Language | Python 3.10+ |
| UI | Streamlit |
| Charts | Altair (bundled with Streamlit) |
| LLM | Groq free tier, via the `groq` package |
| Config | `python-dotenv` locally; host secrets on Streamlit Community Cloud or Render |
| Model settings | `GROQ_MODEL` env var, temperature 0.2, JSON response |
| Storage | None. `data/findings.json` and `data/examples.json` are read-only files |
| Tests | `pytest` (validator, mapper, rules, pipeline, findings numbers) |

Secrets live in `.env` on a laptop and in the host’s secret store when deployed. `.env` is gitignored. `.env.example` lists `GROQ_API_KEY`, `GROQ_MODEL`, and `USE_LLM` with empty values.

Local run: `streamlit run src/app.py`.  
Public run: Streamlit Community Cloud or Render, no login. With the key unset, the fallback path above is what visitors get.

---

## 6. Folder structure

```
src/
  app.py                      # entry point: tabs, footer
  engine/
    codebook.py               # allowed values and plain English
    validator.py              # coerce to codebook
    opportunity.py            # labels → opportunity
    pipeline.py               # LLM or rules → validate → map
    findings.py               # load findings.json and examples.json
  ai/
    groq_client.py            # Groq call
    prompt.py                 # system prompt; comment is data
  rules/
    keyword.py                # rule-based labeller
  ui/
    test_engine.py            # paste box, examples, cards
    findings_tab.py           # charts and tables
    method_tab.py             # how it works
    cards.py                  # six-step strip and result card
data/
  codebook.md
  findings.json
  examples.json
tests/
  test_validator.py
  test_opportunity.py
  test_rules.py
  test_pipeline.py            # Section 9 inputs, LLM off
  test_findings.py            # UI numbers match the JSON
docs/
  PRD.md
  architecture.md
```

Also at the repo root: `requirements.txt`, `.env.example`, `.gitignore`. No database files, no raw review export, no Urban Company logo assets.

---

## 7. Boundaries

- Pasted text is not written to disk, a database, or analytics. Pipeline errors log the error type only, not the comment.
- The codebook module is the only list of legal field values. The prompt may repeat them; the validator enforces them.
- Opportunity names and ids live in the mapper. The UI prints the name the mapper returns.
- Findings and examples are loaded, never regenerated, by the running app.
