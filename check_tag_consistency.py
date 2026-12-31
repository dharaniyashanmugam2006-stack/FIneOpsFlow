ï»¿
import duckdb

con = duckdb.connect("database/finops.duckdb", read_only=True)

query = """
WITH tag_audit AS (
    SELECT
        service,
        regexp_extract(tags, 'service=([^;]+)', 1) AS tag_service
    FROM cloud_billing
)

SELECT
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE tag_service = ''
    ) AS missing_service_tags,

    COUNT(*) FILTER (
        WHERE tag_service <> ''
          AND TRIM(tag_service) <> service
    ) AS service_tag_mismatches,

    COUNT(*) FILTER (
        WHERE tag_service <> ''
          AND TRIM(tag_service) = service
    ) AS matching_service_tags

FROM tag_audit
"""

print(con.execute(query).df().to_string(index=False))

con.close()
