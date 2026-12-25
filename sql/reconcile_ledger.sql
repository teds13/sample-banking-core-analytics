SELECT
  l.journal_id,
  l.entry_timestamp,
  l.entry_side,
  l.amount_idr,
  l.transaction_type,
  l.status,
  a.account_id,
  p.product_name,
  c.customer_id,
  c.segment,
  c.city,
  au.actor_id,
  au.security_classification
FROM `banking-core-id.banking_core.ledger_entries` AS l
LEFT JOIN `banking-core-id.banking_core.accounts_dim` AS a
  ON l.account_id = a.account_id
LEFT JOIN `banking-core-id.banking_core.products_dim` AS p
  ON a.product_id = p.product_id
LEFT JOIN `banking-core-id.banking_core.customers_dim` AS c
  ON a.customer_id = c.customer_id
LEFT JOIN `banking-core-id.banking_core.audit_trail` AS au
  ON l.journal_id = au.entity_id
WHERE l.partition_date BETWEEN '2026-01-01' AND '2026-12-25'
LIMIT 100;