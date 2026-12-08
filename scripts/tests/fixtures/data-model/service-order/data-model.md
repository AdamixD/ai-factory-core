# Data model – service-desk

The logical relational model of a fictitious service-desk product that plans and records the
servicing of vehicles in depots. Golden fixture of the data model package (core US-29): every table
kind, a subtype group, exposed tables and every domain of the core catalogue. Not a product.

```mermaid
erDiagram
  DEPOT ||--o{ SERVICE_BAY : contains
  UOM |o--o{ SERVICE_BAY : "measures the load limit of"
  SERVICE_BAY ||--o{ SERVICE_BAY_TOOL_ASSOC : "is equipped through"
  TOOL ||--o{ SERVICE_BAY_TOOL_ASSOC : "is assigned through"
  DEPOT |o--o{ APP_USER : "is preferred by"
  APP_USER ||--o{ USER_ROLE_ASSOC : "is granted"
  ROLE ||--o{ USER_ROLE_ASSOC : "is granted through"
  DEPOT ||--o{ SERVICE_ORDER : executes
  SERVICE_BAY |o--o{ SERVICE_ORDER : hosts
  APP_USER |o--o{ SERVICE_ORDER : leads
  UOM |o--o{ SERVICE_ORDER : "measures the labor of"
  SERVICE_ORDER ||--|{ SERVICE_TASK : "consists of"
  APP_USER |o--o{ SERVICE_TASK : completes
  SERVICE_TASK ||--o| INSPECTION_TASK : "is detailed as"
  SERVICE_TASK ||--o| PART_REPLACEMENT_TASK : "is detailed as"
  UOM |o--o{ INSPECTION_TASK : measures
  PART ||--o{ PART_REPLACEMENT_TASK : "is installed in"
  UOM ||--o{ PART_REPLACEMENT_TASK : counts
  UOM ||--o{ PART : "is the stock unit of"
  SERVICE_ORDER ||--o{ ORDER_SIGNATURE : "is signed by"
  APP_USER ||--o{ ORDER_SIGNATURE : signs
  ROLE |o--o{ ORDER_SIGNATURE : qualifies
```

## Relationships

| Parent | Child | Foreign key | Type | Phrase (parent → child) | Phrase (child → parent) | Cardinality (parents per child : children per parent) | On delete |
|---|---|---|---|---|---|---|---|
| depot | service_bay | depot_key | non-identifying | contains | belongs to | 1 : 0..n | restrict |
| uom | service_bay | load_uom_key | non-identifying | measures the load limit of | has its load limit in | 0..1 : 0..n | restrict |
| service_bay | service_bay_tool_assoc | service_bay_key | identifying | is equipped through | equips | 1 : 0..n | cascade |
| tool | service_bay_tool_assoc | tool_key | identifying | is assigned through | assigns | 1 : 0..n | cascade |
| depot | app_user | preferred_depot_key | non-identifying | is preferred by | prefers | 0..1 : 0..n | set null |
| app_user | user_role_assoc | app_user_key | identifying | is granted | is granted to | 1 : 0..n | cascade |
| role | user_role_assoc | role_key | identifying | is granted through | grants | 1 : 0..n | restrict |
| depot | service_order | depot_key | non-identifying | executes | is executed at | 1 : 0..n | restrict |
| service_bay | service_order | service_bay_key | non-identifying | hosts | is hosted in | 0..1 : 0..n | set null |
| app_user | service_order | lead_technician_app_user_key | non-identifying | leads | is led by | 0..1 : 0..n | set null |
| uom | service_order | labor_uom_key | non-identifying | measures the labor of | has its labor in | 0..1 : 0..n | restrict |
| service_order | service_task | service_order_key | identifying | consists of | is part of | 1 : 1..n | cascade |
| app_user | service_task | complete_by_app_user_key | non-identifying | completes | is completed by | 0..1 : 0..n | set null |
| service_task | inspection_task | service_order_key, task_seq_num | subtype | is detailed as | details | 1 : 0..1 | cascade |
| service_task | part_replacement_task | service_order_key, task_seq_num | subtype | is detailed as | details | 1 : 0..1 | cascade |
| uom | inspection_task | measured_uom_key | non-identifying | measures | is measured in | 0..1 : 0..n | restrict |
| part | part_replacement_task | part_key | non-identifying | is installed in | installs | 1 : 0..n | restrict |
| uom | part_replacement_task | replaced_uom_key | non-identifying | counts | is counted in | 1 : 0..n | restrict |
| uom | part | stock_uom_key | non-identifying | is the stock unit of | is stocked in | 1 : 0..n | restrict |
| service_order | order_signature | service_order_key | non-identifying | is signed by | signs | 1 : 0..n | restrict |
| app_user | order_signature | signer_app_user_key | non-identifying | signs | is signed by | 1 : 0..n | restrict |
| role | order_signature | signer_role_key | non-identifying | qualifies | is qualified by | 0..1 : 0..n | restrict |

