
WITH daily AS (

    SELECT
        page_id,
        article_title,
        pageview_date,
        views AS daily_views

    FROM {{ ref('stg_wikimedia_pageviews') }}

),

enriched AS (

    SELECT
        page_id,
        article_title,
        pageview_date,
        daily_views,

        AVG(daily_views) OVER (
            PARTITION BY page_id
            ORDER BY pageview_date
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        ) AS rolling_7_day_avg,

        SUM(daily_views) OVER (
            PARTITION BY page_id
            ORDER BY pageview_date
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_views,

        RANK() OVER (
            PARTITION BY pageview_date
            ORDER BY daily_views DESC
        ) AS daily_rank

    FROM daily

)

SELECT *
FROM enriched
