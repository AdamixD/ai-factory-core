-- Generated from scripts/tests/fixtures/data-model/service-order/data-model.md by scripts/data_model_ddl.py. Do not edit: change the model and regenerate.
-- Dialect: PostgreSQL 16. Logical names, definitions, data classes and rules are in COMMENT ON.
-- The erwin export package of this model is docs/generated/data-model/ (scripts/data_model_package.py).

CREATE TABLE app_user (
    app_user_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    subject_id varchar(100) NOT NULL,
    user_name varchar(200) NOT NULL,
    preferred_depot_key bigint,
    last_login_ts timestamp with time zone,
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    audit_update_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_update_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_app_user PRIMARY KEY (app_user_key),
    CONSTRAINT ak1_app_user UNIQUE (subject_id),
    CONSTRAINT ck_app_user_subject_id CHECK (char_length(subject_id) BETWEEN 1 AND 100),
    CONSTRAINT ck_app_user_user_name CHECK (char_length(user_name) BETWEEN 1 AND 200)
);
COMMENT ON TABLE app_user IS 'App User: A person who signs in to the service desk through the identity provider. Created on the first sign-in and kept while the person works with the desk.';
COMMENT ON COLUMN app_user.app_user_key IS 'App User Key: Surrogate key of the user.';
COMMENT ON COLUMN app_user.subject_id IS 'Subject Identifier: Subject of the user in the identity provider''s tokens. Class: personal.';
COMMENT ON COLUMN app_user.user_name IS 'User Name: Name of the user shown on orders and signatures. Class: personal.';
COMMENT ON COLUMN app_user.preferred_depot_key IS 'Preferred Depot Key: Depot the user works at by default; null when none is set.';
COMMENT ON COLUMN app_user.last_login_ts IS 'Last Login Timestamp: When the user last signed in; null before the first sign-in completes.';
COMMENT ON COLUMN app_user.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN app_user.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';
COMMENT ON COLUMN app_user.audit_update_ts IS 'Audit Update Timestamp: When this row was last changed; the application sets it on every update.';
COMMENT ON COLUMN app_user.audit_update_by_app_user_key IS 'Audit Update By App User Key: The user who last changed this row.';

CREATE TABLE role (
    role_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    role_code varchar(20) NOT NULL,
    role_desc varchar(4000),
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    audit_update_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_update_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_role PRIMARY KEY (role_key),
    CONSTRAINT ak1_role UNIQUE (role_code),
    CONSTRAINT ck_role_role_code CHECK (role_code IN ('technician', 'supervisor', 'dispatcher'))
);
COMMENT ON TABLE role IS 'Role: A responsibility a user can hold in the service desk, such as technician or supervisor. Maintained by administrators.';
COMMENT ON COLUMN role.role_key IS 'Role Key: Surrogate key of the role.';
COMMENT ON COLUMN role.role_code IS 'Role Code: Code of the role, one value of the rule User Role. Validation rule: User Role.';
COMMENT ON COLUMN role.role_desc IS 'Role Description: What a holder of the role may do; null when not described.';
COMMENT ON COLUMN role.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN role.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';
COMMENT ON COLUMN role.audit_update_ts IS 'Audit Update Timestamp: When this row was last changed; the application sets it on every update.';
COMMENT ON COLUMN role.audit_update_by_app_user_key IS 'Audit Update By App User Key: The user who last changed this row.';

CREATE TABLE user_role_assoc (
    app_user_key bigint NOT NULL,
    role_key bigint NOT NULL,
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    audit_update_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_update_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_user_role_assoc PRIMARY KEY (app_user_key, role_key)
);
COMMENT ON TABLE user_role_assoc IS 'User Role Association: The grant of one role to one user. A user holds several roles and a role is held by several users.';
COMMENT ON COLUMN user_role_assoc.app_user_key IS 'App User Key: The user who holds the role. Part of the primary key.';
COMMENT ON COLUMN user_role_assoc.role_key IS 'Role Key: The role the user holds. Part of the primary key.';
COMMENT ON COLUMN user_role_assoc.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN user_role_assoc.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';
COMMENT ON COLUMN user_role_assoc.audit_update_ts IS 'Audit Update Timestamp: When this row was last changed; the application sets it on every update.';
COMMENT ON COLUMN user_role_assoc.audit_update_by_app_user_key IS 'Audit Update By App User Key: The user who last changed this row.';

CREATE TABLE depot (
    depot_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    depot_uid uuid DEFAULT gen_random_uuid() NOT NULL,
    depot_name varchar(200) NOT NULL,
    partner_depot_id varchar(100),
    active_flag boolean NOT NULL,
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    audit_update_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_update_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_depot PRIMARY KEY (depot_key),
    CONSTRAINT ak1_depot UNIQUE (depot_name),
    CONSTRAINT ak2_depot UNIQUE (depot_uid),
    CONSTRAINT ck_depot_depot_name CHECK (char_length(depot_name) BETWEEN 1 AND 200)
);
COMMENT ON TABLE depot IS 'Depot: A service location where vehicles are repaired. Reference data kept by administrators; every service order is executed at one depot.';
COMMENT ON COLUMN depot.depot_key IS 'Depot Key: Surrogate key of the depot.';
COMMENT ON COLUMN depot.depot_uid IS 'Depot UID: Identifier of the depot in the API.';
COMMENT ON COLUMN depot.depot_name IS 'Depot Name: Name of the depot, unique across the desk.';
COMMENT ON COLUMN depot.partner_depot_id IS 'Partner Depot Identifier: Identifier of the depot in the partner''s planning system; null when the partner has none.';
COMMENT ON COLUMN depot.active_flag IS 'Active Flag: Whether new orders may be planned at the depot.';
COMMENT ON COLUMN depot.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN depot.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';
COMMENT ON COLUMN depot.audit_update_ts IS 'Audit Update Timestamp: When this row was last changed; the application sets it on every update.';
COMMENT ON COLUMN depot.audit_update_by_app_user_key IS 'Audit Update By App User Key: The user who last changed this row.';

