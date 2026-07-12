CREATE TABLE netflix (
    show_id TEXT,
    type TEXT,
    title TEXT,
    director TEXT,
    cast_members TEXT,
    country TEXT,
    date_added TEXT,
    release_year TEXT,
    rating TEXT,
    duration TEXT,
    listed_in TEXT,
    description TEXT
);

DROP TABLE 

SELECT COUNT(*) FROM NETFLIX;

SELECT COUNT(*) AS total_missing_cast
FROM netflix
WHERE cast_members IS NULL OR cast_members = '';

SELECT type, COUNT(*) AS total
FROM netflix
GROUP BY type;

SELECT release_year, COUNT(*) AS movies_count
FROM netflix
WHERE type='Movie'
GROUP BY release_year
ORDER BY release_year;

ALTER TABLE netflix
ALTER COLUMN release_year TYPE INTEGER
USING release_year::INTEGER;

SELECT DISTINCT date_added
FROM netflix
LIMIT 20;

ALTER TABLE netflix ADD COLUMN date_added_clean DATE;

UPDATE netflix
SET date_added_clean = TO_DATE(date_added, 'Month DD, YYYY');

SELECT date_added, date_added_clean
FROM netflix
LIMIT 20;

SELECT COUNT(*)
FROM netflix
WHERE date_added IS NOT NULL
AND date_added_clean IS NULL;

ALTER TABLE netflix
ADD COLUMN year_added INTEGER;

UPDATE netflix
SET year_added = EXTRACT(YEAR FROM date_added_clean);

SELECT COUNT(*) FROM netflix;

SELECT type, COUNT(*) AS total
FROM netflix
GROUP BY type;

SELECT year_added, COUNT(*) AS titles_added
FROM netflix
GROUP BY year_added
ORDER BY year_added;

SELECT country, COUNT(*) AS total
FROM netflix
GROUP BY country
ORDER BY total DESC
LIMIT 10;

SELECT rating, COUNT(*) AS total
FROM netflix
GROUP BY rating
ORDER BY total DESC;

WITH country_count AS (
    SELECT country, COUNT(*) AS total_titles
    FROM netflix
    WHERE country IS NOT NULL AND country <> ''
    GROUP BY country
)
SELECT *
FROM country_count
ORDER BY total_titles DESC
LIMIT 10;

WITH yearly_content AS (
    SELECT year_added, COUNT(*) AS total_added
    FROM netflix
    WHERE year_added IS NOT NULL
    GROUP BY year_added
)
SELECT *
FROM yearly_content
ORDER BY year_added;

WITH rating_summary AS (
    SELECT type, rating, COUNT(*) AS total_titles
    FROM netflix
    WHERE rating IS NOT NULL AND rating <> ''
    GROUP BY type, rating
)
SELECT *
FROM rating_summary
ORDER BY type, total_titles DESC;

WITH release_trend AS (
    SELECT release_year, type, COUNT(*) AS total_titles
    FROM netflix
    WHERE release_year IS NOT NULL
    GROUP BY release_year, type
)
SELECT *
FROM release_trend
ORDER BY release_year, type;

WITH recent_content AS (
    SELECT year_added, type, COUNT(*) AS total_titles
    FROM netflix
    WHERE year_added >= 2018
    GROUP BY year_added, type
)
SELECT *
FROM recent_content
ORDER BY year_added, type;

CREATE TABLE netflix_cleaned AS
SELECT
    show_id,
    type,
    title,
    director,
    cast_members,
    country,
    date_added_clean,
    release_year,
    rating,
    duration,
    listed_in,
    description,
    year_added
FROM netflix;

SELECT
    table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name IN ('netflix', 'netflix_cleaned')
ORDER BY table_name, ordinal_position;

SELECT
    'netflix' AS table_name,
    COUNT(*) AS total_rows,
    COUNT(DISTINCT show_id) AS distinct_titles
FROM netflix

UNION ALL

