# Deployment Guide

## Prerequisites

- Python 3.11+
- AWS CLI configured
- AWS SAM CLI
- Bedrock model access in the selected region

## Deploy

```bash
sam build --template-file infrastructure/template.yaml
sam deploy --guided
```

Recommended answers:

- Enable S3 encryption: yes
- Block public access: yes
- Confirm IAM role creation: yes
- Set `BedrockModelId`: `amazon.nova-lite-v1:0`
- Set `RequestsPerSecond`: `10`

## Test the event flow

Upload a CSV:

```bash
aws s3 cp data/sample/suicide_interview_assessment_tweets.csv   s3://YOUR_BUCKET/input/interview.csv
```

Inspect CloudWatch logs and the generated object under `output/`.

## Security checklist

- Never add access keys to `.env` or Git.
- Use an IAM role for Lambda.
- Limit the Bedrock policy to the selected model.
- Limit S3 access to the project bucket.
- Enable AWS Budget alerts before running large jobs.
