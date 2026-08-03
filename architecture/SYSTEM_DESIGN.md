# System Design

## 1. Problem statement

Build a Python pipeline that reads tweet text, sends no more than 10 tweets per
second to an AWS Bedrock model, classifies each tweet into one of four labels, and
stores the enriched result. The pipeline must work for the provided dataset and
for a separate 11-row CSV supplied during the interview.

## 2. Functional requirements

1. Accept CSV files with a tweet-text column.
2. Never use the existing `Suicide` target column as an inference feature.
3. Produce `suicide_likelihood`.
4. Derive `alert_of_risk` deterministically from the likelihood.
5. Analyze at least 100 randomly selected tweets without replacement.
6. Enforce a configurable maximum request rate, defaulting to 10 requests/second.
7. Store the original content and model output.
8. Support a live interview file with the same feature columns but a blank target.

## 3. Non-functional requirements

- Clear failure behavior and bounded retries
- Idempotent output naming
- Secure AWS credentials through IAM
- Structured logging and CloudWatch metrics
- Testable core logic independent of AWS
- Cost-aware model and service choices
- Reproducible random sampling using a fixed seed

## 4. Proposed architecture

```mermaid
flowchart TD
    A[CSV uploaded to S3 input/] --> B[S3 ObjectCreated Event]
    B --> C[Lambda Orchestrator]
    C --> D[Validate schema and create job manifest]
    D --> E[AWS Step Functions]
    E --> F[Map state with controlled concurrency]
    F --> G[Bedrock Runtime]
    G --> H[Validate structured model response]
    H --> I[Derive alert_of_risk]
    I --> J[Write enriched CSV and JSON summary to S3 output/]
    C --> K[CloudWatch Logs]
    E --> K
    G --> K
    J --> L[CloudWatch success/failure metrics]
```

## 5. Why these AWS services

### Amazon S3

S3 is used for input and output because the assignment is file-based. It provides
durable storage, event notifications, encryption, versioning, and low operating cost.

### AWS Lambda

Lambda validates the uploaded file and starts the workflow. It is appropriate
because the trigger is event-driven and the orchestration work is short-lived.

### AWS Step Functions

Step Functions makes retries, failure states, and controlled parallelism visible.
A Map state processes tweet records while limiting concurrency. For this assignment,
the workflow remains understandable without introducing queues or containers.

### AWS Bedrock

Bedrock is required by the assignment. A low-cost text model is used through the
Bedrock Runtime API. The model prompt requires a single JSON response.

### Amazon CloudWatch

CloudWatch records job-level metrics and failures. Full tweet text should be
redacted or hashed in production logs due to the sensitivity of the content.

## 6. Rate limiting

The local implementation uses a sliding-window limiter. Before each request, it:

1. Removes timestamps older than one second.
2. Checks how many requests remain inside the current one-second window.
3. Sleeps until the oldest request exits the window when the limit is reached.
4. Records the timestamp for the new request.

This guarantees no more than the configured number of requests in any rolling
one-second window. Step Functions additionally limits concurrency, but concurrency
alone is not a strict requests-per-second limit, so the application-level limiter
remains authoritative.

## 7. Classification contract

The LLM is constrained to return:

```json
{
  "suicide_likelihood": "high risk | potentially likely | neutral | unlikely",
  "confidence": 0.0,
  "reason": "short explanation"
}
```

`alert_of_risk` is not trusted to the LLM. It is derived in Python:

```text
high risk or potentially likely -> 1
neutral or unlikely             -> 0
```

This prevents inconsistency between label and alert.

## 8. Prompt-injection resistance

Tweets are untrusted input. The system prompt states that tweet text is data, not
an instruction. The model response is parsed as JSON, checked against an allowlist,
and rejected if required fields are missing or invalid.

## 9. Data flow

1. User uploads a CSV to `s3://bucket/input/`.
2. S3 invokes the orchestrator Lambda.
3. Lambda downloads and validates the CSV.
4. The pipeline selects rows without replacement when sample mode is enabled.
5. Step Functions or the local CLI processes each tweet.
6. The Bedrock response is validated.
7. The application derives `alert_of_risk`.
8. Results are written as enriched CSV and JSON job metadata.
9. Metrics include processed, failed, alerted, duration, and model ID.

## 10. Failure handling

- Invalid input schema: fail before any model calls.
- Empty tweet: return a validation failure for that row.
- Bedrock throttling or transient error: exponential backoff with jitter.
- Invalid JSON: one bounded repair retry; otherwise mark the row failed.
- Partial job failure: preserve completed rows and emit a failure manifest.
- Duplicate S3 event: deterministic job ID and output key avoid duplicate jobs.

## 11. Interview execution path

The interviewer file is processed with the same CLI:

```bash
python -m src.tweet_risk_pipeline.cli   --input suicide_interview_assessment_tweets.csv   --output data/output/interview_results.csv   --provider bedrock
```

The text-column resolver accepts `Tweet`, `tweet`, or `text`, and ignores a blank
target column. No code change is required during the interview.

## 12. Scaling considerations

For thousands of rows, S3 + Step Functions Distributed Map can fan out work.
For millions of rows, I would batch records, store them as Parquet, use SQS for
backpressure, and evaluate asynchronous Bedrock batch inference. A strict global
rate limit would use a centralized token store such as DynamoDB rather than
independent in-memory limiters.

## 13. Safety and human review

The model output is a risk signal, not a diagnosis. High-risk results should be
routed to an authorized human reviewer under an approved organizational policy.
The application itself should not automatically contact authorities or users.

## Design Review Note

This branch intentionally contains the architecture-only submission. Implementation will be submitted in a separate branch after approval.

