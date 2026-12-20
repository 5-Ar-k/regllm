# regllm

regllm turns regulation into training and test data for AI models. You give
it the text of the rules. It gives you files that fine-tuning services such as
Azure AI Foundry, Amazon Bedrock and Google Vertex AI accept, plus a scorer
that marks a model's answers the same way on every service.

## What it can and cannot do

It can:

- write question-and-answer records from the regulation text, with the same
  output every time for the same input;
- record where every piece of text came from, down to a hash of the source;
- write files for each major fine-tuning service and keep test data out of
  training data;
- score a model's answers per task with one simple, repeatable rule.

It cannot:

- train or host a model. Training runs on your chosen service, under your
  account;
- make a model compliant, or certify one. A high score shows the model cites
  and repeats the source well, not that it is right about the law;
- judge legal correctness. The scorer checks citations, key words and Yes/No
  verdicts;
- replace review by your compliance and legal teams.

Full list: [docs/scope.md](docs/scope.md).

## Try it in five minutes

You need [uv](https://docs.astral.sh/uv/). No cloud account or credentials.

```bash
make try
```

This builds records from the example regulations, exports them for Hugging
Face TRL and scores a set of sample answers. The steps are in
[examples/try/README.md](examples/try/README.md).

## For architects

If you are bringing regllm into a bank, insurer or asset manager, start here:

| Page | What it covers |
| --- | --- |
| [Overview](docs/architects/overview.md) | Where data goes, and exactly which code paths use the network |
| [Adoption checklist](docs/architects/checklist.md) | Try, review, mirror, pilot, train, evaluate |
| [Security review pack](docs/architects/security-review.md) | Egress, data at rest, secrets, licences, SBOM, grader limits |
| [Offline and mirrored install](docs/architects/install-offline.md) | Wheelhouse, internal package mirrors, proxies, git installs, container image |
| [AWS](docs/architects/deploy-aws.md), [Azure](docs/architects/deploy-azure.md), [Google Cloud](docs/architects/deploy-gcp.md), [On-prem](docs/architects/deploy-on-prem.md) | Pushing the exported files into your own tenant, and region choices |

regllm publishes no package or container image. You build it from source in
your own environment.

## More documentation

- [Training integrations](docs/integrations.md): every service, its status and the steps
- [Record schema](docs/schema.md)
- [Legal position by jurisdiction](docs/legal-positions.md)

## Licence

MIT. See [LICENSE](LICENSE).
