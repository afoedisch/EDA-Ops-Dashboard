# EDA Ops Dashboard

A nonprofit operations dashboard for managing board members and grant pipelines.

## Features

- **Dashboard**: Overview of active board members, expiring terms, and grant summaries
- **Board Tracker**: Manage board member information with inline editing
- **Grant Pipeline**: Track grants by status with filtering and inline updates
- **CSV Import**: Easily import board members and grants from CSV files

## Getting Started

1. Run the application:
   ```bash
   python main.py
   ```

2. Access the dashboard at `http://localhost:5000`

## CSV Import

### Board Members CSV Format

Your CSV file should include these columns:
- `first_name`
- `last_name`
- `email`
- `position`
- `committee`
- `start_date` (MM/DD/YYYY)
- `expiration_date` (MM/DD/YYYY)
- `la_based` (Yes/No)
- `notes`

See `sample_board_members.csv` for an example.

### Grants CSV Format

Your CSV file should include these columns:
- `grant_title`
- `grantor`
- `status` (Pending, Submitted, Awarded, Denied, Update?)
- `due_date` (MM/DD/YYYY)
- `date_submitted` (MM/DD/YYYY)
- `amount` (number)
- `purpose`
- `match`
- `effort`
- `link`
- `notes`
- `reason_for_deny`

See `sample_grants.csv` for an example.

## How to Use

1. **Import Data**: Use the "Import CSV" button on Board Tracker or Grant Pipeline pages
2. **View Dashboard**: See real-time statistics on the main dashboard
3. **Edit Inline**: Update board member terms, grant statuses, and notes directly in the tables
4. **Filter Grants**: Click status filters to view specific grant categories

## Database

Data is stored in `eda_ops.db` (SQLite database) in the project root.

## Tech Stack

- **Backend**: Flask (Python)
- **Database**: SQLite3
- **Frontend**: HTML/CSS (no JavaScript frameworks)
- **Styling**: Custom CSS with modern design system
