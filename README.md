# Securities Licensing Compliance Tracker

A professional compliance management tool simulating real-world FINRA Form U4/U5
license tracking for a 200-person registered workforce.

## Features
- Real-time compliance dashboard with Plotly visualizations
- Automated alerts flagging licenses expiring in 30/60/90 days
- Pending disclosure tracker (U4 amendment workflow)
- CE (Continuing Education) completion gap analysis
- Multi-tab Excel audit report export
- Employee license lookup by name or ID
- CSV data export

## Tech Stack
Python, Streamlit, Pandas, Plotly, OpenPyXL, Faker

## Run Locally

pip install -r requirements.txt
streamlit run app.py

## Data Note
All data is synthetically generated using the Faker library, modeled on FINRA
Form U4/U5 data fields. No real employee or regulatory data is used.