## app_user
**App User** – A person who signs in to the service desk through the identity provider. Created on the first sign-in and kept while the person works with the desk.
Concept: user · System of record: identity provider
Kind: master · Subject areas: Users and Roles

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| app_user_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the user. | – |
| subject_id | Identifier | no | AK1 | – | length 1..100 | personal | Subject of the user in the identity provider's tokens. | FR-01 |
| user_name | Name | no | – | – | length 1..200 | personal | Name of the user shown on orders and signatures. | FR-01 |
| preferred_depot_key | Surrogate Key | yes | FK | – | – | – | Depot the user works at by default; null when none is set. | FR-02 |
| last_login_ts | Timestamp | yes | – | – | – | – | When the user last signed in; null before the first sign-in completes. | FR-01 |

## role
**Role** – A responsibility a user can hold in the service desk, such as technician or supervisor. Maintained by administrators.
Concept: role · System of record: service-desk
Kind: master · Subject areas: Users and Roles

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| role_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the role. | – |
| role_code | Code | no | AK1 | User Role | – | – | Code of the role, one value of the rule User Role. | FR-03 |
| role_desc | Description | yes | – | – | – | – | What a holder of the role may do; null when not described. | FR-03 |

## user_role_assoc
**User Role Association** – The grant of one role to one user. A user holds several roles and a role is held by several users.
Concept: relationship user holds role · System of record: service-desk
Kind: association · Subject areas: Users and Roles

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| app_user_key | Surrogate Key | no | PK, FK | – | – | – | The user who holds the role. Part of the primary key. | – |
| role_key | Surrogate Key | no | PK, FK | – | – | – | The role the user holds. Part of the primary key. | – |

## depot
**Depot** – A service location where vehicles are repaired. Reference data kept by administrators; every service order is executed at one depot.
Concept: depot · System of record: service-desk
Kind: master · Subject areas: Depot and Tools · Exposed: yes

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| depot_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the depot. | – |
| depot_uid | Public Identifier | no | AK2 | – | – | – | Identifier of the depot in the API. | – |
| depot_name | Name | no | AK1 | – | length 1..200 | – | Name of the depot, unique across the desk. | FR-02 |
| partner_depot_id | Identifier | yes | – | – | – | – | Identifier of the depot in the partner's planning system; null when the partner has none. | FR-02 |
| active_flag | Flag | no | – | – | – | – | Whether new orders may be planned at the depot. | FR-02 |

## service_bay
**Service Bay** – A working area inside a depot where one vehicle is serviced at a time. A bay name is unique only within its depot.
Concept: service bay · System of record: service-desk
Kind: master · Subject areas: Depot and Tools

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| service_bay_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the bay. | – |
| depot_key | Surrogate Key | no | FK, AK1 | – | – | – | The depot the bay belongs to. Part of AK1. | FR-02 |
| bay_name | Name | no | AK1 | – | length 1..50 | – | Name of the bay within its depot. Part of AK1. | FR-02 |
| max_axle_load_qty | Quantity | yes | – | – | >= 0 | – | Highest axle load the bay carries, in the unit of load_uom_key; null when not limited. | FR-04 |
| load_uom_key | Surrogate Key | yes | FK | – | – | – | Unit of measure of the maximum axle load. | FR-04 |
| active_flag | Flag | no | – | – | – | – | Whether the bay can host new orders. | FR-02 |

