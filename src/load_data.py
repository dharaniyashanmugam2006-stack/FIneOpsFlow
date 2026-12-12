import duckdb

connection = duckdb.connect("database/finops.duckdb")

connection.execute("""
INSERT INTO cloud_billing VALUES
('2026-12-01', 'AWS', 'EC2', 'Customer A', 120.50),
('2026-12-01', 'Azure', 'Storage', 'Customer B', 80.00),
('2026-12-02', 'GCP', 'Compute Engine', 'Customer A', 150.75),
('2026-12-02', 'AWS', 'S3', 'Customer C', 45.25),
('2026-12-03', 'Azure', 'Virtual Machines', 'Customer A', 200.00)
""")

print("Sample cloud billing data inserted successfully!")

connection.close()