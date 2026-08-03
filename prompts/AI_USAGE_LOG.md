# AI Usage and Revision Log

This file must reflect the candidate's real workflow before submission.

## Session 1 — Requirements and architecture

**Goal:** Convert the assignment requirements into an event-driven AWS design.

**AI assistance used for:**
- Comparing Lambda-only orchestration with Step Functions.
- Identifying rate-limiting and retry risks.
- Drafting an initial system-design outline.

**Candidate review and changes:**
- Chose S3 because the input and output are file-based.
- Kept a local CLI for the live interview.
- Made `alert_of_risk` deterministic instead of model-generated.
- Added explicit safety and human-review limitations.
- Removed unnecessary services to keep cost and complexity low.

## Session 2 — Implementation scaffolding

**Goal:** Create testable interfaces for Bedrock, validation, and rate limiting.

**AI assistance used for:**
- Initial module layout.
- Unit-test scenarios.
- JSON response-validation edge cases.

**Candidate review and changes:**
- Renamed variables for clarity.
- Added allowlist validation.
- Added a fake model provider for offline testing.
- Added bounded retry behavior.
- Confirmed the target column is not sent to inference.

## Before submission

Replace this section with:
- The actual chat link required by TCXR.
- The date and approximate time spent.
- Specific edits made after reviewing AI output.
