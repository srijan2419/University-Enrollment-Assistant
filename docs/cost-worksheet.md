# Team cost worksheet | Phase 7

The professor assigns cost figures and analysis to the students. Enter the team’s rates, workloads, calculations and calculator exports here. Values must come from the same region, currency, SKU, billing mode and access date. Cloud Run’s request-based and instance-based price schedules differ.

1. Define a month and baseline request count. Record the traffic pattern, CPU, memory, concurrency, warm-minimum and maximum replicas. For 10×, multiply requests and explain whether peak shape and duration also change.
2. For the **fixed** comparison, choose the fixed replica count and price its running lifetime using the selected instance-based billing schedule. For **autoscaled**, select request-based or instance-based billing explicitly and estimate billable instance-seconds from actual demand, concurrency, startup, idle minimums and billing rounding. Requests may share instance time. Client p95 latency times monthly requests is not measured billable usage.
3. Apply the right compute, memory, request and other SKU rates. Record free-tier assumptions once for the billing account, retained image size, builds, network egress, logs and any minimum billable duration. Weights ship inside the image; a hosted model API was not called by the local build.
4. Enter each monthly total from your documented calculation. Divide monthly total by served queries for cost per query; multiply by 1,000 for cost per 1,000. State which billable costs are excluded and why. Retain the provider calculator URL or dated export.

| Input / result | Fixed 1× | Scale 1× | Fixed 10× | Scale 10× |
|---|---|---|---|---|
| Region, currency, capture date, provider SKU | | | | |
| Requests/month; peak RPS; peak duration | | | | |
| Instances, vCPU, GiB, billing mode | | | | |
| Billable active / idle instance-seconds | | | | |
| Compute plus memory | | | | |
| Request charges, registry, builds, network, logs | | | | |
| Credits/free tier and exclusions | | | | |
| Monthly total | | | | |
| Cost/query and cost/1,000 queries | | | | |
| Calculator export / team reviewer | | | | |

Provider pages checked 2026-12-10: [Cloud Run pricing](https://cloud.google.com/run/pricing), [billing settings](https://cloud.google.com/run/docs/configuring/billing-settings), [Artifact Registry pricing](https://cloud.google.com/artifact-registry/pricing), [Cloud Build pricing](https://cloud.google.com/build/pricing), [Pricing Calculator](https://cloud.google.com/products/calculator). Verify live rates in the chosen region on the day the team calculates.
