# Artifact Appendix

Paper title: **MaskSQL: Safeguarding Privacy for LLM-Based Text-to-SQL**

Requested Badge (s):

- [x] **Available**
- [x] **Functional**
- [ ] **Reproduced**

## Description

1. Paper: Sepideh Abedini, Masoumeh Shafieinejad, David B. Emerson, Jesse C. Cresswell, Shubhankar Mohapatra, and Xi He
   (2027). MaskSQL: Safeguarding Privacy for LLM-Based Text-to-SQL. *Proceedings on Privacy Enhancing Technologies*.
2. Artifact: The artifact is the full implementation of MaskSQL, a privacy layer Text-to-SQL pipeline. MaskSQL uses
   LLM to generate SQL from sanitized schemas and questions. The implementation contains the full MaskSQL pipeline
   (schema filtering with RESDSQL, schema linking, schema padding, sanitization, LLM SQL generation, desanitization, and
   local SQL reconstruction), the four sanitization mechanisms (Abstraction, Hashing, FPE, and TEM), the direct SLM and
   direct LLM baselines, and the four privacy attacks (SIA, TRA, DIA, SRA) together with the utility and privacy metrics
   (EA, TU, MR). A command-line tool, `msql`, is provided to run the pipeline for a configuration and reproduces the
   paper's main evaluation tables and figures (Tables 2, 3, 4 and Figure 3).

### Security/Privacy Issues and Ethical Concerns

The artifact does not disable any security mechanism and does not run malicious code. Benchmarking datasets constructed
from public Spider and BIRD benchmarks and includes no personal data. The artifact sends prompts to OpenRouter (a remote
LLM API)
through a local LiteLLM proxy. The LiteLLM proxy listens on port 4000 and accepts
requests that carry the `LITELLM_MASTER_KEY` set in `.env`. If the machine is reachable from
other hosts, change this key so that others cannot use your OpenRouter credits.

## Basic Requirements

### Hardware Requirements

1. Can run on a laptop (No special hardware requirements).
2. At least 8 GB of RAM available to Docker. We tested the artifact on a MacBook with an Apple M-series CPU (8 cores, 16
   GB RAM) using Docker Desktop with 12 GB of memory.

### Software Requirements

1. **OS:** Any OS that runs Docker. Tested on macOS 15 (arm64)
2. **OS Packages:** `git`.
3. **Artifact packaging:** Docker 24.0+ with Docker Compose v2.
4. **Programming Language:** Python 3.12 (inside the Docker image).
5. **Dependencies:** Managed with `uv` (`pyproject.toml` and `uv.lock`). Key packages include `openai`, `pandas`,
   `sqlglot`, `torch`, `sentence-transformers`.
6. **Machine Learning Models:**
    - The fine-tuned RESDSQL schema item classifier (RoBERTa), downloaded from Hugging Face by `msql download`.
    - `mistralai/ministral-8b-2512` as the SLM and `openai/gpt-4.1-mini` as the untrusted LLM and the attacker, both
      through OpenRouter.
7. **Datasets:** DS1 and DS2 (500 questions each, built from Spider and BIRD) and the SQLite databases. All are
   downloaded from Hugging Face by `msql download`.

### Estimated Time and Storage Consumption

- **Time:** ~10 human-minutes for setup. Building the image and downloading the data takes about 10-20 compute-minutes,
  depending on network speed. The experiments below take about 1.5 compute-hours. A full run of all tables and figures
  takes ~6–9 compute-hours.
- **Storage:** About 8 GB: 2 GB of SQLite databases, 1.4 GB for the RESDSQL model, 1.9 GB for the `msql` image, and 2.5
  GB for the LiteLLM image.
- **Cost:** About US$5 in OpenRouter credits for the experiments below, and ~US$110 for a full run.

## Environment

### Accessibility

The artifact can be accessed via the persistent GitHub repository at:
https://github.com/sepideh-abedini/masksql-conference

The datasets and the RESDSQL model are hosted on Hugging Face at `sepideh-abedini/masksql-bench` and
`sepideh-abedini/resd-classifier`.

### Set Up the Environment

Clone the repository, create `.env`, and set `OPENROUTER_API_KEY` in it to your OpenRouter key:

```bash
git clone https://github.com/sepideh-abedini/masksql-conference masksql
cd masksql
cp .env.example .env
```

Build the image and download the datasets and the RESDSQL model:

```bash
docker compose build
docker compose run --rm msql download
```

