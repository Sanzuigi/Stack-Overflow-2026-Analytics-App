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

**Question for the sponsor:**  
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

**Purpose of the section:**  
Identify which respondent profiles report the greatest difficulties finding the knowledge they need, and compare these difficulties across professional and geographical groups.

### Axis 2 — The sources

**Question for the sponsor:**  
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

**Purpose of the section:**  
Explore where respondents obtain work-related knowledge and compare how they evaluate the reliability and usefulness of different sources.

### Axis 3 — AI as a source

**Question for the sponsor:**  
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

**Purpose of the section:**  
Understand how respondents use AI as a source of knowledge, how much they trust its answers and what they do to verify those answers before using them.

### Axis 4 — The organisation

**Question for the sponsor:**  
*How do employers equip, govern and pay for AI, and who controls what the AI sees and remembers?*

**Main 2026 columns:**
- `AITUse` — 13,167 responses
- `AITrv` — 12,637 responses
- `AIAidopt` — 12,637 responses
- `TechBudget` — 20,915 responses
- `KnowledgeTrust` — 13,243 responses
- `AIRetain` — 12,825 responses

**Filters available to the reader:**
- Company size.
- Industry.
- Budget trend.
- Whether the respondent's organisation is buying tools (`PurchasePower`).

**Purpose of the section:**  
Analyse how organisations equip themselves for AI, how they manage and govern its use, and how purchasing decisions and control over information are distributed.

### Axis 5 — The work itself

**Question for the sponsor:**  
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

**Purpose of the section:**  
Evaluate whether respondents feel their work is better, easier or more satisfying, and identify the tasks for which AI is perceived as helpful.

---

## 3. Proposed project structure

The code should be organised to separate data management, shared analysis logic and the Streamlit interface.

```text
project/
│
├── app.py
│
├── pages/
│   ├── 1_The_people.py
│   ├── 2_The_sources.py
│   ├── 3_AI_as_a_source.py
│   ├── 4_The_organisation.py
│   └── 5_The_work_itself.py
│
├── data/
│   └── (downloaded data, not committed to Git)
│
├── src/
│   ├── data_loader.py
│   ├── data_cleaning.py
│   ├── filters.py
│   ├── metrics.py
│   └── charts.py
│
├── analysis/
│   ├── people.py
│   ├── sources.py
│   ├── ai_as_a_source.py
│   ├── organisation.py
│   └── work_itself.py
│
├── tests/
│   ├── test_data_loader.py
│   └── test_metrics.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

### Responsibilities of the main files

| File | Responsibility |
|---|---|
| `app.py` | Main dashboard and application entry point |
| `pages/` | Streamlit pages for the five validated axes |
| `data_loader.py` | Download and load the survey dataset |
| `data_cleaning.py` | Prepare columns and handle missing values |
| `filters.py` | Shared filtering functions |
| `metrics.py` | Shared calculations and respondent counts |
| `charts.py` | Reusable chart functions and consistent chart formatting |
| `analysis/` | Analysis logic specific to each axis |
| `tests/` | Tests for data loading and shared calculations |

The analysis files should not depend on Streamlit. They should return prepared data or results that the interface can display.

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
