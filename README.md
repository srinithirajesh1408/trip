# Wayfarer

A hosted trip planner with private, account-owned plans.

## Run locally

Run `python trip.py`. Wayfarer opens in Chrome at `http://127.0.0.1:8000`.
Set `PORT` to use another port. Account and trip data is stored in
`wayfarer.sqlite3` beside the script.

## First-time setup

New accounts start with a trip questionnaire for dates, destination, transport,
budget and currency, traveler count and age groups, accommodation, meals, and
interests. Wayfarer then shows two editable itinerary-outline styles to choose
from. Drafts are generated locally; they are not live searches, price quotes, or
confirmed bookings.
The overview features a soft pastel Seven Wonders panorama and adjusts its
palette and highlighted landmark to recognized trip destinations.
The layout adapts to phones, tablets, and desktop screens, with visible keyboard
focus and reduced-motion support.

## Publish a website anyone can use

1. Create a new GitHub repository containing only `trip.py`, `render.yaml`,
   `.gitignore`, and this README.
2. In Render, create a Blueprint from that repository and apply `render.yaml`.
3. Use the generated HTTPS address as the public website link. Each visitor
   creates an account and can only access the trip saved to that account.

The Render configuration uses a persistent disk for the SQLite database. A
persistent disk requires a paid Render web service. Keep that disk attached:
it contains all account and trip data. The hosting provider supplies HTTPS.
Each account is private; the site does not provide trip-sharing links.

The assistant answers from the signed-in user's saved trip. It does not check
live availability or place bookings. Use provider websites to confirm prices,
availability, and reservations. Avoid storing passport numbers or other
highly sensitive information in trip notes.
