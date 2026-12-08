# Artifact Appendix

Paper title: **MaskSQL: Safeguarding Privacy for LLM-Based Text-to-SQL**

Requested Badge (s):

- [x] **Available**
- [x] **Functional**
- [ ] **Reproduced**

## Description

1. Paper: Sepideh Abedini, Masoumeh Shafieinejad, David B. Emerson, Jesse C. Cresswell, Shubhankar Mohapatra, and Xi He
   (2027). MaskSQL: Safeguarding Privacy for LLM-Based Text-to-SQL. *Proceedings on Privacy Enhancing Technologies*.
2. Artifact: This artifact includes the full implementation of MaskSQL, a privacy-preserving Text-to-SQL pipeline.
   The implementation contains the complete set of MaskSQL pipeline stages (schema filtering with RESDSQL, schema
   linking, schema padding, sanitization, LLM SQL generation, desanitization, and local SQL reconstruction), the four
   sanitization mechanisms (Abstraction, Hashing, FPE, and TEM), pipelines for direct SLM and direct LLM baselines,
   the four privacy attacks (SIA, TRA, DIA, SRA), and utility and privacy metrics (EA, TU, MR). A command-line tool,
   `msql`, is provided to run the pipeline for a given configuration and reproduces the paper's main evaluation tables
   and figures (Tables 2, 3, 4, and Figure 3).

### Security/Privacy Issues and Ethical Concerns

None.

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
5. **Dependencies:** Managed with `uv` and specified in `pyproject.toml`.
6. **Machine Learning Models:** In addition to the LLMs used through API calls, the following models are downloaded
   (using `msql download`) and used locally:
    - The fine-tuned RESDSQL schema item classifier (RoBERTa).
    - `sentence-transformers/all-mpnet-base-v2` to compute the word embeddings of the mLDP mechanism.
7. **Datasets:** DS1 and DS2 (500 questions each, built from Spider and BIRD) and their SQLite databases. All are
   downloaded from Hugging Face by `msql download`.

### Estimated Time and Storage Consumption

- **Time:** ~10 human-minutes for setup. Building the image and downloading the data takes about 10-20 compute-minutes,
  depending on network speed. The experiments below take about 1.5 compute-hours.
- **Storage:** About 8 GB: 2 GB of SQLite databases, 1.4 GB for the RESDSQL model, 1.9 GB for the `msql` image, and 2.5
  GB for the LiteLLM image.
- **Cost:** About US$5 in OpenRouter credits for the experiments below.

## Environment

### Accessibility

The artifact can be accessed via the persistent GitHub repository at:
https://github.com/sepideh-abedini/masksql-conference

### Set Up the Environment

Clone the repository, create `.env`, and set `OPENROUTER_API_KEY` in it to your OpenRouter key:

```bash
git clone https://github.com/sepideh-abedini/masksql-conference masksql
cd masksql
cp .env.example .env
```

Build the image and download the required assets:

```bash
docker compose build
docker compose run --rm msql download
```

The build takes ~10 compute-minutes.

### Testing the Environment

Run the smoke test. For a given config, it checks Redis, the dataset files, the databases, the RESDSQL model, and one
call to each language
model:

```bash
docker compose run --rm msql smoke -c configs/masksql.yaml
```

**Expected output:** every check should `PASS`.

Then run MaskSQL on a single question:

```bash
echo '{"question": "How many dogs are there?", "db_id": "dog_kennels"}' | docker compose run --rm -T msql one -c configs/masksql.yaml
```

**Expected output:** a table showing input data along with the generated SQL (`SELECT COUNT(*) FROM dogs;`), its result
(`15`), and the privacy attack scores for this question.

#### Running experiments

Each experiment is defined using a config file.
The config file specifies pipeline, dataset, language models, and other experiment parameters.

```bash
docker compose run --rm msql run -c configs/masksql.yaml -l 10
```

> [!TIP]
> The `-l N` option runs only the first `N` questions of the dataset.
> DS1 and DS2 each have 500 questions, so a small `N` gives a quick test of the whole pipeline.

## Artifact Evaluation

### Main Results and Claims

#### Main Result 1: MaskSQL outperforms SLM baselines

