# Submission Checklist

## Step 1 — design

- [ ] Repository name exactly matches the assignment.
- [ ] Repository visibility is Private.
- [ ] Design branch is `tweet-llm-pipeline-design`.
- [ ] Architecture document is committed on the design branch.
- [ ] Pull request targets `main`.
- [ ] Required reviewer is added.
- [ ] Required collaborators have correct permissions.
- [ ] Wellfound confirmation message is sent.
- [ ] No implementation PR is opened before approval.

## Step 2 — implementation

- [ ] Design approval is recorded.
- [ ] Branch is `tweet-llm-implementation`.
- [ ] At least 100 tweets are processed without replacement.
- [ ] Bedrock is used for submitted inference.
- [ ] Maximum rate is 10 tweets per second.
- [ ] Target column is excluded from inference.
- [ ] Output contains both required columns.
- [ ] Test interview CSV runs without code modification.
- [ ] AWS viewer access is configured as requested.
- [ ] No credentials or API keys exist in Git.

## Step 3 — documentation

- [ ] English setup and deployment guide is complete.
- [ ] One challenge and resolution are documented.
- [ ] AI chat link is provided at least one day before interview.
- [ ] Candidate understands and can explain every module.
