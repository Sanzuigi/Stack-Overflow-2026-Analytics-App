# Stack Overflow 2026 Analytics App

Streamlit app on the Stack Overflow Developer Survey 2026, for the DINUM. Our message: AI did not fix the knowledge problem for developers, it moved it.

The app has a main dashboard with the message for the sponsor and five axes: the people, the sources, AI as a source, the organisation and the work itself.

## Run it from a fresh clone

You need Python 3.11 or more and git.

```
git clone https://github.com/Sanzuigi/Stack-Overflow-2026-Analytics-App
cd Stack-Overflow-2026-Analytics-App
python -m venv .venv
```

Activate the environment. On Windows (PowerShell):

```
.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```
source .venv/bin/activate
```

Then install and run:

```
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501. The data is not in the repository: the first run downloads the survey (about 120 MB) from the official Stack Overflow archive into data/raw/2026/, which takes a minute or two. After that it is read from disk.

If you already have the files somewhere else, you can point the app to them with the SO_DATA_DIR variable (the folder must contain 2026/survey_results_public.csv and 2026/survey_results_schema.csv).

## Run the tests

```
pytest
```

The tests use small fake data, so they don't need the download.

## Documentation

- [docs/01_Takeover.md](docs/01_Takeover.md): what we learned about the survey (step 1)
- [docs/02_framing.md](docs/02_framing.md): sponsor, message, five axes and mockups (step 2)
- [docs/03_Architecture.md](docs/03_Architecture.md): technical architecture: files, functions, data flow, cache and session state
- [docs/decisions.md](docs/decisions.md): the choices we made on the data, and the ones still to confirm
- [notebooks/01_takeover_2026.ipynb](notebooks/01_takeover_2026.ipynb): exploration notebook

## Data

Stack Overflow Developer Survey 2026, 30,903 valid respondents. The respondents are volunteers who answered an online survey, so the shares describe them and not all developers. Data under ODbL 1.0, contents under DbCL 1.0.
