# MaskSQL

MaskSQL is a privacy-preserving Text-to-SQL pipeline.
It receives a question and a database ID, and generates a SQL query.
MaskSQL sanitizes the question and schema before sending them to the LLM 
to remove database-related information (table names, column names, and database values).

## Quick Start (Docker)

1. Create `.env` and set `OPENROUTER_API_KEY`:

```shell
cp .env.example .env
```

2. Build the image and download the datasets, the RESD model and the embedding model:

```shell
docker compose build
docker compose run --rm msql download
```

3. Check the setup:

```shell
docker compose run --rm msql smoke -c configs/masksql.yaml
```


4. Run the full MaskSQL pipeline on one question:

```shell
echo '{"question": "How many dogs are there?", "db_id": "dog_kennels"}' | docker compose run --rm -T msql one -c configs/masksql.yaml
```

5. Run the experiments for MaskSQL pipeline and direct SLM and LLM baselines on DS2 dataset. Evaluation scores are printed after each run:

```shell
docker compose run --rm msql run -c configs/direct-slm.yaml
docker compose run --rm msql run -c configs/direct-llm.yaml
docker compose run --rm msql run -c configs/masksql.yaml
```

> [!IMPORTANT]
> With the config set in the repo, a ~20 p.p. gap exists between direct SLM and LLM baselines.
> By leveraging LLM, MaskSQL closes this gap by ~10 p.p. while preserving privacy.

> These runs will cost ~US\$5 and ~20 minutes to complete.

6. Reproduce the paper tables (`t2`, `t3`, `t4`) and figures (`f3a`, `f3b`, `f3c`). Results are saved in
   `.cache/tmp/evals/`:

```shell
docker compose run --rm msql evals table t2 -l 10
docker compose run --rm msql evals fig f3a -l 10
```

> [!NOTE]
> These commands use `-l 10` to limit the runs to the first 10 questions of each dataset, so they finish in a few
minutes for under US\$2 per table.
> A full run of all tables and figures without `-l` takes ~6–9 compute-hours and costs ~US$110.

## Quick Start (Native)

This setup runs the `msql` command directly on the host.
However, required services (Redis and LiteLLM) still run in Docker.

Requirements:
- Python 3.12
- uv

1. Create `.env` as above, then install the dependencies:

```shell
uv sync
source .venv/bin/activate
```

2. Start Redis and LiteLLM:

```shell
docker compose -f docker-compose.yaml -f docker-compose.ports.yaml up -d redis litellm
```

> [!WARNING]
> Redis and LiteLLM publish their default ports to the host.


3. Run the same commands as above with `msql` in place of `docker compose run --rm msql`:

```shell
msql download
msql smoke -c configs/masksql.yaml
echo '{"question": "How many dogs are there?", "db_id": "dog_kennels"}' | msql one -c configs/masksql.yaml
msql run -c configs/direct-slm.yaml
msql run -c configs/direct-llm.yaml
msql run -c configs/masksql.yaml
msql evals table t2 -l 10
```

See [ARTIFACT-APPENDIX.md](ARTIFACT-APPENDIX.md) to run the experiments on the full datasets. Run `msql --help` to see
all commands.


## Citation

If you use MaskSQL in your research, please cite the following paper:

```bibtex
@article{abedini2027masksql,
  title={MaskSQL: Safeguarding Privacy for LLM-Based Text-to-SQL},
  author={Abedini, Sepideh and Shafieinejad, Masoumeh and Emerson, David B. and Cresswell, Jesse C. and Mohapatra, Shubhankar and He, Xi},
  journal={Proceedings on Privacy Enhancing Technologies},
  year={2027}
}
```
