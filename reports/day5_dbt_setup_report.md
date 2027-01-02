# Day 5 – dbt Setup and Billing–DAU Integration Report

## 1\. Project Overview

Project: FinOpsFlow – Cloud Cost Intelligence and Unit Economics Engine

Objective:
Set up dbt with DuckDB, create staging models for cloud billing and daily active-user data, develop an intermediate integration model, and validate data quality using dbt tests.

## 2\. Technology Stack

* Python
* dbt Core 1.12.8
* dbt-duckdb 1.12.0
* DuckDB
* SQL
* PowerShell

## 3\. Database Configuration

Database: DuckDB

Database file: database/finops.duckdb

Target: dev

Schema: main

Threads: 4

Connection validation: dbt debug completed successfully.

## 4\. Data Sources

### Cloud Billing

Source table: main.cloud\_billing

Records: 54,750

The original billing source table is preserved.

### Daily Active Users

Seed file: seeds/dau\_daily\_synthetic.csv

Records: 54,750

Data type: Synthetic daily active-user data.

The synthetic nature of this dataset is retained in the models using the is\_synthetic column.

## 5\. dbt Models Created and Used

### Staging Models

* stg\_cloud\_billing
* stg\_dau

### Intermediate Model

* int\_billing\_dau

The intermediate model joins billing and synthetic DAU data using:

* date
* cloud\_provider
* account\_id
* project\_id

### Mart Models

* mart\_account\_cost
* mart\_daily\_cost
* mart\_service\_cost

## 6\. Data Quality Validation

The following checks were performed:

* NOT NULL validation
* Composite-key uniqueness validation
* Billing-to-DAU relationship validation
* DAU-to-billing relationship validation
* Active-user range validation (10–100 inclusive)
* Synthetic DAU flag validation

### Join Key Validation

|Validation|Billing|DAU|
|-|-:|-:|
|Total rows|54,750|54,750|
|NULL join keys|0|0|
|Duplicate key groups|0|0|

Billing rows without matching DAU: 0

DAU rows without matching billing: 0

## \### 7. Final dbt Build Results

## 

## \*\*Command executed:\*\*

## &#x20;  dbt build

## 

## 

## \*\*Latest Results:\*\*

## \- Models: 6

## \- Seed: 1

## \- Data tests: 31

## \- Total executed resources: 38

## \- Passed: 38

## \- Warnings: 0

## \- Errors: 0

## 

## \*\*Final status: SUCCESS\*\*

## 

## The complete dbt build executed successfully with all 38 resources passing.

## 8\. Important Limitations

* DAU data is synthetic and must not be represented as actual customer activity.
* The intermediate model performs a structural join only.
* No cost allocation per active user has been calculated.
* The join does not establish an approved unit-economics methodology.
* Allocation logic requires confirmation of the appropriate business and cost grain.

## 9\. Conclusion

The dbt environment was successfully configured with DuckDB.

Cloud billing and synthetic DAU staging models were created, and an intermediate model was developed to combine the datasets using validated composite keys.

Data quality checks and the complete dbt build passed successfully with 38 out of 38 resources passing, 31 data tests, and no errors or warnings.

