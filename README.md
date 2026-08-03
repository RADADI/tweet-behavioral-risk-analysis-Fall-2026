# Tweet Behavioral Risk Analysis — Fall 2026

**Candidate:** Hemish Radadiya  
**Assignment:** TCXR AI Engineering Take-Home  
**Status:** Design and implementation prepared in separate Git branches.

This project classifies tweet text into one of four behavioral-risk labels using an
AWS Bedrock large language model:

- `high risk`
- `potentially likely`
- `neutral`
- `unlikely`

It also creates `alert_of_risk`:

- `1` for `high risk` or `potentially likely`
- `0` for `neutral` or `unlikely`

The existing `Suicide` column is never provided to the model during inference.
It is retained only for offline evaluation.

> This system is a technical demonstration. It is not a clinical diagnostic tool,
> emergency service, or replacement for qualified human review.

## Required submission sequence

The assignment requires design approval before implementation. Do not submit the
implementation pull request before the design is approved.

### Step 1 — architecture design

```bash
git checkout -b tweet-llm-pipeline-design
git add README.md architecture docs/ASSUMPTIONS.md docs/DECISIONS.md prompts
git commit -m "Add initial tweet risk pipeline architecture design"
git push -u origin tweet-llm-pipeline-design
```

Open a pull request from `tweet-llm-pipeline-design` to `main` and add `tcxr-jo`
as the reviewer. Invite `codyTCXR` and `RayTCXR` with read access.

### Step 2 — implementation, only after approval

After the design pull request is approved and merged:

```bash
git checkout main
git pull
git checkout -b tweet-llm-implementation
git add src tests infrastructure config scripts sql data/sample
git commit -m "Implement Bedrock tweet risk classification pipeline"
git push -u origin tweet-llm-implementation
```

Open a second pull request to `main` and request the required reviewer.

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r config/requirements.txt
cp config/.env.example .env
```

Run unit tests:

```bash
pytest
```

Run locally in mock mode:

```bash
python -m src.tweet_risk_pipeline.cli   --input data/sample/suicide_interview_assessment_tweets.csv   --output data/output/interview_results.csv   --provider mock   --rate 10
```

Run using AWS Bedrock:

```bash
python -m src.tweet_risk_pipeline.cli   --input data/sample/suicide_interview_assessment_tweets.csv   --output data/output/interview_results.csv   --provider bedrock   --model-id amazon.nova-lite-v1:0   --rate 10
```

## Input contract

The application accepts a CSV containing a text column. It searches the following
names in order:

1. `Tweet`
2. `tweet`
3. `text`

The optional `Suicide` column is excluded from the inference payload.

## Output contract

The output preserves the original columns and adds:

- `suicide_likelihood`
- `alert_of_risk`
- `model_confidence`
- `model_reason`
- `processed_at_utc`
- `model_id`
- `prompt_version`

## Architecture summary

```text
CSV upload
   |
   v
Amazon S3 input prefix
   |
   v
S3 ObjectCreated event
   |
   v
AWS Lambda orchestrator
   |
   v
AWS Step Functions Map state (controlled concurrency)
   |
   +--> AWS Bedrock model inference
   |
   +--> retry / backoff / validation
   |
   v
Amazon S3 output prefix
   |
   v
CloudWatch logs and metrics
```

The local CLI follows the same core interfaces as Lambda, allowing the interviewer’s
11-row CSV to be processed without changing application code.

Detailed design: [`architecture/SYSTEM_DESIGN.md`](architecture/SYSTEM_DESIGN.md)

## Repository structure

```text
README.md
architecture/       Architecture and sequence design
config/             Dependencies and environment template
data/               Raw and sample inputs
docs/               Assumptions, decisions, challenges, deployment
infrastructure/     AWS SAM template
prompts/            Versioned system prompt and AI usage notes
scripts/            Validation and deployment helpers
sql/                Optional evaluation schema and queries
src/                Python source code
tests/              Unit tests
```

## Security

- No AWS credentials or model keys are committed.
- Local configuration is loaded from `.env`, which is ignored by Git.
- AWS execution uses IAM roles with least-privilege policies.
- S3 encryption and Block Public Access are enabled.
- CloudWatch logs should avoid storing full tweet text in production.

## Cost controls

- Start with a low-cost Bedrock model such as Amazon Nova Lite.
- Process only the required rows.
- Use Step Functions controlled concurrency and bounded retries.
- Apply S3 lifecycle rules to generated artifacts.
- Set AWS Budgets and CloudWatch alarms before deployment.

## AI usage

AI was used for design review, code scaffolding, and documentation feedback.
All outputs were reviewed, tested, and edited. The project includes a prompt and
revision log under `prompts/`.

## Key interview explanation

I treated the problem as two related execution paths:

1. A production-style event-driven AWS path triggered by S3.
2. A local CLI path for reliable live demonstration.

Both paths reuse the same validation, prompt-building, model-client, rate-limiting,
and output-writing modules. This avoids having one implementation for the homework
and a different implementation for the interview.