SELECT
    'netflix_cleaned' AS table_name,
    COUNT(*) AS total_rows,
    COUNT(DISTINCT show_id) AS distinct_titles
FROM netflix_cleaned;

SELECT
    type,
    COUNT(*) AS total_rows,
    COUNT(DISTINCT show_id) AS distinct_titles
FROM netflix_cleaned
GROUP BY type
ORDER BY distinct_titles DESC;

SELECT
    show_id,
    COUNT(*) AS occurrences
FROM netflix_cleaned
GROUP BY show_id
HAVING COUNT(*) > 1
ORDER BY occurrences DESC;

SELECT
    MIN(date_added_clean) AS earliest_date,
    MAX(date_added_clean) AS latest_date,
    COUNT(*) FILTER (
        WHERE date_added_clean IS NULL
    ) AS missing_date_added,
    COUNT(*) FILTER (
        WHERE year_added IS NULL
    ) AS missing_year_added
FROM netflix_cleaned;

SELECT
    show_id,
    date_added_clean,
    year_added
FROM netflix_cleaned
WHERE date_added_clean IS NOT NULL
  AND year_added IS DISTINCT FROM
      EXTRACT(YEAR FROM date_added_clean)::INTEGER;

SELECT
    COUNT(*) AS missing_country
FROM netflix_cleaned
WHERE country IS NULL
   OR TRIM(country) = '';

DROP TABLE IF EXISTS title_genres;

CREATE TABLE title_genres AS
SELECT DISTINCT
    n.show_id,
    TRIM(genre_value) AS genre
FROM netflix_cleaned AS n
CROSS JOIN LATERAL
    REGEXP_SPLIT_TO_TABLE(
        REGEXP_REPLACE(
            COALESCE(n.listed_in, ''),
            '[\[\]''"]',
            '',
            'g'
        ),
        '\s*,\s*'
    ) AS genre_value
WHERE TRIM(genre_value) <> '';

SELECT
    COUNT(*) AS genre_rows,
    COUNT(DISTINCT show_id) AS titles_with_genres
FROM title_genres;

DROP TABLE IF EXISTS title_countries;

CREATE TABLE title_countries AS
SELECT DISTINCT
    n.show_id,
    TRIM(country_value) AS country
FROM netflix_cleaned AS n
CROSS JOIN LATERAL
    REGEXP_SPLIT_TO_TABLE(
        REGEXP_REPLACE(
            COALESCE(n.country, ''),
            '[\[\]''"]',
            '',
            'g'
        ),
        '\s*,\s*'
    ) AS country_value
WHERE TRIM(country_value) <> '';

SELECT
    COUNT(*) AS country_rows,
    COUNT(DISTINCT show_id) AS titles_with_country
FROM title_countries;

SELECT
    g.genre,
    COUNT(DISTINCT n.show_id) AS total_titles
FROM netflix_cleaned AS n
INNER JOIN title_genres AS g
    ON n.show_id = g.show_id
GROUP BY g.genre
ORDER BY total_titles DESC
LIMIT 10;

--top countries
SELECT
    c.country,
    COUNT(DISTINCT n.show_id) AS total_titles
FROM netflix_cleaned AS n
INNER JOIN title_countries AS c
    ON n.show_id = c.show_id
GROUP BY c.country
ORDER BY total_titles DESC
LIMIT 10;

WITH genre_counts AS (
    SELECT
        n.type,
        g.genre,
        COUNT(DISTINCT n.show_id) AS total_titles
    FROM netflix_cleaned AS n
    INNER JOIN title_genres AS g
        ON n.show_id = g.show_id
    GROUP BY n.type, g.genre
),
ranked_genres AS (
    SELECT
        type,
        genre,
        total_titles,
        ROW_NUMBER() OVER (
            PARTITION BY type
            ORDER BY total_titles DESC
        ) AS genre_rank
    FROM genre_counts
)
SELECT
    type,
    genre,
    total_titles
FROM ranked_genres
WHERE genre_rank <= 5
ORDER BY type, genre_rank;

