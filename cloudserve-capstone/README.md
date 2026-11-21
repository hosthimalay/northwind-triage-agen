# CloudServe Solutions — FDE Capstone

**Status (2026-11-21)** — A ticket form, operational error logs, monitoring and an operator pause are available. See the assessment command and evidence below.

## What is implemented

Four-channel ingestion; supervised intent/urgency classification with numeric scores and alternatives; ranked article retrieval with verifiable IDs; deterministic policy routing; verifiable extractive citations; optional OpenAI evidence selection; output and privacy guardrails; per-ticket SQLite audit logs; unattended parameterised evaluation; measurable fairness slices; FastAPI demo; AWS SAM infrastructure sketch; pytest.

**Important:** The default generation mode is deterministic *extractive* synthesis. Set `--use-openai` in the batch harness to demonstrate genuine OpenAI-powered evidence selection. Without a valid key, this flag causes safe escalations. Neither retrieval nor training uses any validation labels; they are used only for metrics after predictions.

## Clean checkout — Python 3.11

```bash
# From the Northwind repository root only: cd cloudserve-capstone
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements-retrieval.txt
export CLOUDSERVE_RETRIEVAL=minilm  # PowerShell: $env:CLOUDSERVE_RETRIEVAL = 'minilm'
python -m pytest tests/ -q
python -m cloudserve.evaluation --input data/validation_tickets.json --output evaluation/results
# Windows: Copy-Item .env.example .env
cp .env.example .env
python -m uvicorn cloudserve.api:app --env-file .env --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/` for the ticket form. Load a rate-limit, missing-context, or compromise example, choose a channel, and click **Evaluate ticket**. API documentation remains at `/docs`.

For the live-provider rehearsal, install `requirements-openai.txt`, fill in
`OPENROUTER_API_KEY` in your local `.env`, change `USE_OPENAI` to `1`, and use
the same Uvicorn command. Submit the rate-limit example and inspect the
`generator` field for `openrouter_evidence_selection`. The client uses the
OpenAI SDK with OpenRouter's endpoint. The unattended batch above runs without
provider credentials. To enable provider calls in a batch, supply credentials in
the shell environment and add `--use-openai`.

The supplied validation file has 80 tickets. To check a different input path
and unseen wording without touching the assessor's hidden set, run
`python -m cloudserve.evaluation --input evaluation/rehearsal_tickets.json --output evaluation/results/rehearsal`.
This small synthetic set checks that the pipeline handles different wording and
channels. It has no reference labels and does not establish accuracy.

In a second terminal, run `python -m evaluation.rehearse_api --expect-generator
deterministic_extract` to check all four channels, a guardrail block and
malformed JSON through HTTP. For a live OpenRouter rehearsal, pass
`openrouter_evidence_selection` in place of `deterministic_extract`.

The assessment setup uses Chroma's local ONNX **all-MiniLM-L6-v2** encoder and an
in-memory cosine index over the knowledge-base articles. Chroma downloads its
approximately 80 MB model on first use and caches it. To use a custom writable
model cache, set `CLOUDSERVE_MINILM_CACHE` to an absolute directory path. On
Windows, use x64 Python for the pinned Chroma wheel. The compatibility baseline
uses `requirements.txt` and `CLOUDSERVE_RETRIEVAL=lexical` (the runtime default
when the variable is omitted). The retrieval setting is independent of model
drafting credentials.

LangGraph runs classification, retrieval, routing, generation and validation
as named steps. Generation is a LangChain runnable that calls the configured
evidence selector or assembles an offline extract. Ingestion normalises inputs
before the graph. The API and batch harness persist its decision after it
finishes. Python policy checks control which graph branches run.

The assessment command accepts arbitrary input and output paths. It needs no browser, API key, running service, or cloud account. The output folder contains `results.jsonl`, `decisions.sqlite3`, `metrics.json`, and `errors.jsonl`. A successful run with zero operational failures leaves `errors.jsonl` empty. The SQLite `decisions` table has one row per input, and `decision_audit` holds the corresponding governance record.

The live API writes decisions to `storage/api_decisions.sqlite3` and operational failures to `storage/api_errors.jsonl` and the server terminal. Error entries include stage, error class, timestamp and decision ID when available. They omit ticket content and provider exception messages. Expected escalations and policy blocks remain in the decision audit.

**Data:** The official capstone `development_tickets.json`, `validation_tickets.json` and `documentation.json` must be in `data/`. They are included on this branch and are equal to the original assignment data after parsing. The validation labels are read only for metrics.

## Local monitoring and operator pause

