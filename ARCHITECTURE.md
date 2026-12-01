# Architecture

```mermaid
flowchart LR
    GH[GitHub API] --> P[Parquet] --> S3[(AWS S3<br/>s3://bucket/snowflake/repos.parquet)]
    S3 -->|external stage| SF_EXT[[Snowflake STAGE<br/>S3_STAGE]]
    SF_EXT -->|COPY INTO + MATCH_BY_COLUMN_NAME| SF[(Snowflake<br/>PORTFOLIO.ELT.REPOS_FROM_S3)]
    SF --> Q[SQL / BI]
```

## Production vs demo
- **Production**: `STORAGE INTEGRATION` (Snowflake generates an AWS IAM user + external id; you create
  an IAM role with a trust policy and least-privilege S3 read). Requires **ACCOUNTADMIN** to create
  the integration.
- **This demo**: external stage with inline `AWS_KEY_ID/AWS_SECRET_KEY` so it runs under `SYSADMIN`.

## Flow
1. Parquet lands in S3 (`parquet_to_s3.py` from the `aws-lake-athena` project, or any producer).
2. `CREATE STAGE ... URL='s3://.../snowflake/'`.
3. `COPY INTO` with `MATCH_BY_COLUMN_NAME=CASE_INSENSITIVE` maps Parquet fields to columns.
4. Query in Snowflake (or feed dbt / BI).
