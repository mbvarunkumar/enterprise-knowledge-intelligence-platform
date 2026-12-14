# Software Development Lifecycle
**Document ID:** ENG-001 | **Owner:** Engineering Enablement | **Version:** 1.2

## Purpose
This standard describes how product changes move from an idea to a supported production release at TechNova Technologies.

## Workflow
1. A product owner creates a work item with the problem, expected outcome, acceptance criteria and priority.
2. An engineer reviews the requirements and identifies dependencies, risks and test scenarios.
3. Work is implemented on a short-lived feature or fix branch. Direct commits to the protected `main` branch are prohibited.
4. The engineer opens a pull request (PR), links the work item and describes the design and test evidence.
5. At least two qualified reviewers approve a PR before it is merged. Authors cannot approve their own PR.
6. Required CI checks must pass before merge. These include formatting, static analysis, unit tests and build validation.
7. A release candidate is deployed to staging for functional and regression testing.
8. Production deployment follows the release approval process and includes a rollback plan.

## Definition of Done
A change is done when acceptance criteria are met, relevant tests pass, documentation is updated, security concerns are reviewed and the change is observable in production.

## Example
For a new invoice-export endpoint, the engineer adds API tests, permission tests and a failure-mode test for an unavailable accounting service. The PR includes sample request and response payloads. The feature is not considered complete merely because the endpoint works on the developer's laptop.

## Exceptions
Urgent fixes may use the emergency change process, but must be documented and retrospectively reviewed on the next business day.
