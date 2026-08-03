-- Distribution of model classifications
SELECT
    suicide_likelihood,
    COUNT(*) AS tweet_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM tweet_classification
GROUP BY suicide_likelihood
ORDER BY tweet_count DESC;

-- Alert rate
SELECT
    COUNT(*) AS total_tweets,
    SUM(alert_of_risk) AS alert_count,
    ROUND(100.0 * AVG(alert_of_risk), 2) AS alert_rate_percent
FROM tweet_classification;

-- Average confidence by label
SELECT
    suicide_likelihood,
    ROUND(AVG(model_confidence), 3) AS average_confidence
FROM tweet_classification
GROUP BY suicide_likelihood
ORDER BY average_confidence DESC;

-- Optional binary agreement with the supplied reference label
SELECT
    CASE
        WHEN reference_label LIKE 'Potential Suicide%' THEN 1
        ELSE 0
    END AS reference_alert,
    alert_of_risk,
    COUNT(*) AS tweet_count
FROM tweet_classification
WHERE reference_label IS NOT NULL
GROUP BY reference_alert, alert_of_risk
ORDER BY reference_alert, alert_of_risk;
