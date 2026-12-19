# 🐾 Date Picker

A Streamlit app that asks someone on a date (the "No" button runs away), then plans it:
date → time → activity → restaurant → save an `.ics` / add to Google Calendar / send by email.
Animated cartoon cat illustrations are drawn directly in the app, so they do not depend on an
external cat-photo service.

On the restaurant step, enter an area and choose rating/price preferences to open a matching
Google Maps search. This uses a Maps search link rather than the Places API, so rating and price
preferences are suggestions in the search query, not guaranteed strict filters. On the final
step, copy the generated planning prompt into Muse to get an improved itinerary.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (Streamlit Community Cloud)

1. Go to <https://share.streamlit.io> and sign in with GitHub.
2. **New app** → pick this repo, branch `main`, main file `app.py`.
3. Deploy.
