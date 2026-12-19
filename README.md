# 🐾 Date Picker

A Streamlit app that asks someone on a date (the "No" button runs away), then plans it:
date → time → activity → restaurant → save an `.ics` / add to Google Calendar / send by email.
Watercolor cat illustrations are bundled with the app and appear throughout the date-planning
steps; no external image service is required.

On the restaurant step, enter an area and choose rating/price preferences to open a matching
Google Maps search. This uses a Maps search link rather than the Places API, so rating and price
preferences are suggestions in the search query, not guaranteed strict filters. On the final
step, copy the generated planning prompt into Muse to get an improved itinerary.

The final step can also create a fixed invite or a flexible invite with dates, times, activities,
and food options for the recipient to choose from. Invite links are readable, versioned URLs and
include the selected plan details; they are not encrypted or access-controlled. Depending on the
chosen fields, they may contain names, email addresses, dietary needs, and other personal notes.
Share them only with the intended recipient. Anyone with the URL can view its contents.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (Streamlit Community Cloud)

1. Go to <https://share.streamlit.io> and sign in with GitHub.
2. **New app** → pick this repo, branch `main`, main file `app.py`.
3. Deploy.