## uom
**Unit-Of-Measure** – A unit in which the desk records quantities, such as hours or kilograms. Reference data kept by administrators.
Concept: unit of measure · System of record: service-desk
Kind: master · Subject areas: Depot and Tools

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| uom_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the unit. | – |
| uom_code | Code | no | AK1 | – | pattern ^[a-z0-9]{1,10}$ | – | Short code of the unit, such as kg or h. | FR-04 |
| uom_name | Name | no | – | – | length 1..100 | – | Full name of the unit shown in lists. | FR-04 |
| base_conversion_ratio | Ratio / Factor | yes | – | – | > 0 | – | Factor that converts the unit to its base unit; null for a base unit. | FR-04 |

## tool
**Tool** – A piece of workshop equipment, identified by its manufacturer and serial number. Tools are assigned to bays and calibrated on a schedule.
Concept: tool · System of record: service-desk
Kind: master · Subject areas: Depot and Tools

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| tool_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the tool. | – |
| tool_name | Name | no | – | – | length 1..200 | – | Name of the tool shown to technicians. | FR-05 |
| mfr_name | Name | no | AK1 | – | length 1..200 | – | Name of the tool's manufacturer. Part of AK1. | FR-05 |
| serial_num | Entity Number | no | AK1 | – | length 1..100 | – | Serial number the manufacturer gave the tool. Part of AK1. | FR-05 |
| calibration_due_date | Date | yes | – | – | – | – | Date by which the tool needs its next calibration; null when it needs none. | FR-05 |
| sharable_flag | Flag | no | – | – | – | – | Whether bays of other depots may borrow the tool. | FR-05 |

## service_bay_tool_assoc
**Service Bay Tool Association** – The assignment of one tool to one service bay. A bay has several tools and a shared tool serves several bays.
Concept: relationship service bay has tool · System of record: service-desk
Kind: association · Subject areas: Depot and Tools

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| service_bay_key | Surrogate Key | no | PK, FK | – | – | – | The bay the tool is assigned to. Part of the primary key. | – |
| tool_key | Surrogate Key | no | PK, FK | – | – | – | The tool assigned to the bay. Part of the primary key. | – |

## service_order
**Service Order** – A planned piece of work on one vehicle at one depot, from its draft to its approval or cancellation. The central entity of the desk.
Concept: service order · System of record: service-desk
Kind: transaction · Subject areas: Service Order · Exposed: yes

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| service_order_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the order. | – |
| service_order_uid | Public Identifier | no | AK2 | – | – | – | Identifier of the order in the API. | – |
| order_num | Entity Number | no | AK1 | – | pattern ^SO-[0-9]{8}$ | – | Number of the order printed on job cards. | FR-06 |
| order_status_code | Code | no | – | Order Status | – | – | Stage of the order in its lifecycle. | FR-06 |
| depot_key | Surrogate Key | no | FK | – | – | – | The depot that executes the order. | FR-06 |
| service_bay_key | Surrogate Key | yes | FK | – | – | – | The bay that hosts the vehicle; null until a bay is chosen. | FR-06 |
| lead_technician_app_user_key | Surrogate Key | yes | FK | – | – | – | The technician who leads the work; null until one is assigned. | FR-07 |
| planned_start_ts | Timestamp | yes | – | – | – | – | When the work is planned to start; null for an unplanned draft. | FR-06 |
| actual_end_ts | Timestamp | yes | – | – | check: actual_end_ts >= planned_start_ts | – | When the work ended; null while it is open. | FR-06 |
| estimated_labor_qty | Quantity | yes | – | – | >= 0 | – | Labor the order is expected to take, in the unit of labor_uom_key. | FR-08 |
| labor_uom_key | Surrogate Key | yes | FK | – | – | – | Unit of measure of the estimated labor. | FR-08 |
| completion_pct | Percent | yes | – | Percent Range | – | – | Share of the work done so far; null before work starts. | FR-08 |
| remark_txt | Text | yes | – | – | – | – | Free remarks of the dispatcher about the order. | FR-06 |

