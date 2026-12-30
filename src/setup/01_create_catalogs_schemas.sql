-- Creates the dev and prod catalogs with medallion schemas. Safe to rerun.
CREATE CATALOG IF NOT EXISTS mrr_dev;
CREATE SCHEMA IF NOT EXISTS mrr_dev.bronze;
CREATE SCHEMA IF NOT EXISTS mrr_dev.silver;
CREATE SCHEMA IF NOT EXISTS mrr_dev.gold;

CREATE CATALOG IF NOT EXISTS mrr_prod;
CREATE SCHEMA IF NOT EXISTS mrr_prod.bronze;
CREATE SCHEMA IF NOT EXISTS mrr_prod.silver;
CREATE SCHEMA IF NOT EXISTS mrr_prod.gold;