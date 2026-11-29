
SELECT
    page_id,
    title_slug,
    title_name,
    category,
    article_title,
    CAST(pageview_date AS DATE) AS pageview_date,
    CAST(views AS BIGINT) AS views,
    project,
    access,
    agent,
    granularity,
    CAST(ingested_at AS TIMESTAMP WITH TIME ZONE) AS ingested_at

FROM {{ source('wikimedia', 'raw_wikimedia_pageviews') }}

WHERE
    page_id IS NOT NULL
    AND pageview_date IS NOT NULL
    AND views >= 0