## service_task
**Service Task** – One step of a service order, numbered within the order. A task is an inspection or a part replacement and is detailed by its subtype.
Concept: service task · System of record: service-desk
Kind: transaction · Subject areas: Service Order · Discriminator: task_type_code (exclusive)

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| service_order_key | Surrogate Key | no | PK, FK | – | – | – | The order the task belongs to. Part of the primary key. | – |
| task_seq_num | Sequence Number | no | PK | – | >= 1 | – | Number of the task within its order. Part of the primary key. | FR-09 |
| task_type_code | Code | no | – | Task Type | – | – | Kind of task; selects the subtype that details it. | FR-09 |
| task_desc | Description | yes | – | – | – | – | What the technician has to do; null when the type says enough. | FR-09 |
| complete_by_app_user_key | Surrogate Key | yes | FK | – | – | – | The technician who completed the task; null while it is open. | FR-09 |
| completion_ts | Timestamp | yes | – | – | – | – | When the task was completed; null while it is open. | FR-09 |

## inspection_task
**Inspection Task** – A service task that checks the vehicle against a checklist. It specialises Service Task with the checklist and the measured result.
Concept: inspection · System of record: service-desk
Kind: subtype · Subject areas: Service Order · Supertype: service_task · Discriminator value: inspection

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| service_order_key | Surrogate Key | no | PK, FK | – | – | – | The order of the task. Part of the primary key. | – |
| task_seq_num | Sequence Number | no | PK, FK | – | – | – | The number of the task within its order. Part of the primary key. | FR-09 |
| checklist_code | Code | no | – | – | – | – | Code of the checklist the inspection follows. | FR-10 |
| passed_flag | Flag | yes | – | – | – | – | Whether the vehicle passed; null until the inspection ends. | FR-10 |
| measured_qty | Quantity | yes | – | – | – | – | Value measured during the inspection, in the unit of measured_uom_key. | FR-10 |
| measured_uom_key | Surrogate Key | yes | FK | – | – | – | Unit of measure of the measured value. | FR-10 |

## part_replacement_task
**Part Replacement Task** – A service task that replaces parts of the vehicle. It specialises Service Task with the part and the quantity installed.
Concept: part replacement · System of record: service-desk
Kind: subtype · Subject areas: Service Order · Supertype: service_task · Discriminator value: part_replacement

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| service_order_key | Surrogate Key | no | PK, FK | – | – | – | The order of the task. Part of the primary key. | – |
| task_seq_num | Sequence Number | no | PK, FK | – | – | – | The number of the task within its order. Part of the primary key. | FR-09 |
| part_key | Surrogate Key | no | FK | – | – | – | The part installed. | FR-11 |
| replaced_qty | Quantity | no | – | – | > 0 | – | Quantity of the part installed, in the unit of replaced_uom_key. | FR-11 |
| replaced_uom_key | Surrogate Key | no | FK | – | – | – | Unit of measure of the installed quantity. | FR-11 |

## part
**Part** – A spare part the desk installs in vehicles, identified by its part number. Kept by the stores team with its price and stock unit.
Concept: part · System of record: service-desk
Kind: master · Subject areas: Depot and Tools · Exposed: yes

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| part_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the part. | – |
| part_uid | Public Identifier | no | AK2 | – | – | – | Identifier of the part in the API. | – |
| part_num | Entity Number | no | AK1 | – | length 1..50 | – | Number of the part in the stores catalogue. | FR-11 |
| part_name | Name | no | – | – | length 1..200 | – | Name of the part shown to technicians. | FR-11 |
| hazard_class_code | Code | no | – | Hazard Class | – | – | How the part must be handled and stored. | FR-12 |
| stock_uom_key | Surrogate Key | no | FK | – | – | – | Unit of measure in which the part is stocked. | FR-11 |
| unit_price_amt | Amount | yes | – | – | >= 0 | confidential | Purchase price of one stock unit, in currency_code; null when not priced. | FR-12 |
| currency_code | Code | yes | – | – | pattern ^[A-Z]{3}$ | – | ISO 4217 code of the price's currency; null when not priced. | FR-12 |

