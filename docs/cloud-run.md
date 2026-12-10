# Cloud Run deployment and rollback | team-operated target

Local evidence is in evidence/. There is no hosted endpoint or cloud load measurement in this release. Use an authorized Google Cloud project with billing, Cloud Run, Cloud Build and Artifact Registry enabled, and an account permitted to deploy. Source deployment can create build and registry charges. The IAM-protected setting keeps the classroom service private. The following example commands use PowerShell from the repository root.

```powershell
$project = Read-Host 'Google Cloud project ID'
$region = Read-Host 'Approved Cloud Run region'
gcloud run deploy enrollment-assistant --source . --project $project --region $region --no-allow-unauthenticated --cpu 1 --memory 1Gi --concurrency 2 --min-instances 0 --max-instances 2
gcloud run services describe enrollment-assistant --project $project --region $region --format="value(status.url)"
gcloud run services proxy enrollment-assistant --project $project --region $region --port 8081
```

Open http://localhost:8081 through the authenticated proxy. Use the measured workload, record actual revision and limits, and rerun cold-start, throughput and multi-instance tests before making a capacity or cost claim. The example limits are deployment inputs for a first experiment. They are not established cloud capacity or team-approved targets. Source build downloads the public frozen model once. Serving uses the copy inside the image.

List revisions with `gcloud run revisions list --service enrollment-assistant --project $project --region $region`. Set `$previous` to a verified, healthy revision and run `gcloud run services update-traffic enrollment-assistant --project $project --region $region --to-revisions "$previous=100"`. Verify the returned release and check response behavior through the proxy. Rolling back a full image requires an actual earlier cloud revision; the classroom switch changes only the in-container policy model/index. For cloud immutability, package one selected release per revision and monitor platform metrics across replicas.

Provider references, checked 2026-12-10: https://cloud.google.com/run/docs/deploying-source-code · https://cloud.google.com/run/docs/securing/authenticating · https://cloud.google.com/run/docs/rollouts-rollbacks-traffic-migration · https://cloud.google.com/run/docs/monitoring
