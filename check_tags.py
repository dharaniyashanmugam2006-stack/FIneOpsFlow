ï»¿
import duckdb

con = duckdb.connect("database/finops.duckdb", read_only=True)

print("\n1. SAMPLE TAG RECORDS")

query = """
SELECT cloud_provider, resource_type, tags
FROM cloud_billing
LIMIT 15
"""

print(con.execute(query).df().to_string(index=False))


print("\n2. TAG QUALITY AUDIT")

query = """
SELECT
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE tags IS NULL OR TRIM(tags) = ''
    ) AS missing_or_empty_tags,

    COUNT(*) FILTER (
        WHERE regexp_matches(tags, '(^|;)service=[^;]+')
    ) AS records_with_service_tag,

    COUNT(*) FILTER (
        WHERE regexp_matches(tags, '(^|;)env=[^;]+')
    ) AS records_with_environment_tag,

    COUNT(*) FILTER (
        WHERE EXISTS (
            SELECT 1
            FROM UNNEST(string_split(tags, ';')) AS t(tag_item)
            WHERE TRIM(tag_item) <> ''
              AND NOT regexp_matches(TRIM(tag_item), '^[^=]+=[^=]+$')
        )
    ) AS records_with_malformed_tags

FROM cloud_billing
"""

print(con.execute(query).df().to_string(index=False))

con.close()
