"""AWS S3 -> Snowflake: external stage + COPY INTO (cross-cloud ELT).

Production would use a STORAGE INTEGRATION (IAM role + trust, requires ACCOUNTADMIN).
This demo uses inline stage credentials so it runs with a non-ACCOUNTADMIN role.
"""
import os

import snowflake.connector
from cryptography.hazmat.primitives import serialization

ACCOUNT = os.environ["SNOWFLAKE_ACCOUNT"]
KEY_PATH = os.path.expanduser(os.environ["SNOWFLAKE_PRIVATE_KEY_PATH"])
BUCKET = os.environ["LAKE_BUCKET"]
AWS_KEY_ID = os.environ["AWS_KEY_ID"]
AWS_SECRET = os.environ["AWS_SECRET_KEY"]


def connect():
    p = serialization.load_pem_private_key(open(KEY_PATH, "rb").read(), password=None)
    pk = p.private_bytes(serialization.Encoding.DER, serialization.PrivateFormat.PKCS8,
                         serialization.NoEncryption())
    return snowflake.connector.connect(account=ACCOUNT, user="PORTFOLIO_CLI", private_key=pk,
                                       warehouse="PORTFOLIO_WH", database="PORTFOLIO", role="SYSADMIN")


def main():
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute(f"""
                create or replace stage PORTFOLIO.ELT.S3_STAGE
                url='s3://{BUCKET}/snowflake/'
                credentials=(aws_key_id='{AWS_KEY_ID}' aws_secret_key='{AWS_SECRET}')
                file_format=(type=parquet)
            """)
            cur.execute("create or replace table PORTFOLIO.ELT.REPOS_FROM_S3 "
                        "(full_name string, name string, language string, size_kb number, "
                        "stars number, forks number, pushed_at string)")
            cur.execute("""
                copy into PORTFOLIO.ELT.REPOS_FROM_S3 from @PORTFOLIO.ELT.S3_STAGE
                file_format=(type=parquet) match_by_column_name=case_insensitive
                on_error='continue' force=true
            """)
            cur.execute("select count(*), count(distinct language) from PORTFOLIO.ELT.REPOS_FROM_S3")
            print("loaded:", cur.fetchone())
    finally:
        conn.close()


if __name__ == "__main__":
    main()