CREATE TABLE service_bay (
    service_bay_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    depot_key bigint NOT NULL,
    bay_name varchar(200) NOT NULL,
    max_axle_load_qty numeric(38,18),
    load_uom_key bigint,
    active_flag boolean NOT NULL,
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    audit_update_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_update_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_service_bay PRIMARY KEY (service_bay_key),
    CONSTRAINT ak1_service_bay UNIQUE (depot_key, bay_name),
    CONSTRAINT ck_service_bay_bay_name CHECK (char_length(bay_name) BETWEEN 1 AND 50),
    CONSTRAINT ck_service_bay_max_axle_load_qty CHECK (max_axle_load_qty >= 0)
);
COMMENT ON TABLE service_bay IS 'Service Bay: A working area inside a depot where one vehicle is serviced at a time. A bay name is unique only within its depot.';
COMMENT ON COLUMN service_bay.service_bay_key IS 'Service Bay Key: Surrogate key of the bay.';
COMMENT ON COLUMN service_bay.depot_key IS 'Depot Key: The depot the bay belongs to. Part of AK1.';
COMMENT ON COLUMN service_bay.bay_name IS 'Bay Name: Name of the bay within its depot. Part of AK1.';
COMMENT ON COLUMN service_bay.max_axle_load_qty IS 'Maximum Axle Load Quantity: Highest axle load the bay carries, in the unit of load_uom_key; null when not limited.';
COMMENT ON COLUMN service_bay.load_uom_key IS 'Load Unit-Of-Measure Key: Unit of measure of the maximum axle load.';
COMMENT ON COLUMN service_bay.active_flag IS 'Active Flag: Whether the bay can host new orders.';
COMMENT ON COLUMN service_bay.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN service_bay.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';
COMMENT ON COLUMN service_bay.audit_update_ts IS 'Audit Update Timestamp: When this row was last changed; the application sets it on every update.';
COMMENT ON COLUMN service_bay.audit_update_by_app_user_key IS 'Audit Update By App User Key: The user who last changed this row.';

CREATE TABLE uom (
    uom_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    uom_code varchar(20) NOT NULL,
    uom_name varchar(200) NOT NULL,
    base_conversion_ratio numeric(38,18),
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    audit_update_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_update_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_uom PRIMARY KEY (uom_key),
    CONSTRAINT ak1_uom UNIQUE (uom_code),
    CONSTRAINT ck_uom_uom_code CHECK (uom_code ~ '^[a-z0-9]{1,10}$'),
    CONSTRAINT ck_uom_uom_name CHECK (char_length(uom_name) BETWEEN 1 AND 100),
    CONSTRAINT ck_uom_base_conversion_ratio CHECK (base_conversion_ratio > 0)
);
COMMENT ON TABLE uom IS 'Unit-Of-Measure: A unit in which the desk records quantities, such as hours or kilograms. Reference data kept by administrators.';
COMMENT ON COLUMN uom.uom_key IS 'Unit-Of-Measure Key: Surrogate key of the unit.';
COMMENT ON COLUMN uom.uom_code IS 'Unit-Of-Measure Code: Short code of the unit, such as kg or h.';
COMMENT ON COLUMN uom.uom_name IS 'Unit-Of-Measure Name: Full name of the unit shown in lists.';
COMMENT ON COLUMN uom.base_conversion_ratio IS 'Base Conversion Ratio: Factor that converts the unit to its base unit; null for a base unit.';
COMMENT ON COLUMN uom.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN uom.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';
COMMENT ON COLUMN uom.audit_update_ts IS 'Audit Update Timestamp: When this row was last changed; the application sets it on every update.';
COMMENT ON COLUMN uom.audit_update_by_app_user_key IS 'Audit Update By App User Key: The user who last changed this row.';

CREATE TABLE tool (
    tool_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    tool_name varchar(200) NOT NULL,
    mfr_name varchar(200) NOT NULL,
    serial_num varchar(200) NOT NULL,
    calibration_due_date date,
    sharable_flag boolean NOT NULL,
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    audit_update_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_update_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_tool PRIMARY KEY (tool_key),
    CONSTRAINT ak1_tool UNIQUE (mfr_name, serial_num),
    CONSTRAINT ck_tool_tool_name CHECK (char_length(tool_name) BETWEEN 1 AND 200),
    CONSTRAINT ck_tool_mfr_name CHECK (char_length(mfr_name) BETWEEN 1 AND 200),
    CONSTRAINT ck_tool_serial_num CHECK (char_length(serial_num) BETWEEN 1 AND 100)
);
COMMENT ON TABLE tool IS 'Tool: A piece of workshop equipment, identified by its manufacturer and serial number. Tools are assigned to bays and calibrated on a schedule.';
COMMENT ON COLUMN tool.tool_key IS 'Tool Key: Surrogate key of the tool.';
COMMENT ON COLUMN tool.tool_name IS 'Tool Name: Name of the tool shown to technicians.';
COMMENT ON COLUMN tool.mfr_name IS 'Manufacturer Name: Name of the tool''s manufacturer. Part of AK1.';
COMMENT ON COLUMN tool.serial_num IS 'Serial Number: Serial number the manufacturer gave the tool. Part of AK1.';
COMMENT ON COLUMN tool.calibration_due_date IS 'Calibration Due Date: Date by which the tool needs its next calibration; null when it needs none.';
COMMENT ON COLUMN tool.sharable_flag IS 'Sharable Flag: Whether bays of other depots may borrow the tool.';
COMMENT ON COLUMN tool.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN tool.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';
COMMENT ON COLUMN tool.audit_update_ts IS 'Audit Update Timestamp: When this row was last changed; the application sets it on every update.';
COMMENT ON COLUMN tool.audit_update_by_app_user_key IS 'Audit Update By App User Key: The user who last changed this row.';

