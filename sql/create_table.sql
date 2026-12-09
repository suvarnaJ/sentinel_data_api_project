-- Execute in Supabase SQL Editor.
-- Adjust column types/columns to the authoritative SENTINEL CSV schemas before production use.
create table if not exists customers (
  customer_id text primary key,
  created_at timestamptz,
  customer_age integer,
  home_city text,
  region text,
  is_synthetic boolean
);
create table if not exists merchants (
  merchant_id text primary key,
  synthetic_name text,
  merchant_category text,
  merchant_location jsonb,
  is_synthetic boolean
);
create table if not exists devices (
  device_id text primary key,
  device_kind text,
  is_synthetic boolean
);
create table if not exists transactions (
  transaction_id text primary key,
  customer_id text,
  merchant_id text,
  device_id text,
  transaction_time timestamptz,
  amount numeric,
  split text,
  is_synthetic boolean
);
create index if not exists idx_transactions_customer_time on transactions(customer_id, transaction_time);
create index if not exists idx_transactions_merchant on transactions(merchant_id);
create index if not exists idx_transactions_device on transactions(device_id);
create table if not exists payment_outcomes (
  transaction_id text primary key,
  outcome_time timestamptz,
  status text,
  failure_code text,
  is_synthetic boolean
);
create table if not exists labels (
  transaction_id text primary key,
  fraud_label integer,
  investigator_verdict text,
  label_available_at timestamptz
);
create table if not exists features (
  transaction_id text primary key,
  amount_to_average_ratio numeric,
  is_new_device integer,
  customer_merchant_distance_km numeric,
  is_night integer,
  transaction_count_last_1_hour integer,
  transaction_amount_last_24_hours numeric
);
