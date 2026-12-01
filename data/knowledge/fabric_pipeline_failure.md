
# Microsoft Fabric Pipeline Failure — Source File Missing

Problem:
A Microsoft Fabric data pipeline fails because a required source file is missing from its expected location.

Symptoms:
- The pipeline run reports FileNotFound or path-related errors.
- An ingestion activity fails before data transformation.
- The expected source file is missing or has been renamed.

Resolution:
1. Open the failed pipeline run in Microsoft Fabric.
2. Identify the activity reporting the missing file.
3. Verify the configured source path.
4. Confirm whether the upstream process delivered the file.
5. Correct the path or restore the missing file.
6. Rerun the pipeline after human approval.

Escalation:
Contact the upstream data provider if the expected file has not been delivered.
