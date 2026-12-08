USE `lakeshore_retail`;

CREATE TABLE IF NOT EXISTS `lakeshore_locations` (
  `location_id` VARCHAR(256),
  `location_type` VARCHAR(256),
  `name` VARCHAR(256),
  `region` VARCHAR(256),
  `city` VARCHAR(256),
  `state_province` VARCHAR(256),
  `country` VARCHAR(256),
  `priority_tier` VARCHAR(256),
  `operating_status` VARCHAR(256),
  `selling_area_sq_ft` INT,
  `storage_capacity_pallets` INT,
  `latitude` DOUBLE,
  `longitude` DOUBLE
) ENGINE=OLAP
DUPLICATE KEY(`location_id`)
DISTRIBUTED BY HASH(`location_id`) BUCKETS 1
PROPERTIES ("replication_num" = "1");

CREATE TABLE IF NOT EXISTS `lakeshore_suppliers` (
  `supplier_id` VARCHAR(256),
  `supplier_name` VARCHAR(256),
  `country` VARCHAR(256),
  `service_level_target_pct` DOUBLE,
  `primary_contact_role` VARCHAR(256),
  `active` BOOLEAN
) ENGINE=OLAP
DUPLICATE KEY(`supplier_id`)
DISTRIBUTED BY HASH(`supplier_id`) BUCKETS 1
PROPERTIES ("replication_num" = "1");

CREATE TABLE IF NOT EXISTS `lakeshore_products` (
  `product_id` VARCHAR(256),
  `product_name` VARCHAR(256),
  `brand` VARCHAR(256),
  `category` VARCHAR(256),
  `subcategory` VARCHAR(256),
  `storage_class` VARCHAR(256),
  `minimum_storage_temp_c` DOUBLE,
  `maximum_storage_temp_c` DOUBLE,
  `shelf_life_days` INT,
  `sell_by_date_required` BOOLEAN,
  `supplier_id` VARCHAR(256),
  `standard_unit_price` DECIMAL(12,2),
  `standard_unit_cost` DECIMAL(12,2)
) ENGINE=OLAP
DUPLICATE KEY(`product_id`)
DISTRIBUTED BY HASH(`product_id`) BUCKETS 1
PROPERTIES ("replication_num" = "1");

CREATE TABLE IF NOT EXISTS `lakeshore_refrigeration_units` (
  `unit_id` VARCHAR(256),
  `store_id` VARCHAR(256),
  `model` VARCHAR(256),
  `zone` VARCHAR(256),
  `minimum_safe_temp_c` DOUBLE,
  `maximum_safe_temp_c` DOUBLE,
  `commissioned_date` DATE,
  `active` BOOLEAN
) ENGINE=OLAP
DUPLICATE KEY(`unit_id`)
DISTRIBUTED BY HASH(`unit_id`) BUCKETS 1
PROPERTIES ("replication_num" = "1");

CREATE TABLE IF NOT EXISTS `lakeshore_inventory_positions` (
  `store_id` VARCHAR(256),
  `product_id` VARCHAR(256),
  `snapshot_date_time` DATETIME,
  `on_hand_quantity` INT,
  `safety_stock_quantity` INT,
  `reorder_point_quantity` INT,
  `inbound_quantity` INT,
  `shelf_available_units` INT,
  `shelf_capacity_units` INT,
  `next_delivery_date_time` DATETIME,
  `inventory_status` INT
) ENGINE=OLAP
DUPLICATE KEY(`store_id`)
DISTRIBUTED BY HASH(`store_id`) BUCKETS 1
PROPERTIES ("replication_num" = "1");

CREATE TABLE IF NOT EXISTS `lakeshore_shipments` (
  `shipment_id` VARCHAR(256),
  `from_location_id` VARCHAR(256),
  `to_store_id` VARCHAR(256),
  `product_id` VARCHAR(256),
  `quantity` INT,
  `scheduled_arrival` DATETIME,
  `estimated_arrival` DATETIME,
  `status` VARCHAR(256),
  `carrier` VARCHAR(256),
  `temperature_controlled` BOOLEAN
) ENGINE=OLAP
DUPLICATE KEY(`shipment_id`)
DISTRIBUTED BY HASH(`shipment_id`) BUCKETS 1
PROPERTIES ("replication_num" = "1");

CREATE TABLE IF NOT EXISTS `lakeshore_refrigeration_telemetry` (
  `telemetry_id` VARCHAR(256),
  `unit_id` VARCHAR(256),
  `timestamp` DATETIME,
  `temperature_c` DOUBLE,
  `humidity_pct` DOUBLE,
  `door_open` BOOLEAN,
  `sensor_status` VARCHAR(256)
) ENGINE=OLAP
DUPLICATE KEY(`telemetry_id`)
DISTRIBUTED BY HASH(`telemetry_id`) BUCKETS 1
PROPERTIES ("replication_num" = "1");

CREATE TABLE IF NOT EXISTS `lakeshore_sales` (
  `sale_id` VARCHAR(256),
  `store_id` VARCHAR(256),
  `product_id` VARCHAR(256),
  `sale_timestamp` DATETIME,
  `units` INT,
  `net_sales_amount` DECIMAL(12,2),
  `cost_amount` DECIMAL(12,2),
  `discount_amount` DECIMAL(12,2),
  `channel` VARCHAR(256)
) ENGINE=OLAP
DUPLICATE KEY(`sale_id`)
DISTRIBUTED BY HASH(`sale_id`) BUCKETS 1
PROPERTIES ("replication_num" = "1");