CREATE TABLE service_bay_tool_assoc (
    service_bay_key bigint NOT NULL,
    tool_key bigint NOT NULL,
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    audit_update_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_update_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_service_bay_tool_assoc PRIMARY KEY (service_bay_key, tool_key)
);
COMMENT ON TABLE service_bay_tool_assoc IS 'Service Bay Tool Association: The assignment of one tool to one service bay. A bay has several tools and a shared tool serves several bays.';
COMMENT ON COLUMN service_bay_tool_assoc.service_bay_key IS 'Service Bay Key: The bay the tool is assigned to. Part of the primary key.';
COMMENT ON COLUMN service_bay_tool_assoc.tool_key IS 'Tool Key: The tool assigned to the bay. Part of the primary key.';
COMMENT ON COLUMN service_bay_tool_assoc.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN service_bay_tool_assoc.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';
COMMENT ON COLUMN service_bay_tool_assoc.audit_update_ts IS 'Audit Update Timestamp: When this row was last changed; the application sets it on every update.';
COMMENT ON COLUMN service_bay_tool_assoc.audit_update_by_app_user_key IS 'Audit Update By App User Key: The user who last changed this row.';

CREATE TABLE service_order (
    service_order_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    service_order_uid uuid DEFAULT gen_random_uuid() NOT NULL,
    order_num varchar(200) NOT NULL,
    order_status_code varchar(20) NOT NULL,
    depot_key bigint NOT NULL,
    service_bay_key bigint,
    lead_technician_app_user_key bigint,
    planned_start_ts timestamp with time zone,
    actual_end_ts timestamp with time zone,
    estimated_labor_qty numeric(38,18),
    labor_uom_key bigint,
    completion_pct numeric(38,18),
    remark_txt text,
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    audit_update_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_update_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_service_order PRIMARY KEY (service_order_key),
    CONSTRAINT ak1_service_order UNIQUE (order_num),
    CONSTRAINT ak2_service_order UNIQUE (service_order_uid),
    CONSTRAINT ck_service_order_order_num CHECK (order_num ~ '^SO-[0-9]{8}$'),
    CONSTRAINT ck_service_order_order_status_code CHECK (order_status_code IN ('draft', 'scheduled', 'in_progress', 'completed', 'approved', 'cancelled')),
    CONSTRAINT ck_service_order_actual_end_ts CHECK (actual_end_ts >= planned_start_ts),
    CONSTRAINT ck_service_order_estimated_labor_qty CHECK (estimated_labor_qty >= 0),
    CONSTRAINT ck_service_order_completion_pct CHECK (completion_pct BETWEEN 0 AND 100)
);
COMMENT ON TABLE service_order IS 'Service Order: A planned piece of work on one vehicle at one depot, from its draft to its approval or cancellation. The central entity of the desk.';
COMMENT ON COLUMN service_order.service_order_key IS 'Service Order Key: Surrogate key of the order.';
COMMENT ON COLUMN service_order.service_order_uid IS 'Service Order UID: Identifier of the order in the API.';
COMMENT ON COLUMN service_order.order_num IS 'Order Number: Number of the order printed on job cards.';
COMMENT ON COLUMN service_order.order_status_code IS 'Order Status Code: Stage of the order in its lifecycle. Validation rule: Order Status.';
COMMENT ON COLUMN service_order.depot_key IS 'Depot Key: The depot that executes the order.';
COMMENT ON COLUMN service_order.service_bay_key IS 'Service Bay Key: The bay that hosts the vehicle; null until a bay is chosen.';
COMMENT ON COLUMN service_order.lead_technician_app_user_key IS 'Lead Technician App User Key: The technician who leads the work; null until one is assigned.';
COMMENT ON COLUMN service_order.planned_start_ts IS 'Planned Start Timestamp: When the work is planned to start; null for an unplanned draft.';
COMMENT ON COLUMN service_order.actual_end_ts IS 'Actual End Timestamp: When the work ended; null while it is open.';
COMMENT ON COLUMN service_order.estimated_labor_qty IS 'Estimated Labor Quantity: Labor the order is expected to take, in the unit of labor_uom_key.';
COMMENT ON COLUMN service_order.labor_uom_key IS 'Labor Unit-Of-Measure Key: Unit of measure of the estimated labor.';
COMMENT ON COLUMN service_order.completion_pct IS 'Completion Percent: Share of the work done so far; null before work starts. Validation rule: Percent Range.';
COMMENT ON COLUMN service_order.remark_txt IS 'Remark Text: Free remarks of the dispatcher about the order.';
COMMENT ON COLUMN service_order.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN service_order.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';
COMMENT ON COLUMN service_order.audit_update_ts IS 'Audit Update Timestamp: When this row was last changed; the application sets it on every update.';
COMMENT ON COLUMN service_order.audit_update_by_app_user_key IS 'Audit Update By App User Key: The user who last changed this row.';

CREATE TABLE service_task (
    service_order_key bigint NOT NULL,
    task_seq_num bigint NOT NULL,
    task_type_code varchar(20) NOT NULL,
    task_desc varchar(4000),
    complete_by_app_user_key bigint,
    completion_ts timestamp with time zone,
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    audit_update_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_update_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_service_task PRIMARY KEY (service_order_key, task_seq_num),
    CONSTRAINT ck_service_task_task_seq_num CHECK (task_seq_num >= 1),
    CONSTRAINT ck_service_task_task_type_code CHECK (task_type_code IN ('inspection', 'part_replacement'))
);
COMMENT ON TABLE service_task IS 'Service Task: One step of a service order, numbered within the order. A task is an inspection or a part replacement and is detailed by its subtype.';
COMMENT ON COLUMN service_task.service_order_key IS 'Service Order Key: The order the task belongs to. Part of the primary key.';
COMMENT ON COLUMN service_task.task_seq_num IS 'Task Sequence Number: Number of the task within its order. Part of the primary key.';
COMMENT ON COLUMN service_task.task_type_code IS 'Task Type Code: Kind of task; selects the subtype that details it. Validation rule: Task Type.';
COMMENT ON COLUMN service_task.task_desc IS 'Task Description: What the technician has to do; null when the type says enough.';
COMMENT ON COLUMN service_task.complete_by_app_user_key IS 'Complete By App User Key: The technician who completed the task; null while it is open.';
COMMENT ON COLUMN service_task.completion_ts IS 'Completion Timestamp: When the task was completed; null while it is open.';
COMMENT ON COLUMN service_task.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN service_task.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';
COMMENT ON COLUMN service_task.audit_update_ts IS 'Audit Update Timestamp: When this row was last changed; the application sets it on every update.';
COMMENT ON COLUMN service_task.audit_update_by_app_user_key IS 'Audit Update By App User Key: The user who last changed this row.';

