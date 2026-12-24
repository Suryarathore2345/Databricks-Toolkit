# Test Datasets

This directory contains dataset manifests — metadata about datasets used for testing.
Actual data files are NOT stored here (they live in Databricks volumes or the samples catalog).

## Available Datasets

### Pre-loaded (Databricks Samples Catalog)

| Dataset | Source | Tables | Best For |
|---------|--------|--------|----------|
| NYC Taxi Trips | `samples.nyctaxi.trips` | 1 | Single-table medallion, DQ, incremental |
| TPC-H Benchmark | `samples.tpch.*` | 8 | Multi-table joins, referential integrity, aggregations |
| Bakehouse Sales | `samples.bakehouse.*` | 6 | Customer analytics, reviews, transactions |
| Wanderbricks Travel | `samples.wanderbricks.*` | 16 | Complex relationships, bookings, clickstream |

### Recommended First Test

**TPC-H (sf1)** is recommended as the first test dataset because it has:
- Multiple related tables (joins, FK integrity)
- Clear natural keys (customer_key, order_key, etc.)
- Date fields for incremental simulation
- Numeric fields for range/positive checks
- Small enough for Free Edition (1 GB scale factor)

## Manifest Format

Each `.yml` file in `manifests/` describes:
- Source location and licence
- Schema and table details
- Suitability for different test scenarios
- Suggested test cases