Small language models (SLMs) might handle translation of simple SQL queries, but struggle with complex ones.
MaskSQL leverages LLMs while preserving privacy, so it outperforms SLM baselines and narrows the gap with LLM baselines.
We measure this using Execution Accuracy (EA) in Section 7.2, Table 2.
Additionally, Figure 3 shows that the MaskSQL gain over the SLM baselines grows with query complexity.
These results are supported by [Experiment 1](#experiment-1-table-2-and-figure-3-on-ds2).

#### Main Result 2: MaskSQL preserves privacy

To preserve privacy, MaskSQL sends sanitized questions and schemas to remote LLMs.
The primary goal of privacy preservation is to protect the database and its schema from being exposed to an untrusted
party.

We evaluate MaskSQL's privacy protection using different empirical metrics.
Each metric is defined as an attack by an LLM as the adversary who receives the sanitized schema and question.
We then measure the success rate of the attacker.

In Schema Identification Accuracy (SIA), the attacker should guess the original schema from a pool of candidate schemas.
In Token Reconstruction Accuracy (TRA) and Schema Reconstruction Accuracy (SRA), the attacker recovers the original value of each sanitized string in the question
and schema, respectively.
In Domain Inference Accuracy (DIA), the attacker should guess the application domain of a database (e.g., medical) from a pool of 20 domains.

Additionally, we report Masking Recall (MR), the fraction of sensitive spans in the question that are sanitized by MaskSQL.

The SIA results are reported in Section 7.2, Table, and other metrics in Section 7.3, Table 4.

We also perform three other different attacks on the sanitized schema and question and
report their scores in Table 4.

Using Abstraction sanitization, SIA on DS2 stays close to random guessing, MR is high, and TRA, DIA, and SRA are low.

These results are supported by [Experiment 2](#experiment-2-table-3-on-ds2) and [Experiment 3](#experiment-3-table-4).

#### Main Result 3: MaskSQL can work with different sanitization mechanisms

By default, MaskSQL uses Abstraction sanitization, which replaces spans with symbols such as T1, C1, and V1.
To show that the MaskSQL pipeline also works with other sanitization mechanisms,
we implement and three other mechanisms: Hashing, FPE, and TEM (mLDP-based).
We report the EA and privacy scores of the pipeline with each of these mechanisms in Section 7.3, Table 4.
The results show that MaskSQL outperforms SLM baselines in EA with all four mechanisms.
Each mechanism offers a different tradeoff between utility and privacy. For instance, substitution-based methods (FPE
and mLDP) give
higher privacy at the cost of utility.
These results are supported by [Experiment 3](#experiment-3-table-4).

### Experiments

The main results of the paper are reported in tables 2-5 and figure 3.
For each of these tables and figures, we wrote a config file to define the experiments required to reproduce the results
(residing in `configs/eval/`) and scripts to save them as csv tables or png plots.

The `evals` subcommand of the CLI, runs the experiments saves the csv tables and png plots.

```shell
docker compose run --rm msql evals table t2 
```

All outputs are saved in `.cache/tmp/evals`.

> [!IMPORTANT]
> A full run to reproduce all tables and figures takes ~6–9 compute-hours and costs ~US$110.
> Therefore, in the following, we only use the full dataset for one of the main claims, and for the rest we use
> limited experiments. **However, these limited experiments differ only in parameters, and the same scripts and commands
> are used for the full runs. For demonstration purpose, the commands to run the full experiments are given
in [Full Run](#full-run).

#### Experiment 1: Table 2 and Figure 3 on DS2

- Time: 1 human-minute + ~20 compute-minutes.
- Cost: ~US$2.

```bash
docker compose run --rm msql evals table t2-ministral-gpt
docker compose run --rm msql evals fig f3a
docker compose run --rm msql evals fig f3b
docker compose run --rm msql evals fig f3c
```

This experiment supports [Main Result 1](#main-result-1-masksql-outperforms-slm-baselines).
The first command runs MaskSQL pipeline and the Direct SLM and Direct LLM baselines once on DS2 dataset using the config
`configs/eval/tables/t2-ministral-gpt.yaml`.
The subsequent commands export figures figures 3a-3c.

**Output:** the table `table-t2-ministral-gpt.csv` and the figures `fig-f3a.png`, `fig-f3b.png`, and `fig-f3c.png`
in the output dir `.cache/tmp/evals`.

The table is a subset of Table 2 in the paper: two models, one dataset (DS2), and one run.
Its values differ from the paper because of different models are used (see [Limitations](#limitations)), but the trend
is the same: MaskSQL has higher EA than Direct SLM and closes the gap with Direct LLM.

Figure `f3a` shows the share of simple (Cat1-Cat3) and complex (Cat4-Cat6) queries in DS1 and DS2.

Figure `f3b` shows the EA of each method on the Spider and BIRD queries of DS2. It shows the larger gap between MaskSQL
and SLM
on BIRD queries compared to Spider, because BIRD queries are more complex.

Figure `f3c` shows the EA of each method for each query complexity category. It shows the MaskSQL gap is larger for more
complex queries
than for simple queries.

Figure `f3a` is identical to the Figure 3a of the paper.
Figures `f3b` and `f3c` differ from the paper's Figure 3b and Figure 3c, but the trend is the same: the gap between
MaskSQL and Direct SLM is small on Spider and on simple categories, and larger on BIRD and on complex
categories.

#### Experiment 2: Table 3 on DS2

- Time: 1 human-minute + ~30 compute-minutes.
- Cost: ~US$2.

```bash
docker compose run --rm msql evals table t3-ds2 -l 100
```

This experiment supports [Main Result 2](#main-result-2-masksql-preserves-privacy).
The command runs MaskSQL pipeline on the first 100 questions of DS2 dataset using the config
`configs/eval/tables/t3-ds2.yaml`, once with predicted schema links and once with ground-truth schema links.
For each question, it runs the schema inference attack (SIA) with a pool of 50 candidate schemas.

**Output:** the table `table-t3-ds2.csv` in the output dir `.cache/tmp/evals`.

The table is the DS2 50 column of Table 3 in the paper: the SIA success rate and the advantage over random guessing
(Adv.), for MaskSQL and for ground-truth schema links (GT Links).
Its values differ from the paper because different models are used and only 100 questions are run
(see [Limitations](#limitations)), but the trend is the same: Adv. is close to 0, so the attacker does little better
than random guessing.

#### Experiment 3: Table 4

- Time: 1 human-minute + ~25 compute-minutes.
- Cost: ~US$1.5.

```bash
docker compose run --rm msql evals table t4 -l 10
```

This experiment supports [Main Result 2](#main-result-2-masksql-preserves-privacy)
and [Main Result 3](#main-result-3-masksql-can-work-with-different-sanitization-mechanisms).
It runs MaskSQL pipeline with the four sanitization mechanisms (Abstraction, Hashing, FPE, and mLDP) on
the first 10 questions of DS1 and DS2 datasets using the config `configs/eval/tables/t4.yaml`, once with predicted
schema links and once with ground-truth schema links.

**Output:** the table `table-t4.csv` in the output dir `.cache/tmp/evals`.

It shows EA, SIA50 on DS2 and DS1, MR, TRA, DIA, and SRA of each mechanism with predicted schema links, and the same
scores with ground-truth schema links in the columns ending with `GT`.

The table has the same format as Table 4 in the paper.
With only 10 questions, one question changes a score by 10 percentage points, so the values are not comparable to
the paper. The purpose of this experiment is to show how the full Table 4 is produced (see [Full Run](#full-run)).

#### Full Run

`t2.yaml` is `t2-ministral-gpt.yaml` with `data/ds1` added to the `ds` grid, and `t3.yaml` is `t3-ds2.yaml` with
`data/ds1` added to the `ds` grid and pools of 100 and 200 added to `variants`. The full tables are produced without
`-l`:

```bash
docker compose run --rm msql evals table t2
docker compose run --rm msql evals table t3
docker compose run --rm msql evals table t4
```

For the full Figure 3, add `data/ds1` to the `ds` grid of `t2-ministral-gpt.yaml` and run:

```bash
docker compose run --rm msql evals fig f3b
docker compose run --rm msql evals fig f3c
```

> [!IMPORTANT]
> A full run to reproduce all tables and figures takes ~6–9 compute-hours and costs ~US$110.
> Therefore, in the following, we only use the full dataset for one of the main claims, and for the rest we use
> limited experiments. **However, these limited experiments differ only in parameters, and the same scripts and commands
> are used for the full runs. For demonstration purpose, the commands to run the full experiments are given
in [Full Run](#full-run).

## Limitations

**Scaled-down experiments.** Experiments 1 and 2 use only DS2 and one model pair, and Experiment 3 uses 10 questions.

**Single run.** The paper averages Tables 2 and 3 over five runs; each command above runs once. LLM outputs vary between
runs even at temperature 0, so the numbers differ slightly from run to run.

**Models.** The paper uses Qwen2.5-7B-Instruct, as the SLM, and a fine-tuned Qwen2.5-7B-Instruct model, both served
via vLLM and require a GPU. The Qwen2.5-7B-Instruct model is also not offered by third-party providers (like
OpenRouter).
To enable simpler execution of the experiments and the code, we use
`mistralai/ministral-8b-2512` through OpenRouter for every SLM step instead which changes the metric scores compared to
paper numbers.
We also do not include other baselines of Table 2 (MSc-SQL, OmniSQL, DAIL-SQL, DIN-SQL, and other model pairs).

## Notes on Reusability

### Benchmarking framework

The artifact can be used more broadly as a benchmarking framework for developing and evaluating custom
Text-to-SQL pipelines. Although the framework initially implemented for Text-to-SQL, it is not limited to this task.
d
The framework is modular.
A pipeline is defined as a sequence of steps in `src/pipeline/pipes/`,
where each step implements a Python base class with a simple interface.
Users can define new steps, compose them into new pipelines, and evaluate these pipelines without
modifying the benchmarking infrastructure.
New metrics (`src/scores/`) and new datasets can be added in the same way.

Each experiment (i.e., a pipeline execution over a dataset) is configured through a YAML file that specifies the
pipeline
steps, the dataset, language models, and other parameters.
The framework also supports grid search: users can specify multiple values
for parameters, and the framework automatically runs all combinations.

Several features simplify pipeline development, debugging, and evaluation, reducing the
required effort and time:

- **Caching:** the output of each step for each dataset entry is stored separately in Redis.
  Rerunning an experiment therefore skips completed steps, speeding up the fix-and-rerun cycles
  and enabling the debugging of individual steps.
- **Limiting datasets:** `-l` and `-s` options allow users to run pipelines on smaller subsets of the datasets.
- **Rerun from a step:** `OVERRIDE_STAGE` in `.env` allows users to resume execution from a specified step.
- **Batching:** steps can implement a batching base class to process multiple dataset entries in a single step.
  For instance, we use batching for schema attacks to reduce the cost of LLM calls.
- **Conditional steps:** configuration flags allow users to enable or disable individual pipeline steps.
- **Validation:** the framework validates the pipeline configuration, checking that the outputs of each stage match the
  inputs of the later stages, catching errors early.
- **LLM proxy:** all LLM calls go through LiteLLM, allowing users to switch between providers and local models without
- **Separate evaluation:** metrics, tables, and figures are computed from the results of the runs by separate
  components. This allows users to modify existing report scripts or add new ones and perform new analysis on
- existing results without rerunning the pipeline.
- **Exports:** outputs of experiments are exported to `.cache/exports/` for later analysis.
- Additionally, the output for each datapoint is also saved separately in `.cache/tmp/<run>/snapshots/` for easy
  inspection
  and debugging.
- **Logging:** the framework provides detailed logging with configurable verbosity (`LOG_LEVEL`, `PIPE_LOGS`,
  `PROMPT_LOGS`).

### Dataset

DS1 and DS2 (500 questions each, from Spider and BIRD) include their SQLite databases, ground-truth
SQL, ground-truth schema and value links, pools of 64, 100, and 200 candidate schemas for the schema inference attack,
and a complexity category (Cat1-Cat6) for each query. Other text-to-SQL privacy methods can be evaluated on the same
questions and attacks.
