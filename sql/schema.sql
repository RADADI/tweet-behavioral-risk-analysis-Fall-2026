CREATE TABLE IF NOT EXISTS tweet_classification (
    classification_id INTEGER PRIMARY KEY,
    source_row_number INTEGER NOT NULL,
    tweet_text TEXT NOT NULL,
    reference_label TEXT,
    suicide_likelihood TEXT NOT NULL CHECK (
        suicide_likelihood IN (
            'high risk',
            'potentially likely',
            'neutral',
            'unlikely'
        )
    ),
    alert_of_risk INTEGER NOT NULL CHECK (alert_of_risk IN (0, 1)),
    model_confidence REAL NOT NULL CHECK (
        model_confidence >= 0.0 AND model_confidence <= 1.0
    ),
    model_reason TEXT NOT NULL,
    model_id TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    processed_at_utc TEXT NOT NULL
);
