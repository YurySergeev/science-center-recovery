# Science center recovery

Results of a data-mining project on how science centers' attendance recovered after COVID-19, using the
Association of Science and Technology Centers (ASTC) Annual Statistics surveys of 2017-2025.

- **Write-up:** https://yurysergeev.github.io/science-center-recovery/
- **Sandbox:** https://science-center-recovery.onrender.com/ (free host: kept awake on weekdays from 8 am to 6 pm
  New York time by `.github/workflows/keep-awake.yml`; at other times the first visit can take about a minute while it starts)

## What is in this repository

| Folder | What it holds |
|---|---|
| `results/` | The exported results, as JSON. Summaries only (see below). |
| `app/` | The sandbox, a Streamlit app that reads `results/`. It never fits a model. |
| `checks/privacy.py` | The check every results file has to pass. |
| `tests/` | Tests for the results, the check and the app. |

The survey data is not here. ASTC licenses it, and the permission covers sharing results, not the data. The
analysis code that produced `results/` stays in a private repository for the same reason.

## What "summaries only" means

- No organization names or ids, and nothing stored per organization.
- Indexes, shares, counts and model scores only, never attendance or money in original units.
- Every median or share comes from at least 5 organizations; smaller groups show their size only.
- Curves are medians, not means, so two overlapping groups can't be subtracted to recover one organization.

`tests/test_privacy.py` runs `checks/privacy.py` on every file in `results/`. The tests run on GitHub for every
push, and Render deploys only after they pass.

## Run the sandbox on your computer

```powershell
pip install -r requirements-dev.txt
python -m pytest -q
streamlit run app/Home.py
```

## Data credit

ASTC Annual Statistics, 2017-2025 surveys, used with permission. The data itself is not included.
