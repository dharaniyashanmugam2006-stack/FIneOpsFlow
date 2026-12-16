# Cloud Resource Classification and AWS EC2/Azure VM Normalization Audit

**Project:** FinOpsFlow – Cloud Cost Intelligence & Unit Economics Engine  
**Group:** 90 | **Batch:** 24  
**Audit date:** 16 December 2026

## 1. Objective

To assess whether the existing cloud billing dataset contains sufficient information to normalize generic resource types into provider-specific resources, particularly AWS EC2 and Azure Virtual Machines.

The audit also examines resource classifications, service relationships, region formats, account/project identifiers, and tags across AWS, Azure, and GCP.

## 2. Methodology

Read-only DuckDB inspections were performed on the existing cloud_billing table.

The checks covered:
- Resource types across cloud providers.
- Resource type and service relationships.
- Available columns and provider-native identifiers.
- Region values.
- Tag consistency.
- Account and project dimensions.

No source dataset values or approved FOCUS mappings were modified.

## 3. Audit Findings

### 3.1 Generic Resource Types

The dataset contains nine resource types:

BlockStorage, DataWarehouse, KubernetesCluster, LambdaFunction, LoadBalancer, NoSQL, ObjectStorage, RDS, and VM.

All three providers contain the same nine labels.

**Finding:** These are generic classifications and do not independently establish provider-specific resource identities.

### 3.2 Resource Type and Service Relationships

The dataset contains seven service categories:

- Analytics
- Compute
- Container
- Database
- Networking
- Serverless
- Storage

Every resource type appears under all seven service categories for each provider. This produces 189 provider-resource-type-service combinations, and all 189 combinations have records.

**Finding:** The service and resource_type fields do not establish a reliable provider-native hierarchy. For example, VM appears under all seven service categories, not exclusively under Compute.

### 3.3 Missing Provider-Native Identifiers

The dataset contains 40 columns. The inspection did not identify:

- AWS resource IDs or EC2 instance types.
- Azure resource IDs or VM sizes.
- GCP resource identifiers or machine types.
- Provider-specific SKU, product, or instance-family identifiers.

**Finding:** The available columns are insufficient to confirm individual provider-native resource identities.

### 3.4 Region Format

All three providers use the same six region values:

- ap-south-1
- ap-southeast-1
- eu-central-1
- eu-west-1
- us-east-1
- us-west-2

These follow AWS-style region naming conventions.

**Finding:** The values do not establish verified native Azure or GCP region identifiers. Original values should be preserved.

### 3.5 Tag Consistency

The tags field contains key-value information, including team, business unit, environment, provider, and service.

| Validation | Result |
|---|---:|
| Total records checked | 54,750 |
| Service-tag mismatches | 0 |
| Mismatch percentage | 0% |

**Finding:** The service tag matches the main service column across all 54,750 records. However, it repeats the service classification and does not independently verify resource identity.

### 3.6 Account and Project Dimensions

| Provider | Accounts | Projects | Regions | Resource Types |
|---|---:|---:|---:|---:|
| AWS | 10 | 15 | 6 | 9 |
| Azure | 10 | 15 | 6 | 9 |
| GCP | 10 | 15 | 6 | 9 |

Sample identifiers include acct-001, acct-002, and project-001 through project-015.

**Finding:** These identifiers support internal grouping and cost aggregation but do not establish verified native cloud account or subscription identities.

## 4. AWS EC2 and Azure VM Normalization Assessment

| Provider | Original Type | Candidate Normalized Resource | Status |
|---|---|---|---|
| AWS | VM | Amazon EC2 | Synthetic candidate – implemented |
| Azure | VM | Azure Virtual Machines | Synthetic candidate – implemented |
| GCP | VM | Google Compute Engine | Considered candidate – not implemented |

These mappings are plausible provider-specific classifications. However, the existing dataset does not contain sufficient native identifiers to verify individual resources.

