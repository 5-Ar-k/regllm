# Adoption checklist

One page, in order. Each step links to the detail. First read
[What regllm can and cannot do](../scope.md): it builds data and scores
answers. It does not train models or make them compliant.

| # | Step | Done when | Detail |
| --- | --- | --- | --- |
| 1 | **Try** it on a laptop: `make try` (or the four commands in `examples/try/README.md`) | `regllm eval` prints a score table. No credentials were used | [examples/try](../../examples/try/README.md) |
| 2 | **Read the limits** with your compliance lead | Everyone agrees what the score does and does not show | [scope.md](../scope.md) |
| 3 | **Review**: hand the security pack to your review board | Egress, data at rest, secrets, licences and grader limits are accepted | [security-review.md](security-review.md) |
| 4 | **Check content licences** for the sources you plan to use | Each source's position (ships text / fetch for the user / your files only) is recorded | [legal-positions.md](../legal-positions.md) |
| 5 | **Mirror** the source into internal git; build a wheelhouse or container image into your artifact store | `regllm --version` runs on a machine with no internet access | [install-offline.md](install-offline.md) |
| 6 | **Generate an SBOM** and file it with the review | `out/sbom.cdx.json` is in your inventory | [security-review.md](security-review.md#sbom) |
| 7 | **Pick a pilot**: one use case, a small set of provisions | The provision files are in a directory you control | [scope.md](../scope.md#before-a-pilot) |
| 8 | **Build and read** a sample of records yourself | `regllm validate` passes, and a person has read a sample | `regllm build`, `regllm validate`, `regllm stats` |
| 9 | **Pilot export** for your chosen service | The export directory and `provenance.jsonl` are stored with your project records | [integrations.md](../integrations.md) |
| 10 | **Choose the region** for training against your data-residency rules | The region and training type are signed off | [AWS](deploy-aws.md), [Azure](deploy-azure.md), [Google Cloud](deploy-gcp.md), [on-prem](deploy-on-prem.md) |
| 11 | **First training job** in your own tenant, with your own credentials | The job finishes; the tuned model is deployed in your account | The deploy page for your cloud |
| 12 | **Evaluate**: run the tuned model on the eval records; `regllm eval` | Scores per task are recorded next to the base model's scores | [integrations.md](../integrations.md#evaluate-after-training-any-platform) |
| 13 | **Add human review**: your compliance team writes its own test questions and reviews answers | The regllm score is one signal among several in the model's sign-off | [scope.md](../scope.md#what-it-cannot-do) |
