# Wayfarer

A hosted trip planner with private, account-owned plans.

Visitors arrive at a responsive Wayfarer landing page with an itinerary preview
and clear paths to create an account or sign in. The public page introduces the
planner; each traveler's saved itinerary remains private to their own account.

## Run locally

Run `python trip.py`. Wayfarer opens in Chrome at `http://127.0.0.1:8000`.
Set `PORT` to use another port. Account and trip data is stored in
`wayfarer.sqlite3` beside the script.

## First-time setup

New accounts start with a trip questionnaire for dates, destination, transport,
budget and currency, traveler count and age groups, accommodation, meals, and
interests. Wayfarer then shows two editable itinerary styles with curated place
suggestions for supported destinations and suggested start times. Other
destinations get interest-based planning ideas. Suggestions are generated
locally, not live searches, opening-hour data, price quotes, or confirmed
bookings; check locations, travel times, and availability before going.
The overview features a soft pastel Seven Wonders panorama and adjusts its
palette and highlighted landmark to recognized trip destinations.
The layout adapts to phones, tablets, and desktop screens, with visible keyboard
focus and reduced-motion support.
During a trip, Wayfarer reminds you 10 minutes before timed itinerary activities
with an in-app alert and optional browser notification. Keep the planner open;
reminders use your device's local timezone, and browser alerts require
notification permission.
Suggested stops include links to Google Images and Maps so travelers can preview
places and find them. Itinerary stops are clearly labeled with the place name;
when adding an activity, enter its place or activity name. These links open in a
new tab and send only the selected place name and destination as the search
query when clicked.

## Free public hosting

Wayfarer supports PythonAnywhere's free Beginner account. It provides one web
app and a persistent home directory for the SQLite database, with a
`YOUR_USERNAME.pythonanywhere.com` address. The free plan has limited CPU,
storage, and outbound internet, so it is best for a small, low-traffic site.
See [PythonAnywhere's current plan limits](https://www.pythonanywhere.com/pricing/).
PythonAnywhere currently requires free users to log in and extend the site
every month to keep it enabled.

1. Create a free PythonAnywhere Beginner account and choose **Manual
   configuration** when adding a web app.
2. In a PythonAnywhere Bash console, clone this repository:

   ```sh
   git clone https://github.com/srinithirajesh1408/trip.git
   ```

3. Open the web app's WSGI configuration file. Add the project folder to
   `sys.path` and expose Wayfarer's WSGI application:

   ```python
   import sys

   project_path = "/home/YOUR_USERNAME/trip"
   if project_path not in sys.path:
       sys.path.insert(0, project_path)

   from trip import application
   ```

   Replace `YOUR_USERNAME` with your PythonAnywhere username.
4. Save the WSGI file and reload the web app. Its public address will be
   `https://YOUR_USERNAME.pythonanywhere.com`.

The SQLite database is stored beside the app files in your persistent home
directory. Each visitor must create an account and can only access the trip
saved to that account. The assistant does not check live availability or place
bookings; use provider websites to confirm prices, availability, and
reservations. Avoid storing passport numbers or other highly sensitive
information in trip notes.
