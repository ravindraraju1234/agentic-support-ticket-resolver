# Power BI Refresh Failure — Invalid Credentials

Problem:
A Power BI semantic model refresh fails because the credentials
used to access the data source are invalid or expired.

Symptoms:
- Scheduled refresh fails.
- Power BI Service displays a credentials-related error.
- The data source may require reauthentication.

Resolution:
1. Open the semantic model settings in Power BI Service.
2. Navigate to Data source credentials.
3. Update or reauthenticate the credentials.
4. Verify gateway settings if an on-premises source is used.
5. Run a manual refresh to confirm the issue is resolved.

Escalation:
If authentication continues to fail, contact the data source
administrator to verify account permissions.
