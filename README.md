# aws-snowflake-integration

**Cross-cloud ELT**: **AWS S3 → Snowflake**. An external stage over S3 with `COPY INTO` loads
Parquet straight into a Snowflake table — no ETL servers, no copying through a middle box.

## What it proves
- **External stage** over S3 (Snowflake reads the AWS lake directly)
- **`COPY INTO`** with `MATCH_BY_COLUMN_NAME` (Parquet → typed columns)
- **Multi-cloud data movement** without brokers
- Production nuance documented: **storage integration + IAM role/trust** (needs ACCOUNTADMIN) vs
  inline stage credentials (used here, runs on a non-ACCOUNTADMIN role)

## Evidence (captured live)
| Check | Result |
| --- | --- |
| `LIST @stage` | S3 object visible (`repos.parquet`, 14,069 bytes) |
| `COPY INTO` | **LOADED 217** rows (217 parsed) |
| Snowflake table | `PORTFOLIO.ELT.REPOS_FROM_S3` — **217** rows, **15** languages |
| Top languages | Unknown 72 · Java 31 · Python 28 · Go 21 · C# 20 · TypeScript 16 |
| Sample (stars) | `yt-series-terraform-azure` (HCL, 21★) |

## Run
```bash
export SNOWFLAKE_ACCOUNT=...
export SNOWFLAKE_PRIVATE_KEY_PATH=~/.snowflake/rsa_key.p8
export LAKE_BUCKET=portfolio-aws-<account>-lake
export AWS_KEY_ID=... AWS_SECRET_KEY=...
pip install -r requirements.txt
python load/snowflake_from_s3.py
```

## Architecture
See [`ARCHITECTURE.md`](ARCHITECTURE.md).
