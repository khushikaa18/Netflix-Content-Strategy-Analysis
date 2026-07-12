# Netflix Content Strategy Analysis

A data analytics project that analyzes **8,807 Netflix catalog records** using **PostgreSQL, Python, Pandas, Matplotlib, and Power BI**.

## Dashboard Preview

![Netflix Content Strategy Dashboard](./netflix-content-strategy-analysis-dashboard.png)

## Dataset Summary

| Metric | Count |
|---|---:|
| Total Titles | 8,807 |
| Movies | 6,131 |
| TV Shows | 2,676 |

## Project Objective

The project analyzes Netflix catalog trends across:

- Content type
- Genre
- Rating
- Country
- Release year
- Titles added by year

> The dataset contains catalog metadata, not user watch history. Therefore, the results represent content trends rather than confirmed audience preferences.

## Tech Stack

- **Database:** PostgreSQL, pgAdmin
- **Programming:** Python
- **Libraries:** Pandas, Matplotlib, SQLAlchemy
- **Dashboard:** Power BI
- **Version Control:** Git and GitHub

## Workflow

```text
Netflix Dataset
      ↓
PostgreSQL Cleaning and Analysis
      ↓
Python EDA and Validation
      ↓
Genre and Country Transformation
      ↓
Power BI Dashboard
```

## Data Processing

- Cleaned text and missing values
- Converted date and numeric columns
- Validated unique `show_id` values
- Split multiple genres into separate rows
- Split multiple countries into separate rows
- Used distinct title counts to prevent duplication

## Power BI Data Model

```text
NetflixTitles
     ├── TitleGenres
     └── TitleCountries
```

`NetflixTitles` contains one row per title, while the genre and country tables contain multiple rows for titles associated with multiple categories.

## Dashboard Features

- Total Titles, Movies, and TV Shows KPIs
- Type, country, and release-year slicers
- Genre distribution
- Rating distribution
- Titles added by year
- Country-level bubble map

## Main DAX Measure

```DAX
Total Titles =
DISTINCTCOUNT(NetflixTitles[show_id])
```

## Key Insights

- Movies form the majority of the catalog.
- TV-MA and TV-14 are among the most common ratings.
- International Movies, Dramas, and Comedies are among the major genres.
- The United States, India, and the United Kingdom have high title counts.
- Catalog additions increased significantly in later years.

## Run the Project

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a local `.env` file:

```env
DB_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/netflix_db
```

Run:

```bash
python netflix_analysis.py
```

## Requirements

```text
pandas
matplotlib
SQLAlchemy
psycopg2-binary
python-dotenv
```

## Limitations

- Uses a static dataset
- Does not include user engagement or watch-time data
- Contains some missing metadata
- Performs descriptive analysis, not machine-learning prediction

## Author

**Khushika Surana**

[GitHub Profile](https://github.com/khushikaa18)