CREATE TABLE inspection_task (
    service_order_key bigint NOT NULL,
    task_seq_num bigint NOT NULL,
    checklist_code varchar(20) NOT NULL,
    passed_flag boolean,
    measured_qty numeric(38,18),
    measured_uom_key bigint,
    CONSTRAINT pk_inspection_task PRIMARY KEY (service_order_key, task_seq_num)
);
COMMENT ON TABLE inspection_task IS 'Inspection Task: A service task that checks the vehicle against a checklist. It specialises Service Task with the checklist and the measured result.';
COMMENT ON COLUMN inspection_task.service_order_key IS 'Service Order Key: The order of the task. Part of the primary key.';
COMMENT ON COLUMN inspection_task.task_seq_num IS 'Task Sequence Number: The number of the task within its order. Part of the primary key.';
COMMENT ON COLUMN inspection_task.checklist_code IS 'Checklist Code: Code of the checklist the inspection follows.';
COMMENT ON COLUMN inspection_task.passed_flag IS 'Passed Flag: Whether the vehicle passed; null until the inspection ends.';
COMMENT ON COLUMN inspection_task.measured_qty IS 'Measured Quantity: Value measured during the inspection, in the unit of measured_uom_key.';
COMMENT ON COLUMN inspection_task.measured_uom_key IS 'Measured Unit-Of-Measure Key: Unit of measure of the measured value.';

CREATE TABLE part_replacement_task (
    service_order_key bigint NOT NULL,
    task_seq_num bigint NOT NULL,
    part_key bigint NOT NULL,
    replaced_qty numeric(38,18) NOT NULL,
    replaced_uom_key bigint NOT NULL,
    CONSTRAINT pk_part_replacement_task PRIMARY KEY (service_order_key, task_seq_num),
    CONSTRAINT ck_part_replacement_task_replaced_qty CHECK (replaced_qty > 0)
);
COMMENT ON TABLE part_replacement_task IS 'Part Replacement Task: A service task that replaces parts of the vehicle. It specialises Service Task with the part and the quantity installed.';
COMMENT ON COLUMN part_replacement_task.service_order_key IS 'Service Order Key: The order of the task. Part of the primary key.';
COMMENT ON COLUMN part_replacement_task.task_seq_num IS 'Task Sequence Number: The number of the task within its order. Part of the primary key.';
COMMENT ON COLUMN part_replacement_task.part_key IS 'Part Key: The part installed.';
COMMENT ON COLUMN part_replacement_task.replaced_qty IS 'Replaced Quantity: Quantity of the part installed, in the unit of replaced_uom_key.';
COMMENT ON COLUMN part_replacement_task.replaced_uom_key IS 'Replaced Unit-Of-Measure Key: Unit of measure of the installed quantity.';

CREATE TABLE part (
    part_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    part_uid uuid DEFAULT gen_random_uuid() NOT NULL,
    part_num varchar(200) NOT NULL,
    part_name varchar(200) NOT NULL,
    hazard_class_code varchar(20) NOT NULL,
    stock_uom_key bigint NOT NULL,
    unit_price_amt numeric(38,18),
    currency_code varchar(20),
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    audit_update_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_update_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_part PRIMARY KEY (part_key),
    CONSTRAINT ak1_part UNIQUE (part_num),
    CONSTRAINT ak2_part UNIQUE (part_uid),
    CONSTRAINT ck_part_part_num CHECK (char_length(part_num) BETWEEN 1 AND 50),
    CONSTRAINT ck_part_part_name CHECK (char_length(part_name) BETWEEN 1 AND 200),
    CONSTRAINT ck_part_hazard_class_code CHECK (hazard_class_code IN ('none', 'low', 'high')),
    CONSTRAINT ck_part_unit_price_amt CHECK (unit_price_amt >= 0),
    CONSTRAINT ck_part_currency_code CHECK (currency_code ~ '^[A-Z]{3}$')
);
COMMENT ON TABLE part IS 'Part: A spare part the desk installs in vehicles, identified by its part number. Kept by the stores team with its price and stock unit.';
COMMENT ON COLUMN part.part_key IS 'Part Key: Surrogate key of the part.';
COMMENT ON COLUMN part.part_uid IS 'Part UID: Identifier of the part in the API.';
COMMENT ON COLUMN part.part_num IS 'Part Number: Number of the part in the stores catalogue.';
COMMENT ON COLUMN part.part_name IS 'Part Name: Name of the part shown to technicians.';
COMMENT ON COLUMN part.hazard_class_code IS 'Hazard Class Code: How the part must be handled and stored. Validation rule: Hazard Class.';
COMMENT ON COLUMN part.stock_uom_key IS 'Stock Unit-Of-Measure Key: Unit of measure in which the part is stocked.';
COMMENT ON COLUMN part.unit_price_amt IS 'Unit Price Amount: Purchase price of one stock unit, in currency_code; null when not priced. Class: confidential.';
COMMENT ON COLUMN part.currency_code IS 'Currency Code: ISO 4217 code of the price''s currency; null when not priced.';
COMMENT ON COLUMN part.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN part.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';
COMMENT ON COLUMN part.audit_update_ts IS 'Audit Update Timestamp: When this row was last changed; the application sets it on every update.';
COMMENT ON COLUMN part.audit_update_by_app_user_key IS 'Audit Update By App User Key: The user who last changed this row.';

