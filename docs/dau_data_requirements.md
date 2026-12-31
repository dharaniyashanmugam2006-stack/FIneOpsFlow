# DAU Data Requirements – FinOpsFlow

## 1\. Objective

Define the requirements and proposed structure for integrating Daily Active Users (DAU) data with the existing cloud billing dataset to calculate cost per active user.

## 2\. Reason for Using Synthetic Data

No separate DAU dataset was identified in the existing project files.

As discussed in the Infotact meeting, synthetic data may be used when an actual dataset is unavailable.

Therefore, the proposed DAU dataset will contain simulated active-user counts. It must be clearly identified as synthetic and must not be presented as actual customer activity.

## 3\. Proposed Dataset Schema

|Column|Data Type|Description|
|-|-|-|
|date|DATE|Date of user activity|
|cloud\_provider|VARCHAR|Cloud provider: AWS, Azure or GCP|
|account\_id|VARCHAR|Cloud account identifier|
|project\_id|VARCHAR|Project identifier|
|active\_users|INTEGER|Number of unique active users in the project on that date|
|is\_synthetic|BOOLEAN|Indicates that the data is simulated|

## 4\. Active User Definition

A Daily Active User (DAU) is defined for this project as a unique user who performs at least one meaningful activity within a project during a calendar day.

The active-user counts in the proposed dataset will be simulated because actual user activity data is unavailable.

## 5\. Dataset Grain

The proposed dataset will have one record per:

* Date
* Cloud provider
* Account
* Project

This daily project-level grain is intended to match the existing billing dataset.

## 6\. Proposed Join Keys

The proposed integration keys are:

* date
* cloud\_provider
* account\_id
* project\_id

These keys must be validated against the final DAU dataset before integration.

The project-level join will use the raw cloud\_billing dataset because it contains project\_id. The daily\_account\_summary dataset does not contain project\_id and cannot directly support this project-level join.

## 7\. Cost per Active User Calculation

Proposed formula:

Daily Cost per Active User = Daily Project ListCost / Daily Active Users

FOCUS ListCost is the proposed cost measure, subject to validation of the raw billing column mapping.

If active\_users is zero, cost per active user will be treated as undefined rather than dividing by zero.

Missing DAU values will be treated as unknown and will not automatically be replaced with zero.

## 8\. Assumptions and Limitations

* DAU values are synthetic and do not represent actual customer activity.
* The active-user definition is a project-level definition for this exercise.
* Join-key consistency must be validated before integration.
* User identities are not available in the current billing dataset.
* Active-user counts across different projects cannot automatically be added to calculate unique account-level users.
* FOCUS ListCost is the proposed cost measure, subject to validation of the raw billing column mapping. The source net\_cost field is not assumed to be equivalent to FOCUS ListCost or BilledCost.

## 9\. Current Status

DAU dataset requirements and proposed schema documented.

Actual synthetic dataset generation and billing integration are not part of this document.

