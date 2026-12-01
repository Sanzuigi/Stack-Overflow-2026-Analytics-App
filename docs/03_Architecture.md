# Step 3 — Technical Architecture

## 1. Architecture objectives

The application is a Streamlit dashboard based on the Stack Overflow Developer Survey 2026.

Its purpose is to help the sponsor understand five questions through five validated analytical axes. The application will contain:

- One main dashboard presenting the overall message for the sponsor.
- Five analytical sections, one for each validated axis.
- Shared filters and visual conventions across the sections.
- A clear separation between data preparation, analysis and user interface.

The five axes must keep the following exact names and order:

1. **The people**
2. **The sources**
3. **AI as a source**
4. **The organisation**
5. **The work itself**

Each chart must display the population concerned, the survey year and the number of respondents (`n`).

The results describe respondents to an online survey. They must not be presented as representative of all developers.

---

## 2. Main application features

### Main dashboard

The main dashboard gives the sponsor an overview of the five axes and highlights the main findings.

It should include:
- A short overall message for the sponsor.
- Key figures from the survey.
- A summary of the five analytical axes.
- Links or navigation to each detailed section.

### Axis 1 — The people

*Who struggles most to find the knowledge they need?*

**Main 2026 columns:**
- `KnowledgeA` — 12,006 responses
- `ContextFreq` — 12,687 responses
- `ContextProblems` — 12,374 responses

**Filters available to the reader:**
- Role
- Experience
- Company size
- Industry
- Individual contributor vs manager
- France vs elsewhere

**Purpose:**  
Identify which respondent profiles report the greatest difficulties finding the knowledge they need, and compare these difficulties across professional and geographical groups.

### Axis 2 — The sources

*Where does work knowledge come from today, and which sources do people trust?*

**Main 2026 columns:**
- `KnowledgeQ` — 14,462 responses
- `Answers` — 16,664 responses
- `AnswersTrust` — 15,355 responses
- The three source-rating question sets:
  - `KnowledgeAcc_*`
  - `KnowledgeTime_*`
  - `KnowledgeSource_*`
- `SOChange` — 16,985 responses

**Filters available to the reader:**
- Pick a source.
- Switch between accuracy, recency and traceability ratings.

**Purpose:**  
Explore where respondents obtain work-related knowledge and compare how they evaluate the reliability and usefulness of different sources.

### Axis 3 — AI as a source
  
*Can AI be trusted as a knowledge source, and what do people check before using its answers?*

**Main 2026 columns:**
- `AITrust` — 14,304 responses
- `AIComplex` — 14,341 responses
- `Disruption` — 13,648 responses
- `AIWorkNext` — 13,162 responses
- `KnowledgeSourceAI` — 13,945 responses

**Filters available to the reader:**
- Daily vs occasional AI users.
- Type of AI tool used.
- Experience.

**Purpose:**  
Understand how respondents use AI as a source of knowledge, how much they trust its answers and what they do to verify those answers before using them.

### Axis 4 — The organisation
 
*How do employers equip, govern and pay for AI, and who controls what the AI sees and remembers?*

**Main 2026 columns:**
- `AIUse` — 13,167 responses
- `AITry` — 12,637 responses
- `AIAdopt` — 11,462 responses
- `TechBudget` — 20,915 responses
- `KnowAgentTrust` — 13,243 responses
- `AIRetain` — 12,825 responses

**Filters available to the reader:**
- Company size.
- Industry.
- Budget trend.
- Whether the respondent's organisation is buying tools (`PurchasePower`).

**Purpose:**  
Analyse how organisations equip themselves for AI, how they manage and govern its use, and how purchasing decisions and control over information are distributed.

### Axis 5 — The work itself

*Is work actually better? Satisfaction, ease, and which tasks AI helps with.*

**Main 2026 columns:**
- `JobSat` — 18,876 responses
- `JobEase` — 18,521 responses
- `JobDifficulty` — 18,214 responses
- `JobSatComplacent` — 8,312 responses
- `AIImpact_1–7` — about 12,500 responses
- `AISat_1–7` — about 11,800 responses

**Filters available to the reader:**
- Pick a task (design, implementation, review, etc.).
- AI users vs non-users.

**Purpose:**  
Evaluate whether respondents feel their work is better, easier or more satisfying, and identify the tasks for which AI is perceived as helpful.

---

## 3. Proposed project structure

The code should be organised to separate data management, shared analysis logic and the Streamlit interface.

