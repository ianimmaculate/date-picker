# 🐾 Date Picker

A Streamlit app that asks someone on a date (the "No" button runs away), then plans it:
date → time → activity → restaurant → save an `.ics` / add to Google Calendar / send by email.
Cat memes are loaded live from [cataas.com](https://cataas.com).

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (Streamlit Community Cloud)

1. Go to <https://share.streamlit.io> and sign in with GitHub.
2. **New app** → pick this repo, branch `main`, main file `app.py`.
3. Deploy.
