import os

import matplotlib.pyplot as plt
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine


# =========================================================
# 1. DATABASE CONNECTION
# =========================================================

# Load database URL from the .env file
load_dotenv()

db_url = os.getenv("DB_URL")

if not db_url:
    raise ValueError("DB_URL is missing from the .env file.")

engine = create_engine(db_url)


# =========================================================
# 2. LOAD DATA FROM POSTGRESQL
# =========================================================

df = pd.read_sql(
    "SELECT * FROM netflix_cleaned",
    engine
)

print("First 5 rows:")
print(df.head())

print("\nOriginal shape of dataset:", df.shape)


# =========================================================
# 3. CLEAN TEXT COLUMNS
# =========================================================

print("\nCleaning starts...")

for column in df.columns:
    if df[column].dtype == "object":

        # Replace newline characters with spaces
        df[column] = (
            df[column]
            .fillna("")
            .astype(str)
            .str.replace(r"[\n\r]+", " ", regex=True)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )

        # Convert empty strings back to missing values
        df[column] = df[column].replace("", pd.NA)


# =========================================================
# 4. REMOVE INVALID AND DUPLICATE TITLE IDS
# =========================================================

# show_id is the unique identifier for each Netflix title
df = df.dropna(subset=["show_id"])

duplicate_count = df["show_id"].duplicated().sum()

print("\nDuplicate show_id values:", duplicate_count)

if duplicate_count > 0:
    df = df.drop_duplicates(
        subset=["show_id"],
        keep="first"
    )


# =========================================================
# 5. CONVERT DATA TYPES
# =========================================================

df["release_year"] = pd.to_numeric(
    df["release_year"],
    errors="coerce"
)

df["year_added"] = pd.to_numeric(
    df["year_added"],
    errors="coerce"
)

# Your database contains date_added as a date column
if "date_added" in df.columns:
    df["date_added"] = pd.to_datetime(
        df["date_added"],
        errors="coerce"
    )

# This handles the old column name, if it still exists
elif "date_added_clean" in df.columns:
    df["date_added_clean"] = pd.to_datetime(
        df["date_added_clean"],
        errors="coerce"
    )


# =========================================================
# 6. BASIC DATA VALIDATION
# =========================================================

total_titles = df["show_id"].nunique()

movie_count = df.loc[
    df["type"] == "Movie",
    "show_id"
].nunique()

tv_show_count = df.loc[
    df["type"] == "TV Show",
    "show_id"
].nunique()

print("\n" + "=" * 45)
print("DATA VALIDATION")
print("=" * 45)

print("Total unique titles:", total_titles)
print("Movies:", movie_count)
print("TV Shows:", tv_show_count)

print("\nMissing values:")
print(df.isnull().sum())


# =========================================================
# 7. GENRE ANALYSIS
# =========================================================

# Keep only show_id and listed_in
genre_df = df[
    ["show_id", "listed_in"]
].copy()

# Remove brackets and quotes such as:
# ['Documentaries', 'International Movies']
genre_df["listed_in"] = (
    genre_df["listed_in"]
    .fillna("")
    .astype(str)
    .str.replace(r"[\[\]'\"]", "", regex=True)
    .str.split(",")
)

# Convert every genre into a separate row
genre_df = genre_df.explode("listed_in")

genre_df["listed_in"] = (
    genre_df["listed_in"]
    .astype(str)
    .str.strip()
)

# Remove empty genre rows
genre_df = genre_df[
    genre_df["listed_in"] != ""
]

# Remove duplicate show-genre combinations
genre_df = genre_df.drop_duplicates(
    subset=["show_id", "listed_in"]
)

# Rename the column
genre_df = genre_df.rename(
    columns={"listed_in": "genre"}
)

top_genres = (
    genre_df.groupby("genre")["show_id"]
    .nunique()
    .sort_values(ascending=False)
    .head(10)
)

print("\nTop 10 Genres:")
print(top_genres)

plt.figure(figsize=(10, 5))
top_genres.plot(kind="bar")