```text
project/
│
├── app.py                  main dashboard and entry point
├── requirements.txt
├── pytest.ini
├── README.md
├── .gitignore
│
├── pages/
│   ├── 1_The_people.py
│   ├── 2_The_sources.py
│   ├── 3_AI_as_a_source.py
│   ├── 4_The_organisation.py
│   └── 5_The_work_itself.py
│
├── src/                    common core, no Streamlit
│   ├── __init__.py
│   ├── config.py
│   ├── data_loader.py
│   ├── data_cleaning.py
│   ├── filters.py
│   ├── metrics.py
│   └── charts.py
│
├── ui/
│   ├── __init__.py
│   └── common.py           the only shared file with Streamlit
│
├── analysis/
│   ├── __init__.py
│   ├── dashboard.py
│   └── (one file per axis, added with each axis branch)
│
├── tests/
│   ├── test_data_loader.py
│   └── test_metrics.py
│
├── docs/
│   ├── 01_Takeover.md
│   ├── 02_framing.md
│   ├── 03_Architecture.md
│   └── decisions.md
│
├── notebooks/
│   └── 01_takeover_2026.ipynb
│
└── data/ 
```

### Responsibilities of the main files

| File | Responsibility |
|---|---|
| app.py | Main dashboard and application entry point |
| pages/ | One Streamlit page per axis |
| src/config.py | Thresholds, columns read, experience groups, message and the four dashboard numbers |
| src/data_loader.py | Download and load the survey dataset |
| src/data_cleaning.py | Fix impossible values, add the AI user flag, experience groups and France flag |
| src/filters.py | Shared filtering functions |
| src/metrics.py | Shared calculations, respondent counts and captions |
| src/charts.py | Reusable chart functions and consistent chart formatting |
| ui/common.py | Cached data, sidebar filters kept between pages, tiles and footer |
| analysis/dashboard.py | Calculations of the main dashboard |
| analysis/ | One file per axis for the analysis logic, added with each axis branch |
| tests/ | Tests for data loading and shared calculations |

---

## 4. Data flow

The application follows this data pipeline:

1. **Download:** retrieve the Stack Overflow Developer Survey 2026 dataset automatically.
2. **Load:** read the raw dataset into a DataFrame.
3. **Clean:** select relevant columns, standardise values where necessary and handle missing answers.
4. **Prepare:** create the common respondent population and any axis-specific analytical datasets.
5. **Filter:** apply the filters selected by the reader.
6. **Analyse:** calculate indicators, distributions and comparisons.
7. **Visualise:** display the results in the main dashboard and the five analytical pages.

```text
Survey 2026 source
       |
       v
  Data download
       |
       v
   Data loading
       |
       v
  Data cleaning
       |
       v
 Common population
       |
       +-------------------------------+
       |               |               |
       v               v               v
  The people      The sources     AI as a source
       |               |               |
       v               v               v
 The organisation    The work itself
       |               |
       +-------+-------+
               |
               v
       Streamlit charts
               |
               v
        Dashboard views
```

Each axis uses only the columns relevant to its validated question. The number of available responses can differ between columns, so the respondent count must be calculated for each displayed result rather than assuming a single sample size.

---

## 5. Caching and session state

### What should be cached?

Streamlit caching should be used for operations that are expensive and do not need to be repeated every time the user interacts with a filter.

- **Dataset download and loading:** cache the loaded dataset so it is not downloaded or read again on every interaction.
- **Data cleaning and preparation:** cache the cleaned common dataset when the input data has not changed.
- **Reusable calculations:** cache expensive calculations when their inputs are identical.

The cache must be invalidated when the source dataset or preparation logic changes.

### What should be stored in session state?

Session state should contain temporary interface choices made by the reader, for example:

- Selected filters.
- Selected source in *The sources* section.
- Selected AI usage profile in *AI as a source*.
- Selected task in *The work itself*.
- Navigation or display preferences, if needed.

Session state should not be used to store the full raw dataset when caching is more appropriate.

---

## 6. Shared conventions

To keep the application consistent across all five axes:

- Use the same visual style and layout.
- Reuse shared filter and chart functions.
- Clearly label every chart.
- Display the survey year, the population concerned and `n` for every figure.
- Make missing responses and changing sample sizes visible where relevant.
- Use clear titles that connect each chart to the sponsor's question.
- Avoid implying that survey respondents represent all developers.

If a 2025 comparison is added, it must only be included after the relevant variables and response categories have been explicitly harmonised between the two survey years.

---

## 7. Development workflow

The project should be developed collaboratively using a shared core and five axis-specific branches.

1. **Main branch:** build the data pipeline, common population, shared functions and main dashboard.
2. **Axis branches:** each group member develops one validated axis using the shared core.
3. **Integration:** merge the five axis branches into the main application.
4. **Testing:** check filters, calculations, respondent counts and chart consistency.
5. **Final review:** verify that the five sponsor questions are answered clearly and that all displayed results are correctly contextualised.

This organisation allows each member to work independently while keeping the final application consistent.

# Step 4: Common core

