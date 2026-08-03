# Assumptions

1. The inference input contains one tweet-text column named `Tweet`, `tweet`, or `text`.
2. The `Suicide` column may exist for offline evaluation but is excluded from the model prompt.
3. A minimum of 100 rows is sampled without replacement when sample mode is requested.
4. The default rate is 10 model calls per rolling second.
5. Every tweet receives exactly one allowed likelihood label.
6. `alert_of_risk` is derived in code rather than generated independently by the model.
7. AWS credentials are supplied by an IAM role or local AWS profile.
8. The selected Bedrock model is available in the configured AWS region.
9. The output is for technical evaluation and must not be treated as clinical advice.
10. The implementation phase will be submitted only after design approval.
