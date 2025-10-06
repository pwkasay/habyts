# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Flask-based habit tracking web application called "Weekly Pulse". It implements a minimal, week-at-a-time habit tracking system focused on anchor habits rather than comprehensive daily tracking. The philosophy is "70% is the target" - emphasizing sustainable progress over perfection.

## Running the Application

```bash
python main.py
```

The app will:
1. Initialize the database if it doesn't exist (with 5 default habits)
2. Start Flask development server on http://localhost:5000
3. Enable debug mode for auto-reload on file changes

## Architecture

The application follows a modular Flask structure with separated concerns:

### File Structure
```
habyts/
├── main.py              # Application entry point, Flask app initialization
├── database.py          # Database initialization and helper functions
├── routes.py            # All Flask route handlers
├── templates/
│   └── index.html       # Single-page Jinja2 template
├── static/
│   ├── css/
│   │   └── style.css    # All application styles
│   └── js/
│       └── app.js       # Client-side JavaScript
└── habits.db            # SQLite database (auto-created)
```

### Database Schema

- `habits`: Core habit definitions with implementation intentions (if-then statements)
- `completions`: Daily habit completion percentages (0%, 50%, 100%) with unique constraint on (date, habit_id)
- `energy_audits`: Daily energy ratings across four dimensions (physical, emotional, mental, spiritual)
- `reflections`: Weekly reflection prompts (energy_gave, energy_drained, adjust_next)

### Key Design Patterns

- **Week-based views**: All data organized around Monday-Sunday weeks (calculated via `get_week_dates()`)
  - Week navigation via query parameter: `/?week=YYYY-MM-DD` (any date within the desired week)
  - Data is scoped to the viewed week, not just the current week
- **Percentage tracking**: Habits tracked as 0/50/100 rather than binary complete/incomplete
- **Implementation intentions**: Each habit includes an "if-then" statement following behavior design research
- **Real-time persistence**: All changes auto-save after 1 second (reflections) or immediately (completions, energy)
- **Context-aware saving**: Frontend passes week/date context to backend to ensure data saves to correct time period
  - Energy audits save to the appropriate date (today if viewing current week, otherwise the viewed week's Sunday)
  - Reflections save to the viewed week's Monday
  - Habit completions save to their specific dates

### Route Structure

- **GET `/`**: Main view, accepts optional `?week=YYYY-MM-DD` query parameter
  - Loads habits, completions, energy audits, and reflections for the specified week
  - Passes `prev_week`, `next_week`, and `current_week` to template for navigation
  - Passes `weekStart` and `today` as data attributes on `<body>` tag for JavaScript context

- **POST `/save_completion`**: Saves habit completion percentage
  - Expects: `{date, habitId, percentage}`

- **POST `/save_energy`**: Saves energy audit dimension
  - Expects: `{date, dimension, value}`
  - Uses INSERT or UPDATE pattern with f-string for dynamic column name

- **POST `/save_reflection`**: Saves weekly reflection field
  - Expects: `{week_start, field, value}`
  - Uses INSERT or UPDATE pattern with f-string for dynamic column name

### JavaScript Architecture

- Week context loaded from `data-week-start` and `data-today` attributes on `<body>` tag
- `getEnergyDate()` determines which date to use for energy audits based on viewed week
- All save operations include proper date/week context to ensure historical data integrity
- Week navigation reloads page with `?week=` query parameter

## Database Operations

Direct SQLite access:
```bash
sqlite3 habits.db
```

The database auto-initializes on first run via `init_db()` imported from `database.py`.

## Code Structure Notes

- All routes use `get_db()` helper from `database.py` which returns a connection with `row_factory = sqlite3.Row` for dict-like access
- Routes are registered via `register_routes(app)` function in `routes.py`
- `get_week_dates(reference_date=None)` accepts optional date string or date object to calculate Monday-Sunday for any week
- SQL string formatting in energy/reflection endpoints uses f-strings - consider parameterized queries for additional dimensions/fields
- Database initialization happens automatically on app startup in `main.py`