## order_signature
**Order Signature** – A signature a user gives on a service order, such as a plan approval or a completion sign-off. Recorded once and never changed.
Concept: signature · System of record: service-desk
Kind: event · Subject areas: Service Order

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| order_signature_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the signature. | – |
| service_order_key | Surrogate Key | no | FK | – | – | – | The order that was signed. | FR-13 |
| signature_meaning_code | Code | no | – | Signature Meaning | – | – | What the signature confirms. | FR-13 |
| signer_app_user_key | Surrogate Key | no | FK | – | – | – | The user who signed. | FR-13 |
| signer_role_key | Surrogate Key | yes | FK | – | – | – | The role in which the user signed; null when no role was required. | FR-13 |
| signature_ts | Timestamp | no | – | – | – | – | When the user signed. | FR-13 |
| signed_payload_hash | Hash Key | yes | – | – | – | – | Hash of the order content that was signed; null for a signature on paper. | FR-13 |
| signature_image_bin | Binary | yes | – | – | – | personal | Image of a handwritten signature, at most a few kilobytes; null for a digital one. | FR-13 |

## outbox_event
**Outbox Event** – A message the desk publishes to other systems after a change, kept until it is delivered. Technical integration data.
Concept: outbox · System of record: service-desk
Kind: technical · Subject areas: Technical Tables

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| outbox_event_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the message. | – |
| aggregate_type_name | Name | no | – | – | length 1..100 | – | Kind of entity the message is about, such as service order. | FR-14 |
| aggregate_id | Identifier | no | – | – | – | – | Public identifier of the entity the message is about. | FR-14 |
| event_type_name | Name | no | – | – | length 1..100 | – | Kind of change the message reports. | FR-14 |
| payload_json | Structure | no | – | – | – | – | Content of the message as published. | FR-14 |
| published_ts | Timestamp | yes | – | – | – | – | When the message was delivered; null while it waits. | FR-14 |

## change_entry
**Change Entry** – A record of one change to a business row, with the values before and after it. Technical data kept for investigations.
Concept: change log · System of record: service-desk
Kind: technical · Subject areas: Technical Tables

| Column | Domain | Null | Key | Validation rule | Constraint | Class | Definition | Origin |
|---|---|---|---|---|---|---|---|---|
| change_entry_key | Surrogate Key | no | PK | – | – | – | Surrogate key of the entry. | – |
| changed_table_name | Name | no | – | – | length 1..63 | – | Physical name of the table whose row changed. | FR-15 |
| changed_row_id | Identifier | no | – | – | – | – | Identifier of the changed row. | FR-15 |
| before_val | Value | yes | – | – | – | – | Value before the change; null for an insert. | FR-15 |
| after_val | Value | yes | – | – | – | – | Value after the change; null for a delete. | FR-15 |
| reason_desc | Description | yes | – | – | – | – | Why the change was made, as the user gave it. | FR-15 |
| change_ts | Timestamp | no | – | – | – | – | When the change happened. | FR-15 |

## Validation rules

### Order Status
List – Stage of a service order in its lifecycle.

| Value | Display name |
|---|---|
| draft | Draft |
| scheduled | Scheduled |
| in_progress | In progress |
| completed | Completed |
| approved | Approved |
| cancelled | Cancelled |

### Task Type
List – Kind of a service task; each value has its subtype.

| Value | Display name |
|---|---|
| inspection | Inspection |
| part_replacement | Part replacement |

### Signature Meaning
List – What a signature on a service order confirms.

| Value | Display name |
|---|---|
| plan_approval | Plan approval |
| completion_signoff | Completion sign-off |
| order_cancellation | Order cancellation |

### User Role
List – Responsibilities a user can hold.

| Value | Display name |
|---|---|
| technician | Technician |
| supervisor | Supervisor |
| dispatcher | Dispatcher |

### Hazard Class
List – How a part must be handled and stored.

| Value | Display name |
|---|---|
| none | None |
| low | Low |
| high | High |

### Percent Range
Range 0..100 – A percentage between 0 and 100 inclusive.
