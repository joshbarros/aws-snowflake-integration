-- AWS S3 -> Snowflake via external stage.
-- Replace __BUCKET__, __AWS_KEY_ID__, __AWS_SECRET__ (or use a STORAGE INTEGRATION in production).

CREATE OR REPLACE STAGE PORTFOLIO.ELT.S3_STAGE
  URL = 's3://__BUCKET__/snowflake/'
  CREDENTIALS = (AWS_KEY_ID = '__AWS_KEY_ID__' AWS_SECRET_KEY = '__AWS_SECRET__')
  FILE_FORMAT = (TYPE = PARQUET);

LIST @PORTFOLIO.ELT.S3_STAGE;

CREATE OR REPLACE TABLE PORTFOLIO.ELT.REPOS_FROM_S3 (
  full_name string, name string, language string,
  size_kb number, stars number, forks number, pushed_at string
);

COPY INTO PORTFOLIO.ELT.REPOS_FROM_S3
FROM @PORTFOLIO.ELT.S3_STAGE
FILE_FORMAT = (TYPE = PARQUET)
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
ON_ERROR = 'CONTINUE'
FORCE = TRUE;

SELECT count(*) AS n, count(DISTINCT language) AS langs FROM PORTFOLIO.ELT.REPOS_FROM_S3;

SELECT language, count(*) AS repos, sum(stars) AS stars
FROM PORTFOLIO.ELT.REPOS_FROM_S3
GROUP BY language ORDER BY repos DESC LIMIT 6;

-- Production pattern (requires ACCOUNTADMIN):
-- CREATE STORAGE INTEGRATION s3_int TYPE=EXTERNAL_STAGE STORAGE_PROVIDER='S3'
--   ENABLED=TRUE STORAGE_AWS_ROLE_ARN='arn:aws:iam::<acct>:role/snowflake-s3-role'
--   STORAGE_ALLOWED_LOCATIONS=('s3://__BUCKET__/snowflake/');
-- DESC INTEGRATION s3_int;  -- trust policy uses STORAGE_AWS_IAM_USER_ARN + STORAGE_AWS_EXTERNAL_ID
