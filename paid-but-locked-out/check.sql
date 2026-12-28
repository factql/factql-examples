-- Example date: Monday 21 December 2026.

\echo '1. First try: paid up, but the app is not open'
SELECT count(*)
FROM clinics c
WHERE c.app_access <> 'active'
  AND EXISTS (
    SELECT 1 FROM payments p
    WHERE p.clinic_id = c.clinic_id
      AND p.status = 'succeeded'
      AND p.covers_until >= DATE '2026-12-21'
  );

\echo '2. Who those rows really are'
SELECT c.app_access, r.refund_id IS NOT NULL AS refunded, count(*)
FROM clinics c
JOIN payments p USING (clinic_id)
LEFT JOIN refunds r USING (payment_id)
WHERE c.app_access <> 'active'
  AND p.status = 'succeeded'
  AND p.covers_until >= DATE '2026-12-21'
GROUP BY 1, 2 ORDER BY 3 DESC;

\echo '3. Paid, not refunded, locked out'
SELECT c.name, c.plan, p.amount_usd, p.paid_at
FROM clinics c
JOIN payments p USING (clinic_id)
WHERE c.app_access = 'locked'
  AND p.status = 'succeeded'
  AND p.covers_until >= DATE '2026-12-21'
  AND NOT EXISTS (SELECT 1 FROM refunds r WHERE r.payment_id = p.payment_id)
ORDER BY p.paid_at;

\echo '4. When it broke, and why'
SELECT error, count(*) AS events, min(received_at) AS first, max(received_at) AS last
FROM payment_events
WHERE result = 'failed'
GROUP BY error;

\echo '5. The other direction: open, but nobody is paying'
SELECT c.name, c.plan, c.access_until
FROM clinics c
WHERE c.app_access = 'active'
  AND NOT EXISTS (
    SELECT 1 FROM payments p
    WHERE p.clinic_id = COALESCE(c.billed_to_clinic_id, c.clinic_id)
      AND p.status = 'succeeded'
      AND p.covers_until >= DATE '2026-12-21'
  )
ORDER BY c.access_until;