plt.title("Top 10 Netflix Genres")
plt.xlabel("Genre")
plt.ylabel("Number of Distinct Titles")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(
    "top_genres.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# =========================================================
# 8. RELEASE YEAR ANALYSIS
# =========================================================

release_year_counts = (
    df.dropna(subset=["release_year"])
    .groupby("release_year")["show_id"]
    .nunique()
    .sort_index()
)

print("\nRelease Year Trend:")
print(release_year_counts.tail(20))

plt.figure(figsize=(10, 5))

release_year_counts.plot(
    kind="line"
)

plt.title("Netflix Titles by Release Year")
plt.xlabel("Release Year")
plt.ylabel("Number of Distinct Titles")
plt.tight_layout()

plt.savefig(
    "release_year_trend.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# =========================================================
# 9. CONTENT TYPE DISTRIBUTION
# =========================================================

type_counts = (
    df.groupby("type")["show_id"]
    .nunique()
    .sort_values(ascending=False)
)

print("\nContent Type Distribution:")
print(type_counts)

plt.figure(figsize=(6, 4))

type_counts.plot(kind="bar")

plt.title("Movies vs TV Shows")
plt.xlabel("Content Type")
plt.ylabel("Number of Distinct Titles")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    "content_type_distribution.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# =========================================================
# 10. RATING ANALYSIS
# =========================================================

rating_counts = (
    df.dropna(subset=["rating"])
    .groupby("rating")["show_id"]
    .nunique()
    .sort_values(ascending=False)
    .head(10)
)

print("\nTop 10 Ratings:")
print(rating_counts)

plt.figure(figsize=(10, 5))

rating_counts.plot(kind="bar")

plt.title("Top 10 Netflix Ratings")
plt.xlabel("Rating")
plt.ylabel("Number of Distinct Titles")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    "rating_distribution.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# =========================================================
# 11. COUNTRY ANALYSIS
# =========================================================

country_df = df[
    ["show_id", "country"]
].copy()

# Remove brackets and quotes, if present
country_df["country"] = (
    country_df["country"]
    .fillna("")
    .astype(str)
    .str.replace(r"[\[\]'\"]", "", regex=True)
    .str.split(",")
)

# Convert each country into a separate row
country_df = country_df.explode("country")

country_df["country"] = (
    country_df["country"]
    .astype(str)
    .str.strip()
)

# Remove empty country values
country_df = country_df[
    country_df["country"] != ""
]

# Remove duplicate show-country combinations
country_df = country_df.drop_duplicates(
    subset=["show_id", "country"]
)

country_counts = (
    country_df.groupby("country")["show_id"]
    .nunique()
    .sort_values(ascending=False)
    .head(10)
)

print("\nTop 10 Countries:")
print(country_counts)

plt.figure(figsize=(10, 5))

country_counts.plot(kind="bar")

plt.title("Top 10 Countries by Netflix Titles")
plt.xlabel("Country")
plt.ylabel("Number of Distinct Titles")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig(
    "country_distribution.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# =========================================================
# 12. YEAR ADDED ANALYSIS
# =========================================================

year_added_counts = (
    df.dropna(subset=["year_added"])
    .groupby("year_added")["show_id"]
    .nunique()
    .sort_index()
)

print("\nYear-wise Content Added:")
print(year_added_counts)

plt.figure(figsize=(10, 5))

year_added_counts.plot(
    kind="line"
)

plt.title("Titles Added to Netflix by Year")
plt.xlabel("Year Added")
plt.ylabel("Number of Distinct Titles")
plt.tight_layout()

plt.savefig(
    "year_added_trend.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# =========================================================
# 13. EXPORT CLEANED FILES
# =========================================================

df.to_csv(
    "netflix_final_cleaned.csv",
    index=False
)

genre_df.to_csv(
    "title_genres.csv",
    index=False
)

country_df.to_csv(
    "title_countries.csv",
    index=False
)

print("\nFiles exported successfully:")

print("1. netflix_final_cleaned.csv")
print("2. title_genres.csv")
print("3. title_countries.csv")


# =========================================================
# 14. CLOSE DATABASE CONNECTION
# =========================================================

engine.dispose()

print("\nDatabase connection closed.")
print("Analysis completed successfully.")