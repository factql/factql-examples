-- Customers whose AI usage cost more than they paid in December 2026.
WITH ai AS (
  SELECT u.customer_id,
         SUM(u.tokens / 1e6 * p.usd_per_million_tokens) AS ai_cost
  FROM 'data/ai_daily_usage.csv' u
  JOIN 'data/ai_prices.csv' p
    ON p.model_size = u.model_size
   AND u.usage_date BETWEEN p.valid_from AND p.valid_to   -- the price on that day
  WHERE u.usage_date BETWEEN DATE '2026-12-01' AND DATE '2026-12-31'
  GROUP BY u.customer_id
),
paid AS (
  SELECT customer_id, SUM(amount_usd) AS net_paid         -- refunds are negative
  FROM 'data/customer_payments.csv'
  WHERE paid_on BETWEEN DATE '2026-12-01' AND DATE '2026-12-31'
  GROUP BY customer_id
)
SELECT c.customer_name,
       ROUND(ai.ai_cost, 2)                               AS ai_cost_usd,
       COALESCE(paid.net_paid, 0)                         AS net_paid_usd,
       ROUND(COALESCE(paid.net_paid, 0) - ai.ai_cost, 2)  AS margin_usd
FROM ai
JOIN 'data/customers.csv' c USING (customer_id)
LEFT JOIN paid USING (customer_id)
WHERE ai.ai_cost > COALESCE(paid.net_paid, 0)
ORDER BY margin_usd;
