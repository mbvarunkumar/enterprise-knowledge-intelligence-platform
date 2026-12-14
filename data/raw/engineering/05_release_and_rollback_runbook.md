# Release and Rollback Runbook
**Document ID:** ENG-005 | **Owner:** Release Engineering

## Release preparation
- Confirm the release version and included work items.
- Verify required CI checks and staging test results.
- Review open high-severity defects and known limitations.
- Confirm database migrations are backward-compatible or have a tested recovery plan.
- Prepare release notes and identify the deployment owner.

## Approval
Production deployments require approval from the engineering lead. The approval record must identify the release, target environment, validation evidence and rollback approach.

## Deployment
Deploy through the approved CI/CD pipeline. Record start time, build identifier and operator. Do not make undocumented manual changes to production.

## Verification
After deployment, verify health checks, error rate, latency and the most important business workflow. The responsible engineer monitors the service for at least 30 minutes after a routine release.

## Rollback triggers
Consider rollback when a release causes sustained elevated errors, a critical workflow becomes unavailable, data integrity is at risk or security controls fail.

## Rollback procedure
1. Notify the incident channel and release owner.
2. Stop further rollout.
3. Deploy the last known-good version using the approved pipeline.
4. Verify health checks and business workflows.
5. Record the decision, timestamps, build identifiers and observed impact.
6. Create a follow-up incident or defect with a named owner.

A database migration must not be reversed blindly. Follow the migration-specific recovery instructions and protect data written after deployment.
