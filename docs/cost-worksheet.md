# Phase 7 monthly cost comparison

This worksheet uses USD prices for Iowa (us-central1) checked on December 17, 2026. The four columns are alternative budgets for the same service. The recorded workload ran locally.

[Waterloo’s 2025 enrolment](https://uwaterloo.ca/about/facts) was over 41,000 students. For a 30-day month we modelled 41,000 questions at 1x and 410,000 at 10x. If half the day's traffic arrives in a two-hour window, that window averages 0.095 or 0.95 requests per second. The 10x case increases the question count within the same hours.

| Input or result | Fixed 1x | Autoscaled 1x | Fixed 10x | Autoscaled 10x |
|---|---:|---:|---:|---:|
| Queries | 41,000 | 41,000 | 410,000 | 410,000 |
| Billing mode | Instance | Request | Instance | Request |
| Instances | 1 | 0 to 2 | 1 | 0 to 2 |
| Billed instance-seconds | 2,592,000 | 6,450 | 2,592,000 | 61,800 |
| CPU and memory | $51.84 | $0.170925 | $51.84 | $1.6377 |
| Request fees | Included | $0.0164 | Included | $0.1640 |
| Builds, image storage, logs and traffic | $0.2476 | $0.2476 | $0.5080 | $0.5080 |
| **Monthly total at list prices** | **$52.09** | **$0.43** | **$52.35** | **$2.31** |
| Per query at list prices | $0.00127043 | $0.00001061 | $0.00012768 | $0.00000563 |
| Per 1,000 at list prices | $1.27043 | $0.01061 | $0.12768 | $0.00563 |
| **Monthly total with full free tier** | **$46.67** | **$0.05** | **$46.67** | **$0.05** |

## How we counted time

The [Cloud Run configuration](cloud-run.md) gives an instance 1 vCPU and 1 GiB, with room for two concurrent requests. FLAN-T5 runs in the container. There is no separate per-token fee.

One fixed instance runs for 30 × 24 × 3,600 seconds. For autoscaling we used the [single-user test](../evidence/load.json) as a proxy for isolated requests. Rounding each of the 80 local times up to 0.1-second intervals gave 40 at 0.1 seconds and 40 at 0.2 seconds. Our monthly time allowance is 0.15 seconds per query plus 10 seconds a day for startup and shutdown, with no idle minimum or startup boost. Actual cloud times depend on cold starts and overlap. The load test did not measure them.

## Rates and arithmetic

- [Cloud Run](https://cloud.google.com/run/pricing) charges $0.000018 per vCPU-second and $0.000002 per GiB-second for instance billing. With request billing the respective active rates are $0.000024 and $0.0000025 plus $0.40 per million requests. [Billing settings](https://docs.cloud.google.com/run/docs/configuring/billing-settings) determine which seconds count.
- [Cloud Build](https://cloud.google.com/build/pricing) uses 20 minutes on the e2-standard-2 default pool at $0.006 per minute in this budget. [Artifact Registry](https://cloud.google.com/artifact-registry/pricing) stores 1 GiB for 720 hours at $0.000136986 per GiB-hour.
- Each question adds 1 KiB of [application logs](https://cloud.google.com/products/observability/pricing) at $0.50 per GiB and 2 KiB of [North American outbound traffic](https://cloud.google.com/vpc/network-pricing) at $0.12 per GiB. The base budget is for the assistant only and excludes user trials, staff time, taxes and any external student system.
- Each total uses the unrounded charges. Divide by queries for the unit cost and multiply by 1,000 for the last unit comparison. In the 10x autoscaled case, 61,800 × ($0.000024 + $0.0000025) + $0.1640 + $0.507975 gives $2.31 after rounding.

The last row assumes no other workload has consumed the available free allowances. Instance billing covers 240,000 vCPU-seconds and 450,000 GiB-seconds. Request billing covers 180,000 vCPU-seconds, 360,000 GiB-seconds and two million requests. The other allowances cover 2,500 eligible build minutes, 0.5 GiB-month of storage, 50 GiB of logs and 1 GiB of outbound data. Each column uses its own alternative scenario.

[Google Cloud pricing calculator](https://cloud.google.com/products/calculator) · [Report, page 11](Enrollment-Report.pdf#page=11)