CREATE TABLE order_signature (
    order_signature_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    service_order_key bigint NOT NULL,
    signature_meaning_code varchar(20) NOT NULL,
    signer_app_user_key bigint NOT NULL,
    signer_role_key bigint,
    signature_ts timestamp with time zone NOT NULL,
    signed_payload_hash bigint,
    signature_image_bin bytea,
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_order_signature PRIMARY KEY (order_signature_key),
    CONSTRAINT ck_order_signature_signature_meaning_code CHECK (signature_meaning_code IN ('plan_approval', 'completion_signoff', 'order_cancellation'))
);
COMMENT ON TABLE order_signature IS 'Order Signature: A signature a user gives on a service order, such as a plan approval or a completion sign-off. Recorded once and never changed.';
COMMENT ON COLUMN order_signature.order_signature_key IS 'Order Signature Key: Surrogate key of the signature.';
COMMENT ON COLUMN order_signature.service_order_key IS 'Service Order Key: The order that was signed.';
COMMENT ON COLUMN order_signature.signature_meaning_code IS 'Signature Meaning Code: What the signature confirms. Validation rule: Signature Meaning.';
COMMENT ON COLUMN order_signature.signer_app_user_key IS 'Signer App User Key: The user who signed.';
COMMENT ON COLUMN order_signature.signer_role_key IS 'Signer Role Key: The role in which the user signed; null when no role was required.';
COMMENT ON COLUMN order_signature.signature_ts IS 'Signature Timestamp: When the user signed.';
COMMENT ON COLUMN order_signature.signed_payload_hash IS 'Signed Payload Hash: Hash of the order content that was signed; null for a signature on paper.';
COMMENT ON COLUMN order_signature.signature_image_bin IS 'Signature Image Binary: Image of a handwritten signature, at most a few kilobytes; null for a digital one. Class: personal.';
COMMENT ON COLUMN order_signature.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN order_signature.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';

CREATE TABLE outbox_event (
    outbox_event_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    aggregate_type_name varchar(200) NOT NULL,
    aggregate_id varchar(100) NOT NULL,
    event_type_name varchar(200) NOT NULL,
    payload_json jsonb NOT NULL,
    published_ts timestamp with time zone,
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_outbox_event PRIMARY KEY (outbox_event_key),
    CONSTRAINT ck_outbox_event_aggregate_type_name CHECK (char_length(aggregate_type_name) BETWEEN 1 AND 100),
    CONSTRAINT ck_outbox_event_event_type_name CHECK (char_length(event_type_name) BETWEEN 1 AND 100)
);
COMMENT ON TABLE outbox_event IS 'Outbox Event: A message the desk publishes to other systems after a change, kept until it is delivered. Technical integration data.';
COMMENT ON COLUMN outbox_event.outbox_event_key IS 'Outbox Event Key: Surrogate key of the message.';
COMMENT ON COLUMN outbox_event.aggregate_type_name IS 'Aggregate Type Name: Kind of entity the message is about, such as service order.';
COMMENT ON COLUMN outbox_event.aggregate_id IS 'Aggregate Identifier: Public identifier of the entity the message is about.';
COMMENT ON COLUMN outbox_event.event_type_name IS 'Event Type Name: Kind of change the message reports.';
COMMENT ON COLUMN outbox_event.payload_json IS 'Payload JSON: Content of the message as published.';
COMMENT ON COLUMN outbox_event.published_ts IS 'Published Timestamp: When the message was delivered; null while it waits.';
COMMENT ON COLUMN outbox_event.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN outbox_event.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';

CREATE TABLE change_entry (
    change_entry_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    changed_table_name varchar(200) NOT NULL,
    changed_row_id varchar(100) NOT NULL,
    before_val varchar(4000),
    after_val varchar(4000),
    reason_desc varchar(4000),
    change_ts timestamp with time zone NOT NULL,
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    audit_create_by_app_user_key bigint NOT NULL,
    CONSTRAINT pk_change_entry PRIMARY KEY (change_entry_key),
    CONSTRAINT ck_change_entry_changed_table_name CHECK (char_length(changed_table_name) BETWEEN 1 AND 63)
);
COMMENT ON TABLE change_entry IS 'Change Entry: A record of one change to a business row, with the values before and after it. Technical data kept for investigations.';
COMMENT ON COLUMN change_entry.change_entry_key IS 'Change Entry Key: Surrogate key of the entry.';
COMMENT ON COLUMN change_entry.changed_table_name IS 'Changed Table Name: Physical name of the table whose row changed.';
COMMENT ON COLUMN change_entry.changed_row_id IS 'Changed Row Identifier: Identifier of the changed row.';
COMMENT ON COLUMN change_entry.before_val IS 'Before Value: Value before the change; null for an insert.';
COMMENT ON COLUMN change_entry.after_val IS 'After Value: Value after the change; null for a delete.';
COMMENT ON COLUMN change_entry.reason_desc IS 'Reason Description: Why the change was made, as the user gave it.';
COMMENT ON COLUMN change_entry.change_ts IS 'Change Timestamp: When the change happened.';
COMMENT ON COLUMN change_entry.audit_create_ts IS 'Audit Create Timestamp: When this row was created, set by the database.';
COMMENT ON COLUMN change_entry.audit_create_by_app_user_key IS 'Audit Create By App User Key: The user who created this row.';