This is the part of the app we all build on: loading the data, cleaning it, the population rules, the shared functions and the main dashboard. It follows the architecture of docs/03_Architecture.md, with one folder added (ui/), explained below.

## Files and functions

| File | What it does | Main functions |
|---|---|---|
| src/config.py | Everything that may change in one place: thresholds, experience groups, the columns the app reads, the message and the definitions of the four dashboard numbers. The reasons are in docs/decisions.md. | wanted_columns, is_wanted, KPIS |
| src/data_loader.py | Downloads the survey files once into data/raw/2026/ and reads only the columns listed in config.py. Refuses the file if GitHub sends the small Git LFS pointer instead of the data. | ensure_file, load_survey, load_schema |
| src/data_cleaning.py | Fixes impossible numbers and adds the columns every page uses: ai_user, experience, in_france. Answer texts are never changed. | prepare, clean_numeric, ai_user_flag |
| src/filters.py | The global filters (World/France, role, experience, company size), how to apply them and how to describe them in a caption. | GlobalFilters, apply_filters, describe, filter_options |
| src/metrics.py | Shares and medians with their base, exact matching of multi-select answers, the rule that hides small groups, the population caption. | option_shares, share_of, median_of, has_option, caption |
| src/charts.py | Plotly charts with the same look everywhere. Each chart prints its population caption under it. | bar_shares, grouped_bars, add_caption |
| analysis/dashboard.py | The four numbers of the main dashboard, the "where people look" chart and the test of our message. | kpi_values, where_people_look, message_check |
| ui/common.py | The only shared file with Streamlit in it: cached data, sidebar filters kept between pages, tiles and footer. | get_data, sidebar_filters, kpi_tile, who, axis_placeholder |
| app.py | The main dashboard page. | |
| pages/1_The_people.py to pages/5_The_work_itself.py | One page per axis. For now they are placeholders, each member replaces theirs on their axis branch. | |
| tests/ | Tests of the loader and of the shared rules, on small fake data. | |

We added ui/ because the architecture asks to keep the analysis separate from the interface. With it, src/ and analysis/ never import Streamlit, so they can be used in a notebook or tested without the app.

## Data flow

1. Download: ensure_file gets survey_results_public.csv from media.githubusercontent.com (the raw link of GitHub only gives a pointer) and saves it in data/raw/2026/. If the file is already there, nothing is downloaded.
2. Load: load_survey reads the csv into a DataFrame (30,903 rows), keeping only the columns listed in src/config.py (about 100 of 212). In a notebook, load_survey(all_columns=True) reads everything.
3. Clean: prepare caps YearsCode and WorkExp at 60, removes impossible values of ToolCount (over 200), AIToolCount (over 50) and KnowledgeA (over 168 hours), and adds ai_user, experience and in_france.
4. Filter: sidebar_filters draws the global filters and apply_filters keeps the matching respondents.
5. Analyse: the functions of src/metrics.py compute each share on the people who answered the question, inside the filtered population.
6. Show: src/charts.py makes the figure, with the caption who / year / n under it, and the page displays it.

## Rules every axis must follow

- The base of a question is the people who answered it. A blank cell is never "none".
- Multi-select answers are split on ; and matched exactly (has_option, option_shares), never as a substring.
- A share based on fewer than 50 respondents is hidden (MIN_N in src/metrics.py).
- Every figure shows who, the year and n, with caption() and the who() helper of ui/common.py.
- An AI user is someone who answered AISelect and did not choose "I don't use AI tools" (ai_user column).

## Cache

get_data() in ui/common.py has @st.cache_data. The download, the reading of the csv and the cleaning are done once, then every page and every reader gets the same cleaned DataFrame from memory. Changing a filter only re-runs the filtering and the calculations, which are fast on 30,903 rows.

The cache is emptied when the code of get_data changes or when the app restarts. To force a new download, delete data/raw/2026/.

## Session state

The global filters are kept in st.session_state under gf_scope, gf_roles, gf_experience and gf_org_sizes. Streamlit forgets the value of a widget when the reader changes page, so each widget has its own key (_w_scope, ...) that is refilled from the saved gf_ value when the page loads. That way a reader who picks France on the dashboard still has France on every axis page. The "Reset filters" button puts the defaults back.

The data itself is never put in session state; it stays in the cache.

## How to build an axis on top of this

1. Create the branch axis-X from main.
2. Add the columns of your axis to your list in AXIS_COLUMNS (src/config.py), otherwise they are not read. Write any choice you make on the data in docs/decisions.md.
3. Write the calculations in analysis/<your_axis>.py, using src/metrics.py (no Streamlit in this file).
4. Replace the placeholder in pages/X_....py: call get_data() and sidebar_filters(), add the filters of your axis in the sidebar, then draw your charts with src/charts.py and a caption on each.
5. Add tests for your calculations in tests/.

