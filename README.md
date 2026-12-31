# AdTech Analytics Platform

A full-stack advertising analytics platform built with **Python, FastAPI, SQLAlchemy, React, and SQLite**. The platform simulates advertising event ingestion, campaign performance reporting, conversion attribution, and data quality monitoring.

The goal is to demonstrate how advertising data can be collected, validated, analyzed, and presented through an interactive dashboard.

## Features

### Campaign Management
- Create and manage advertising campaigns.
- Organize campaigns by client and advertising channel.
- Filter campaigns by client, channel, and status.
- Pause and resume campaigns.

### Advertising Event Ingestion
- Ingest impression, click, and conversion events.
- Associate events with advertising campaigns.
- Prevent duplicate event ingestion using unique event IDs.
- Validate incoming event data.

### Campaign Analytics
- Calculate impressions, clicks, and conversions.
- Calculate click-through rate (CTR).
- Calculate conversion rate.
- Track total conversion value.
- Visualize campaign performance through interactive charts.

### Conversion Attribution
- Implement last-click attribution.
- Associate conversions with the most recent eligible advertising interaction.
- Analyze conversion attribution across campaigns.

### Data Quality Monitoring
- Detect duplicate advertising events.
- Identify campaigns without recorded activity.
- Flag invalid or inconsistent event data.
- Generate diagnostic reports to help investigate data issues.

### Interactive Dashboard
- View campaign performance metrics.
- Create campaigns and manage campaign status.
- Explore attribution results.
- Monitor advertising data quality.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Database | SQLite, SQLAlchemy |
| Frontend | React, JavaScript |
| Charts | Recharts |
| Icons | Lucide React |
| Testing | Pytest, FastAPI TestClient |
| Version Control | Git, GitHub |

## Architecture

The application uses a React frontend connected to a FastAPI backend. The backend handles API requests, business logic, event processing, analytics, and database operations.

```text
                 React Frontend
                 (Vite Dashboard)
                        |
                        | HTTP Requests
                        v
                 FastAPI Backend
                        |
          +-------------+-------------+
          |             |             |
          v             v             v
      Campaigns       Events       Analytics
          |             |             |
          +-------------+-------------+
                        |
                        v
                 SQLAlchemy ORM
                        |
                        v
                   SQLite DB
```

## Project Structure

```text
adtech-analytics-platform/
|
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── analytics.py
│   │   ├── attribution.py
│   │   └── diagnostics.py
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_analytics.py
│   │   ├── test_attribution.py
│   │   ├── test_attribution_api.py
│   │   ├── test_diagnostics_api.py
│   │   └── test_campaign_api.py
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── package-lock.json
│
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/nima-hashi/adtech-analytics-platform.git

cd adtech-analytics-platform
```

### 2. Set up the backend

```bash
cd backend

python3 -m venv venv

source venv/bin/activate

pip install -r requirements.txt
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

The backend runs at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 3. Set up the frontend

Open a separate terminal:

```bash
cd frontend

npm install

npm run dev
```

The frontend runs at:

`http://localhost:5173`

### 4. Run automated tests

From the `backend` directory, with the virtual environment activated:

```bash
pytest -v
```

The tests use an isolated in-memory SQLite database to avoid modifying the development database.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Check backend health |
| POST | `/api/clients` | Create a client |
| GET | `/api/clients` | Retrieve clients |
| POST | `/api/campaigns` | Create a campaign |
| GET | `/api/campaigns` | Retrieve and filter campaigns |
| PUT | `/api/campaigns/{campaign_id}/status` | Pause or resume a campaign |
| POST | `/api/events` | Ingest advertising events |
| GET | `/api/events` | Retrieve advertising events |
| GET | `/api/campaigns/{campaign_id}/analytics` | Retrieve campaign analytics |
| GET | `/api/attribution` | Retrieve conversion attribution |
| GET | `/api/diagnostics` | Run data quality diagnostics |

## Engineering Highlights

- Designed RESTful APIs using FastAPI.
- Implemented relational data models and database relationships using SQLAlchemy.
- Built event ingestion and duplicate prevention logic.
- Developed campaign analytics and conversion attribution logic.
- Implemented data validation and diagnostic checks.
- Created automated backend tests using Pytest and FastAPI TestClient.
- Built an interactive React dashboard for campaign management and reporting.

## Dashboard Screenshot

![AdTech Analytics Dashboard](screenshots/Screen Shot 2026-12-30 at 7.55.08 PM.png)

## Future Improvements

- Integrate the Google Ads API to retrieve real campaign performance data.
- Add additional attribution models, including first-click and multi-touch attribution.
- Introduce actual advertising spend tracking for CPC, CPA, and ROAS calculations.
- Expand data quality monitoring with more detailed partner troubleshooting reports.
- Deploy the application to a cloud hosting platform.

## Author

**Nima Hashi**

- GitHub: [nima-hashi](https://github.com/nima-hashi)
- LinkedIn: [nimahashi](https://www.linkedin.com/in/nimahashi/)