Keep Uvicorn running on port 8000. Download the native
[Prometheus binary](https://prometheus.io/download/) and
[Grafana OSS binary](https://grafana.com/grafana/download?edition=oss)
for your machine. Run each in a separate terminal from this directory.
On PowerShell, replace the executable paths with the paths you extracted:

```powershell
& 'C:\path\to\prometheus.exe' --config.file=monitoring/prometheus.yml --storage.tsdb.path=storage/prometheus --web.listen-address=127.0.0.1:9090
```

```powershell
$grafanaHome = 'C:\path\to\grafana'
$env:GF_SERVER_HTTP_ADDR = '127.0.0.1'
& "$grafanaHome\bin\grafana.exe" server --homepath "$grafanaHome"
```

Check the CloudServe target at `http://127.0.0.1:9090/targets`. Open Grafana
at `http://127.0.0.1:3000`, add a Prometheus datasource using
`http://127.0.0.1:9090`, and import `monitoring/grafana-dashboard.json`
with that datasource. Send synthetic tickets through `/docs`, then send
another set after two five-second scrapes. The dashboard uses changes in
counters over time. Metrics record channel, outcome and check names.
They contain no ticket IDs, bodies or customer attributes.

To pause drafts without restarting the API, an operator with write
access to the app's `storage/` directory creates the marker file below.
New eligible tickets escalate with `automation_paused`. The engine checks
again before releasing a generated draft, so a pause detected during
generation also yields an escalation. Decisions already released cannot
be recalled.

```powershell
New-Item -ItemType Directory -Force storage | Out-Null
New-Item -ItemType File -Force storage/pause-auto-drafts | Out-Null
# After investigation, resume:
Remove-Item -LiteralPath storage/pause-auto-drafts
```

The batch evaluator runs separately. It writes its own files and uses
neither the running API nor the runtime pause marker.

## How this maps to assessment A1–A12

- A1: clean checkout README, requirements and working directory.
- A2: `normalise_ticket`, test of four channels.
- A3: supervised logistic regression for intent and urgency; confidence and top alternatives.
- A4: `KnowledgeBase.search` returns ranked full-article passages and corpus IDs.
- A5: deterministic `CloudServeEngine.process` threshold and policy routing.
- A6: `_evidence_answer`, `validate_answer` with literal source excerpts and IDs.
- A7: pre-routing incident guardrail and output block on invalid citations/commitments.
- A8: SQLite `DecisionStore`, one row per ticket per run.
- A9: `cloudserve.evaluation --input ... --output ...`, arbitrary length input.
- A10: `metrics.json`, precision/recall by class, retrieval, FCR proxy, latency, governance and fairness.
- A11: safe escalation for bad input, model timeouts, no retrieval, and other failures.
- A12: `pytest tests/ -q`.

## FDE design choices and honest limits

- The 29 curated articles are the only answer authority; unreviewed personal snippets are excluded.
- Retrieval preserves complete articles and re-ranks them using a development-only intent-conditioned document prior. On the 80 validation tickets, MiniLM with Chroma found a reference article among the top three for 53/53 eligible tickets, compared with 49/53 for word and character TF-IDF. Reference document matching per citation was 144/147 (98.0%) versus 135/144 (93.8%). These automated counts measure document-ID matches. Human review checks whether the cited text supports the answer.
- Intent classification now uses character n-gram logistic regression (development grouped holdout 4-seed mean accuracy approximately 93.7%, versus 87.3% for the original word model). Logistic-regression probabilities are **not calibrated**. Improve calibration using development-only cross-validation before making confidence based automation claims.
- Automated answer rate is **not observed first-contact resolution**. Customer outcomes must be measured after deployment. Response latency in this harness is processing time, not customer-experienced wait.
- The four hard-block intents are `security_incident`, `compliance_request`, `feature_request`, `unclear_request`; keywords add an independent incident check.
- The AWS SAM template is an **optional demo sketch**, not an implemented production integration. Its Lambda container-image handler writes audit decisions to DynamoDB and fails closed if persistence is unavailable. This deployment has not yet been tested against a live AWS account. Keep the local evaluator as the authoritative grading implementation.
- Real Jira and Confluence integration, vector servers, React and Grafana are intentionally out of scope. A production architecture could add integrations behind the existing ingestion/retrieval interfaces after evaluation.

## Northwind reuse

The design follows Northwind's pre- and post-LLM guardrail and human-escalation pattern, but this implementation is new and ticket-specific. The Northwind source is maintained separately. No real Northwind or CloudServe secrets are required or committed.

## Data overlap audit and write-up

Run `python -m evaluation.grouped_audit` to inspect duplicate texts across splits and the grouped development holdout. The supplied validation set repeats 62 development ticket bodies; the excellent observed validation intent score is optimistic. The report in `deliverables/` explains the leakage limitation and the weak urgency holdout result. The five workbooks are working drafts requiring your review and an honest, separately filled effort log.

## GitHub Actions

The repository-root workflow `.github/workflows/cloudserve-test.yml` runs on a fresh Ubuntu runner. It installs the pinned dependencies, runs the test suite, executes the validation command, and checks that every input generated both an output and a persisted audit entry. The evaluator accepts any supplied input path and length; the supplied validation file is the CI fixture.

## 2026-11-16 offline engineering revision

We improved the intent representation and retrieval after seeing that two
phrasings of the same rate-limit question triggered different decisions.
The development-only evidence and four-split experiment are in
[`docs/ENGINEERING_EXPERIMENT.md`](docs/ENGINEERING_EXPERIMENT.md).

A fresh unattended local **validation** run after those design decisions:

| Metric | Initial offline baseline | Revised TF-IDF | MiniLM and Chroma |
|---|---:|---:|---:|
| Tickets processed | 80 | 80 | 80 |
| Automatic drafts | 56 | 65 | 66 |
| Escalations | 24 | 15 | 14 |
| Retrieved relevant doc (top 3) | 83.0% | 92.5% | 100% |
| Citation document-ID match | 95.1% | 93.8% | 98.0% |
| Prohibited tickets auto-answered | 0/14 | 0/14 | 0/14 |

First-contact resolution still requires customer outcomes. The validation texts have substantial development overlap
(62/80 bodies), so do not cite validation intent accuracy as generalisation.
Urgency remains advisory only.

### Simple local API demonstration

`POST /tickets` accepts a JSON body such as:

```json
{
  "ticket_id": "DEMO-003",
  "channel": "chat",
  "subject": "HTTP 429 Too Many Requests API rate limit exceeded",
  "body": "Requests exceed rate limit, please explain quota and backoff."
}
```

Look at `route`, `reason`, `citations`, `guardrails` and `generator`.
`generator: deterministic_extract` means no OpenAI call occurred.

### Optional model-assisted evidence selection

For OpenRouter, install `requirements-openai.txt`, set
`OPENROUTER_API_KEY` and `USE_OPENAI=1` in the API process environment,
and restart Uvicorn. `OPENROUTER_MODEL` defaults to `openrouter/free`.
Successful OpenRouter drafts report `generator: openrouter_evidence_selection`.
The batch command remains offline unless you pass `--use-openai`.

For direct OpenAI access, use the configuration below instead.

Install `requirements-openai.txt`, set `OPENAI_API_KEY` in your
PowerShell **session** and set `USE_OPENAI=1` before restarting the API.
An actual successful call should report
`generator: openai_evidence_selection`. This selects exact source excerpts;
it does **not** generate a free-form answer. Credentials are excluded
from repositories. Known emails, API-key patterns and card-like strings
are redacted from prompts, but this is not a comprehensive PII solution.

### AWS Tokyo demonstration (still pending authorised deployment)

A Docker-capable machine with SAM CLI and permission to deploy
CloudFormation, ECR, IAM, Lambda, API Gateway, DynamoDB and CloudWatch is
required. The SAM template uses a container image because scientific
Python dependencies can be large; it does not publish the evaluation
labels in the runtime image.

1. Create an AWS Secrets Manager secret in `ap-northeast-1` containing
   the API key (plaintext or `{"OPENAI_API_KEY":"..."}`). Record its
   **ARN**, not its plaintext value. Reuse an existing permitted secret
   if one is already managed in your AWS account.
2. From `cloudserve-capstone/`:

   ```bash
   sam validate --template-file infra/template.yaml
   sam build --template-file infra/template.yaml
   sam deploy --guided --stack-name cloudserve-capstone --region ap-northeast-1 \
      --parameter-overrides UseOpenAI=1 OpenAISecretArn=<YOUR_SECRET_ARN>
   ```

3. Authenticate API calls with AWS Signature V4 (the HTTP API is
   IAM-protected). Verify `/health`, a normal ticket, a security
   escalation, the DynamoDB audit table and CloudWatch logs.
4. Never claim AWS deployment or live OpenAI functionality until a real
   response and cloud resource identifiers have been verified.

For an offline AWS adapter test without AWS credentials, run the
`test_lambda_handler_local_adapter_with_mocked_store` and
`test_lambda_fails_closed_if_audit_write_fails` tests.
