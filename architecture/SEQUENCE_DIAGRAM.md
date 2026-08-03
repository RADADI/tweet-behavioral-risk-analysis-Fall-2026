# Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant S3 as Amazon S3
    participant Lambda as Orchestrator Lambda
    participant SFN as Step Functions
    participant App as Python Classifier
    participant BR as AWS Bedrock
    participant CW as CloudWatch

    User->>S3: Upload CSV
    S3->>Lambda: ObjectCreated event
    Lambda->>Lambda: Validate schema and create job_id
    Lambda->>SFN: Start execution
    loop For each tweet
        SFN->>App: Process tweet
        App->>App: Wait for rate-limit permit
        App->>BR: Invoke model with versioned prompt
        BR-->>App: JSON classification
        App->>App: Validate label and derive alert
        App-->>SFN: Structured result
    end
    SFN->>S3: Write enriched CSV and metadata
    SFN->>CW: Emit job metrics
```