The AWS and Azure mappings are implemented as synthetic mapping metadata. The GCP mapping is listed only as a considered candidate and has not been implemented.

They must therefore be treated as synthetic mapping metadata, not verified source attributes.

## 5. Impact on FinOpsFlow

The existing dataset can support:

- Cloud provider cost comparisons.
- Account and project-level cost aggregation.
- Generic resource-category analysis.
- Service-level cost analysis.
- Budget utilization and cost trend analysis.

Exact provider-specific resource identification and instance-level comparisons remain limited by the available source attributes.

## 6. Recommended Approach

The mentor confirmed that synthetic data or metadata may be used where suitable provider-specific information is unavailable, and that the team may choose the approach best suited to the project.

Based on this guidance, the team selected and implemented the following approach:

1. Preserved the original billing dataset unchanged.
2. Created a separate synthetic provider-resource mapping reference.
3. Clearly labelled synthetic mappings.
4. Retained original provider and resource_type values alongside normalized values.
5. Avoided presenting synthetic mappings as verified source-provider information.
6. Validated the mapping reference before integrating it into the normalization pipeline.

This approach allows FinOpsFlow to demonstrate provider-specific classification while maintaining source-data traceability.

## 7. Implementation Summary

The selected approach was implemented through the following steps:

1. Created a separate provider-resource mapping reference.
2. Defined the mapping rules and documented their assumptions and limitations.
3. Added synthetic indicators and mapping-basis information.
4. Tested the mapping against the existing billing records.
5. Integrated the mapping into the resource normalization module.
6. Verified that original billing values remained unchanged and that the output row count matched the source dataset.

The implementation results and validation details are documented in Section 9.

## 8. Conclusion

The audit identified limitations in the existing dataset's provider-specific resource classification. Although the dataset supports general cloud cost analytics, it does not provide enough native identifiers to confirm every generic resource type as a specific cloud resource.

Following the mentor's approval, the team implemented a separate, clearly documented synthetic mapping reference while preserving the original billing dataset.

The implementation is limited to AWS VM records under Compute and Azure VM records under Compute. These are synthetic candidate classifications, not verified provider-native resource mappings. GCP records remain unchanged.

**Audit status:** Completed. Synthetic mapping approach implemented and validated; see Section 9.

## 9. Implementation Results

The team implemented a separate synthetic resource mapping reference and a Python normalization module.

**Files created:**
- `reference/synthetic_resource_mapping.csv`
- `src/fineopsflow/resource_normalization.py`

The normalization module reads the original billing CSV and the separate mapping reference. It applies a candidate mapping only when the provider, resource type, and service all match.

### 9.1 Execution Results

| Metric | Result |
|---|---:|
| Source records processed | 54,750 |
| Mapping rules loaded | 2 |
| AWS synthetic candidates | 274 |
| Azure synthetic candidates | 305 |
| Total synthetic candidates | 579 |
| Unmapped records | 54,171 |
| Original columns | 40 |
| Output columns | 44 |

### 9.2 Validation Results

The generated output was compared against the original source dataset.

| Validation | Result |
|---|---|
| Source row count | Passed |
| Output row count | Passed |
| Original column count | Passed |
| Original column values preserved | Passed |
| Synthetic mapping rules | Passed |
| Unmapped resource values preserved | Passed |

All validation assertions passed.

### 9.3 Output

The normalized dataset was generated at:

`data/processed/resource_normalized.csv`

The output contains all original 40 columns and four additional classification columns:

- `normalized_resource_type`
- `normalization_status`
- `is_synthetic`
- `normalization_basis`

The original billing dataset was not modified.

### 9.4 Implementation Limitation

The AWS EC2 and Azure Virtual Machines classifications are synthetic candidates based on the selected provider, generic resource type, and service combination. They are not verified resource identities because provider-native identifiers are unavailable.

Unmatched records retain their original resource classifications.

**Updated audit status:** Implementation completed and validation passed. Synthetic candidate classifications remain explicitly distinguished from verified provider-native resources.

