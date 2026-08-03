# Engineering Decisions

## Separate local and AWS entry points, shared core

The live interview creates operational risk: cloud deployment, IAM, and network
issues can fail even when business logic is correct. I kept a local CLI and an
AWS Lambda entry point, but both reuse the same classifier, validator, prompt, and
rate limiter.

## Derive the alert instead of asking the model

The alert is a deterministic mapping from the likelihood label. Generating both
fields independently would allow contradictory results, such as `neutral` with
an alert value of `1`.

## Preserve original content

The output keeps the original columns and adds new fields. This allows audit,
evaluation, and comparison without mutating the source dataset.

## Sliding-window limiter

A fixed sleep of 0.1 seconds is easy but can drift and does not precisely enforce
a rolling maximum. The sliding-window limiter measures real request timestamps.

## Structured model output

A JSON-only response is easier to validate than prose. The code rejects labels
outside the allowlist and clamps confidence to the range 0–1.

## Bedrock model choice

Amazon Nova Lite is the default because it is suitable for short classification
tasks and is cost-conscious. The model ID is configurable so the project does not
depend on one model.

## No automatic action based on classification

The assignment asks for an alert field, not automated intervention. A high-risk
classification should be reviewed by an authorized human under a defined policy.