### Testing the Environment

Run the smoke test. It checks Redis, the dataset files, the databases, the RESDSQL model, and one call to each language
model:

```bash
docker compose run --rm msql smoke -c configs/masksql.yaml
```

**Expected output:** a "Smoke test" table where every check is `PASS`.

Then run MaskSQL on a single question:

```bash
echo '{"question": "How many dogs are there?", "db_id": "dog_kennels"}' | docker compose run --rm -T msql one -c configs/masksql.yaml
```

**Expected output:** a table showing input data along with the generated SQL (`SELECT COUNT(*) FROM dogs;`), its result (`15`), and the
privacy attack scores and token usage for this question.

> Each run is configured through the `.yaml` config files passed to the cli.

#### Running MaskSQL pipeline

The following command runs the full MaskSQL pipeline which includes SQL generation and privacy attacks.
Dataset, language models, and other parameters are set in the config file.

```bash
docker compose run --rm msql run -c configs/masksql.yaml -l 10
```

> `-l` option sets the number of questions to run. Each of DS1/DS2 datasets contains 500 datapoints, but using `-l` is useful for
> performing quick runs of the full experiment.

## Artifact Evaluation

### Main Results and Claims

#### Main Result 1: MaskSQL outperforms SLM baselines

Our paper claims that MaskSQL outperforms SLM-based baselines and narrows the gap with LLM-based baselines.
We use Execution Accuracy (EA) to compare these different approaches, and results are reported in Section 7.2, Table 2.
We also show that MaskSQL gain is higher for more complex queries (Section 7.2, Figure 3).
These results are supported by [Experiment 1](#experiment-1-table-2-and-figure-3-on-ds2).

#### Main Result 2: MaskSQL preserves privacy

In the paper we claim that while MaskSQL leverages LLMs for SQL generation, it effectively preserves privacy by
sanitizing database and schema information. 
We report the privacy scores of MaskSQL measured with different metrics in Section 7.2, Table 3 and Section 7.3, Table 4.
These results are supported by [Experiment 2](#experiment-2-table-3-on-ds2) and [Experiment 3](#experiment-3-table-4).

#### Main Result 3: MaskSQL can work with different sanitization mechanisms

By default MaskSQL uses the Abstraction sanitization mechanism. 
We also implement and evaluate three other sanitization mechanisms: Hashing, FPE, and mLDP. We then report the 
EA and privacy scores of MaskSQL using each of these mechanisms in Section 7.3, Table 4. The results show that MaskSQL
continues to maintain its gain over SLM-based baselines when different sanitization mechanisms are used.
However, each mechanism tradeoff between utility and privacy: substitution-based methods (FPE and mLDP) improve privacy at the cost of utility.
These results are supported by [Experiment 3](#experiment-3-table-4).

### Experiments

The artifact CLI, that allows running experiments and producing the tables and figures used in the paper.

Using `evals` subcommand, each table or figure can be reproduced.
```shell
docker compose run --rm msql evals table t2 
```
This command runs the required evaluations for Table 2 and saves the result as a csv file in `./tmp/evals`.

For each table or figure, the configuration file resides in `configs/eval/`.

> [!WARNING]
> A full run to reproduce all tables and figures takes ~6–9 compute-hours and costs ~US$110.
> Therefore, in the following, we only use the full dataset for one of the main claims, and for the rest we use
> limited experiments. **These limited experiments use the same code as the full runs and differ only in parameters:
> the values in the config files and the `-l` CLI option.** The commands for the full runs are given
> in [Full Run](#full-run).

#### Experiment 1: Table 2 and Figure 3 on DS2

- Time: 1 human-minute + ~20 compute-minutes.
- Cost: ~US$2.

This experiment supports [Main Result 1](#main-result-1-masksql-outperforms-slm-baselines). It runs the direct SLM,
MaskSQL, and direct LLM methods once on all 500 questions of DS2 (`configs/eval/tables/t2-ministral-gpt.yaml`):

```bash
docker compose run --rm msql evals table t2-ministral-gpt
```

**Expected Result:** A table with EA and remote token usage (TU, in thousands) for MaskSQL, direct SLM and direct LLM.
It is a subset of Table 2: two models, one dataset (DS2), and one run. The absolute values differ from the paper
because the artifact uses other models (see [Limitations](#limitations)), but the trend is the same: MaskSQL has higher
EA than Direct SLM and closes the gap with Direct LLM.

The same runs produce Figure 3. `f3b` and `f3c` read the runs above and make no new LLM calls; `f3a` only counts the
query categories of DS1 and DS2 and makes no LLM calls:

```bash
docker compose run --rm msql evals fig f3a
docker compose run --rm msql evals fig f3b
docker compose run --rm msql evals fig f3c
```

**Expected Result:** `tmp/evals/f3a.png` is identical to Figure 3a of the paper: the 350 BIRD questions have a larger
share of complex queries (Cat4–Cat6) than the 150 Spider questions. `f3b.png` shows EA per benchmark and method, and
`f3c.png` shows EA per query category and method, for DS2 only. The gap between MaskSQL and Direct SLM is small on
Spider and on simple categories, and larger on BIRD and on complex categories.

#### Experiment 2: Table 3 on DS2

- Time: 1 human-minute + ~30 compute-minutes.
- Cost: ~US$2.

This experiment supports [Main Result 2](#main-result-2-masksql-preserves-privacy). It runs MaskSQL with predicted and
with ground-truth schema links on the first 100 questions of DS2, and runs the SIA attack with a pool of 50 candidate
schemas (`configs/eval/tables/t3-ds2.yaml`):

```bash
docker compose run --rm msql evals table t3-ds2 -l 100
```

**Expected Result:** The DS2 50 column of Table 3. The advantage over random guessing (Adv.) is close to 0. 

#### Experiment 3: Table 4

- Time: 1 human-minute + ~25 compute-minutes.
- Cost: ~US$1.5.

This experiment supports [Main Result 2](#main-result-2-masksql-preserves-privacy)
and [Main Result 3](#main-result-3-masksql-can-work-with-different-sanitization-mechanisms). It runs MaskSQL with the
four sanitization mechanisms, with predicted (`t4`) and ground-truth (`t4-gold`) schema links. Both tables use the same
runs. The runs are limited to the first 10 questions of each dataset, only to show how the full table is run:

```bash
docker compose run --rm msql evals table t4 -l 10
docker compose run --rm msql evals table t4-gold -l 10
```

**Expected Result:** Two tables in the format of Table 4. With 10 questions, one question changes a score by 10
percentage points, so the values are not comparable to the paper.

#### Full Run

`t2.yaml` is `t2-ministral-gpt.yaml` with `data/ds1` added to the `ds` grid, and `t3.yaml` is `t3-ds2.yaml` with
`data/ds1` added to the `ds` grid and pools of 100 and 200 added to `variants`. The full tables are produced without `-l`:

```bash
docker compose run --rm msql evals table t2
docker compose run --rm msql evals table t3
docker compose run --rm msql evals table t4
docker compose run --rm msql evals table t4-gold
```

For the full Figure 3, add `data/ds1` to the `ds` grid of `t2-ministral-gpt.yaml` and run:

```bash
docker compose run --rm msql evals fig f3b
docker compose run --rm msql evals fig f3c
```

## Limitations

**Scaled-down experiments.** Experiments 1 and 2 use only DS2 and one model pair, and Experiment 3 uses 10 questions.

**Single run.** The paper averages Tables 2 and 3 over five runs; each command above runs once. LLM outputs vary between
runs even at temperature 0, so the numbers differ slightly from run to run.

**Models.** The paper uses Qwen2.5-7B-Instruct, served locally with vLLM, as the SLM, and a Qwen2.5-7B-Instruct model
fine-tuned on 1,916 examples for schema linking. Running these models needs a GPU, so the artifact uses
`mistralai/ministral-8b-2512` through OpenRouter for every SLM step instead. This changes the absolute EA and MR values.
The other baselines of Table 2 (MSc-SQL, OmniSQL, DAIL-SQL, DIN-SQL, and other model pairs) are not included.

## Notes on Reusability

All experiments are YAML configurations. A configuration has `static` values, a list of `variants` (for example,
different pipelines), and a `grid` of values whose combinations are all run, so new experiments (other mechanisms, pool
sizes, datasets, or models) need no code changes. Any model supported by LiteLLM can be used by editing
`configs/litellm/config.yaml` and the `models` section of a configuration; in particular, the SLM steps can be pointed
to a local vLLM or Ollama server to keep them inside the trusted environment. New pipeline stages, metrics, tables, and
figures are small Python classes in `src/pipeline/pipes/`, `src/scores/`, and `src/evaluations/`. The `one` command runs
MaskSQL on any question over any of the included databases.