ALTER TABLE service_bay ADD CONSTRAINT fk_depot_service_bay FOREIGN KEY (depot_key) REFERENCES depot (depot_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_depot_service_bay ON service_bay IS 'Depot contains Service Bay; Service Bay belongs to Depot. Cardinality 1 : 0..n.';
ALTER TABLE service_bay ADD CONSTRAINT fk_uom_service_bay_load FOREIGN KEY (load_uom_key) REFERENCES uom (uom_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_uom_service_bay_load ON service_bay IS 'Unit-Of-Measure measures the load limit of Service Bay; Service Bay has its load limit in Unit-Of-Measure. Cardinality 0..1 : 0..n.';
ALTER TABLE service_bay_tool_assoc ADD CONSTRAINT fk_service_bay_service_bay_tool_assoc FOREIGN KEY (service_bay_key) REFERENCES service_bay (service_bay_key) ON DELETE CASCADE;
COMMENT ON CONSTRAINT fk_service_bay_service_bay_tool_assoc ON service_bay_tool_assoc IS 'Service Bay is equipped through Service Bay Tool Association; Service Bay Tool Association equips Service Bay. Cardinality 1 : 0..n.';
ALTER TABLE service_bay_tool_assoc ADD CONSTRAINT fk_tool_service_bay_tool_assoc FOREIGN KEY (tool_key) REFERENCES tool (tool_key) ON DELETE CASCADE;
COMMENT ON CONSTRAINT fk_tool_service_bay_tool_assoc ON service_bay_tool_assoc IS 'Tool is assigned through Service Bay Tool Association; Service Bay Tool Association assigns Tool. Cardinality 1 : 0..n.';
ALTER TABLE app_user ADD CONSTRAINT fk_depot_app_user_preferred FOREIGN KEY (preferred_depot_key) REFERENCES depot (depot_key) ON DELETE SET NULL;
COMMENT ON CONSTRAINT fk_depot_app_user_preferred ON app_user IS 'Depot is preferred by App User; App User prefers Depot. Cardinality 0..1 : 0..n.';
ALTER TABLE user_role_assoc ADD CONSTRAINT fk_app_user_user_role_assoc FOREIGN KEY (app_user_key) REFERENCES app_user (app_user_key) ON DELETE CASCADE;
COMMENT ON CONSTRAINT fk_app_user_user_role_assoc ON user_role_assoc IS 'App User is granted User Role Association; User Role Association is granted to App User. Cardinality 1 : 0..n.';
ALTER TABLE user_role_assoc ADD CONSTRAINT fk_role_user_role_assoc FOREIGN KEY (role_key) REFERENCES role (role_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_role_user_role_assoc ON user_role_assoc IS 'Role is granted through User Role Association; User Role Association grants Role. Cardinality 1 : 0..n.';
ALTER TABLE service_order ADD CONSTRAINT fk_depot_service_order FOREIGN KEY (depot_key) REFERENCES depot (depot_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_depot_service_order ON service_order IS 'Depot executes Service Order; Service Order is executed at Depot. Cardinality 1 : 0..n.';
ALTER TABLE service_order ADD CONSTRAINT fk_service_bay_service_order FOREIGN KEY (service_bay_key) REFERENCES service_bay (service_bay_key) ON DELETE SET NULL;
COMMENT ON CONSTRAINT fk_service_bay_service_order ON service_order IS 'Service Bay hosts Service Order; Service Order is hosted in Service Bay. Cardinality 0..1 : 0..n.';
ALTER TABLE service_order ADD CONSTRAINT fk_app_user_service_order_lead_technician FOREIGN KEY (lead_technician_app_user_key) REFERENCES app_user (app_user_key) ON DELETE SET NULL;
COMMENT ON CONSTRAINT fk_app_user_service_order_lead_technician ON service_order IS 'App User leads Service Order; Service Order is led by App User. Cardinality 0..1 : 0..n.';
ALTER TABLE service_order ADD CONSTRAINT fk_uom_service_order_labor FOREIGN KEY (labor_uom_key) REFERENCES uom (uom_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_uom_service_order_labor ON service_order IS 'Unit-Of-Measure measures the labor of Service Order; Service Order has its labor in Unit-Of-Measure. Cardinality 0..1 : 0..n.';
ALTER TABLE service_task ADD CONSTRAINT fk_service_order_service_task FOREIGN KEY (service_order_key) REFERENCES service_order (service_order_key) ON DELETE CASCADE;
COMMENT ON CONSTRAINT fk_service_order_service_task ON service_task IS 'Service Order consists of Service Task; Service Task is part of Service Order. Cardinality 1 : 1..n.';
ALTER TABLE service_task ADD CONSTRAINT fk_app_user_service_task_complete_by FOREIGN KEY (complete_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE SET NULL;
COMMENT ON CONSTRAINT fk_app_user_service_task_complete_by ON service_task IS 'App User completes Service Task; Service Task is completed by App User. Cardinality 0..1 : 0..n.';
ALTER TABLE inspection_task ADD CONSTRAINT fk_service_task_inspection_task FOREIGN KEY (service_order_key, task_seq_num) REFERENCES service_task (service_order_key, task_seq_num) ON DELETE CASCADE;
COMMENT ON CONSTRAINT fk_service_task_inspection_task ON inspection_task IS 'Service Task is detailed as Inspection Task; Inspection Task details Service Task. Cardinality 1 : 0..1.';
ALTER TABLE part_replacement_task ADD CONSTRAINT fk_service_task_part_replacement_task FOREIGN KEY (service_order_key, task_seq_num) REFERENCES service_task (service_order_key, task_seq_num) ON DELETE CASCADE;
COMMENT ON CONSTRAINT fk_service_task_part_replacement_task ON part_replacement_task IS 'Service Task is detailed as Part Replacement Task; Part Replacement Task details Service Task. Cardinality 1 : 0..1.';
ALTER TABLE inspection_task ADD CONSTRAINT fk_uom_inspection_task_measured FOREIGN KEY (measured_uom_key) REFERENCES uom (uom_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_uom_inspection_task_measured ON inspection_task IS 'Unit-Of-Measure measures Inspection Task; Inspection Task is measured in Unit-Of-Measure. Cardinality 0..1 : 0..n.';
ALTER TABLE part_replacement_task ADD CONSTRAINT fk_part_part_replacement_task FOREIGN KEY (part_key) REFERENCES part (part_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_part_part_replacement_task ON part_replacement_task IS 'Part is installed in Part Replacement Task; Part Replacement Task installs Part. Cardinality 1 : 0..n.';
ALTER TABLE part_replacement_task ADD CONSTRAINT fk_uom_part_replacement_task_replaced FOREIGN KEY (replaced_uom_key) REFERENCES uom (uom_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_uom_part_replacement_task_replaced ON part_replacement_task IS 'Unit-Of-Measure counts Part Replacement Task; Part Replacement Task is counted in Unit-Of-Measure. Cardinality 1 : 0..n.';
ALTER TABLE part ADD CONSTRAINT fk_uom_part_stock FOREIGN KEY (stock_uom_key) REFERENCES uom (uom_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_uom_part_stock ON part IS 'Unit-Of-Measure is the stock unit of Part; Part is stocked in Unit-Of-Measure. Cardinality 1 : 0..n.';
ALTER TABLE order_signature ADD CONSTRAINT fk_service_order_order_signature FOREIGN KEY (service_order_key) REFERENCES service_order (service_order_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_service_order_order_signature ON order_signature IS 'Service Order is signed by Order Signature; Order Signature signs Service Order. Cardinality 1 : 0..n.';
ALTER TABLE order_signature ADD CONSTRAINT fk_app_user_order_signature_signer FOREIGN KEY (signer_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_order_signature_signer ON order_signature IS 'App User signs Order Signature; Order Signature is signed by App User. Cardinality 1 : 0..n.';
ALTER TABLE order_signature ADD CONSTRAINT fk_role_order_signature_signer FOREIGN KEY (signer_role_key) REFERENCES role (role_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_role_order_signature_signer ON order_signature IS 'Role qualifies Order Signature; Order Signature is qualified by Role. Cardinality 0..1 : 0..n.';
ALTER TABLE app_user ADD CONSTRAINT fk_app_user_app_user_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_app_user_audit_create_by ON app_user IS 'App User creates App User; App User is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE app_user ADD CONSTRAINT fk_app_user_app_user_audit_update_by FOREIGN KEY (audit_update_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_app_user_audit_update_by ON app_user IS 'App User last updates App User; App User is last updated by App User. Cardinality 1 : 0..n.';
ALTER TABLE role ADD CONSTRAINT fk_app_user_role_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_role_audit_create_by ON role IS 'App User creates Role; Role is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE role ADD CONSTRAINT fk_app_user_role_audit_update_by FOREIGN KEY (audit_update_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_role_audit_update_by ON role IS 'App User last updates Role; Role is last updated by App User. Cardinality 1 : 0..n.';
ALTER TABLE user_role_assoc ADD CONSTRAINT fk_app_user_user_role_assoc_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_user_role_assoc_audit_create_by ON user_role_assoc IS 'App User creates User Role Association; User Role Association is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE user_role_assoc ADD CONSTRAINT fk_app_user_user_role_assoc_audit_update_by FOREIGN KEY (audit_update_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_user_role_assoc_audit_update_by ON user_role_assoc IS 'App User last updates User Role Association; User Role Association is last updated by App User. Cardinality 1 : 0..n.';
ALTER TABLE depot ADD CONSTRAINT fk_app_user_depot_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_depot_audit_create_by ON depot IS 'App User creates Depot; Depot is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE depot ADD CONSTRAINT fk_app_user_depot_audit_update_by FOREIGN KEY (audit_update_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_depot_audit_update_by ON depot IS 'App User last updates Depot; Depot is last updated by App User. Cardinality 1 : 0..n.';
ALTER TABLE service_bay ADD CONSTRAINT fk_app_user_service_bay_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_service_bay_audit_create_by ON service_bay IS 'App User creates Service Bay; Service Bay is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE service_bay ADD CONSTRAINT fk_app_user_service_bay_audit_update_by FOREIGN KEY (audit_update_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_service_bay_audit_update_by ON service_bay IS 'App User last updates Service Bay; Service Bay is last updated by App User. Cardinality 1 : 0..n.';
ALTER TABLE uom ADD CONSTRAINT fk_app_user_uom_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_uom_audit_create_by ON uom IS 'App User creates Unit-Of-Measure; Unit-Of-Measure is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE uom ADD CONSTRAINT fk_app_user_uom_audit_update_by FOREIGN KEY (audit_update_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_uom_audit_update_by ON uom IS 'App User last updates Unit-Of-Measure; Unit-Of-Measure is last updated by App User. Cardinality 1 : 0..n.';
ALTER TABLE tool ADD CONSTRAINT fk_app_user_tool_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_tool_audit_create_by ON tool IS 'App User creates Tool; Tool is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE tool ADD CONSTRAINT fk_app_user_tool_audit_update_by FOREIGN KEY (audit_update_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_tool_audit_update_by ON tool IS 'App User last updates Tool; Tool is last updated by App User. Cardinality 1 : 0..n.';
ALTER TABLE service_bay_tool_assoc ADD CONSTRAINT fk_app_user_service_bay_tool_assoc_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_service_bay_tool_assoc_audit_create_by ON service_bay_tool_assoc IS 'App User creates Service Bay Tool Association; Service Bay Tool Association is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE service_bay_tool_assoc ADD CONSTRAINT fk_app_user_service_bay_tool_assoc_audit_update_by FOREIGN KEY (audit_update_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_service_bay_tool_assoc_audit_update_by ON service_bay_tool_assoc IS 'App User last updates Service Bay Tool Association; Service Bay Tool Association is last updated by App User. Cardinality 1 : 0..n.';
ALTER TABLE service_order ADD CONSTRAINT fk_app_user_service_order_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_service_order_audit_create_by ON service_order IS 'App User creates Service Order; Service Order is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE service_order ADD CONSTRAINT fk_app_user_service_order_audit_update_by FOREIGN KEY (audit_update_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_service_order_audit_update_by ON service_order IS 'App User last updates Service Order; Service Order is last updated by App User. Cardinality 1 : 0..n.';
ALTER TABLE service_task ADD CONSTRAINT fk_app_user_service_task_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_service_task_audit_create_by ON service_task IS 'App User creates Service Task; Service Task is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE service_task ADD CONSTRAINT fk_app_user_service_task_audit_update_by FOREIGN KEY (audit_update_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_service_task_audit_update_by ON service_task IS 'App User last updates Service Task; Service Task is last updated by App User. Cardinality 1 : 0..n.';
ALTER TABLE part ADD CONSTRAINT fk_app_user_part_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_part_audit_create_by ON part IS 'App User creates Part; Part is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE part ADD CONSTRAINT fk_app_user_part_audit_update_by FOREIGN KEY (audit_update_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_part_audit_update_by ON part IS 'App User last updates Part; Part is last updated by App User. Cardinality 1 : 0..n.';
ALTER TABLE order_signature ADD CONSTRAINT fk_app_user_order_signature_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_order_signature_audit_create_by ON order_signature IS 'App User creates Order Signature; Order Signature is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE outbox_event ADD CONSTRAINT fk_app_user_outbox_event_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_outbox_event_audit_create_by ON outbox_event IS 'App User creates Outbox Event; Outbox Event is created by App User. Cardinality 1 : 0..n.';
ALTER TABLE change_entry ADD CONSTRAINT fk_app_user_change_entry_audit_create_by FOREIGN KEY (audit_create_by_app_user_key) REFERENCES app_user (app_user_key) ON DELETE RESTRICT;
COMMENT ON CONSTRAINT fk_app_user_change_entry_audit_create_by ON change_entry IS 'App User creates Change Entry; Change Entry is created by App User. Cardinality 1 : 0..n.';

CREATE INDEX if1_app_user ON app_user (preferred_depot_key);
CREATE INDEX if2_app_user ON app_user (audit_create_by_app_user_key);
CREATE INDEX if3_app_user ON app_user (audit_update_by_app_user_key);
CREATE INDEX if1_role ON role (audit_create_by_app_user_key);
CREATE INDEX if2_role ON role (audit_update_by_app_user_key);
CREATE INDEX if1_user_role_assoc ON user_role_assoc (app_user_key);
CREATE INDEX if2_user_role_assoc ON user_role_assoc (role_key);
CREATE INDEX if3_user_role_assoc ON user_role_assoc (audit_create_by_app_user_key);
CREATE INDEX if4_user_role_assoc ON user_role_assoc (audit_update_by_app_user_key);
CREATE INDEX if1_depot ON depot (audit_create_by_app_user_key);
CREATE INDEX if2_depot ON depot (audit_update_by_app_user_key);
CREATE INDEX if1_service_bay ON service_bay (depot_key);
CREATE INDEX if2_service_bay ON service_bay (load_uom_key);
CREATE INDEX if3_service_bay ON service_bay (audit_create_by_app_user_key);
CREATE INDEX if4_service_bay ON service_bay (audit_update_by_app_user_key);
CREATE INDEX if1_uom ON uom (audit_create_by_app_user_key);
CREATE INDEX if2_uom ON uom (audit_update_by_app_user_key);
CREATE INDEX if1_tool ON tool (audit_create_by_app_user_key);
CREATE INDEX if2_tool ON tool (audit_update_by_app_user_key);
CREATE INDEX if1_service_bay_tool_assoc ON service_bay_tool_assoc (service_bay_key);
CREATE INDEX if2_service_bay_tool_assoc ON service_bay_tool_assoc (tool_key);
CREATE INDEX if3_service_bay_tool_assoc ON service_bay_tool_assoc (audit_create_by_app_user_key);
CREATE INDEX if4_service_bay_tool_assoc ON service_bay_tool_assoc (audit_update_by_app_user_key);
CREATE INDEX if1_service_order ON service_order (depot_key);
CREATE INDEX if2_service_order ON service_order (service_bay_key);
CREATE INDEX if3_service_order ON service_order (lead_technician_app_user_key);
CREATE INDEX if4_service_order ON service_order (labor_uom_key);
CREATE INDEX if5_service_order ON service_order (audit_create_by_app_user_key);
CREATE INDEX if6_service_order ON service_order (audit_update_by_app_user_key);
CREATE INDEX if1_service_task ON service_task (service_order_key);
CREATE INDEX if2_service_task ON service_task (complete_by_app_user_key);
CREATE INDEX if3_service_task ON service_task (audit_create_by_app_user_key);
CREATE INDEX if4_service_task ON service_task (audit_update_by_app_user_key);
CREATE INDEX if1_inspection_task ON inspection_task (measured_uom_key);
CREATE INDEX if2_inspection_task ON inspection_task (service_order_key, task_seq_num);
CREATE INDEX if1_part_replacement_task ON part_replacement_task (part_key);
CREATE INDEX if2_part_replacement_task ON part_replacement_task (replaced_uom_key);
CREATE INDEX if3_part_replacement_task ON part_replacement_task (service_order_key, task_seq_num);
CREATE INDEX if1_part ON part (stock_uom_key);
CREATE INDEX if2_part ON part (audit_create_by_app_user_key);
CREATE INDEX if3_part ON part (audit_update_by_app_user_key);
CREATE INDEX if1_order_signature ON order_signature (service_order_key);
CREATE INDEX if2_order_signature ON order_signature (signer_app_user_key);
CREATE INDEX if3_order_signature ON order_signature (signer_role_key);
CREATE INDEX if4_order_signature ON order_signature (audit_create_by_app_user_key);
CREATE INDEX if1_outbox_event ON outbox_event (audit_create_by_app_user_key);
CREATE INDEX if1_change_entry ON change_entry (audit_create_by_app_user_key);
