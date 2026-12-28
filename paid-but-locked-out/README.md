# They paid, and the app locked them out

A made-up booking app for 200 clinics. Its payment webhook starts failing one Friday evening. Find who paid but lost access, when it broke, and who has access without paying.

```bash
createdb clinic
psql clinic -q -f clinic_billing.sql
psql clinic -f check.sql
```

PostgreSQL only, no account needed. All data is made up.

| Table | One row is |
|---|---|
| `clinics` | a customer: plan, whether the app is open for them, who pays for them |
| `payments` | a payment and the date it covers |
| `refunds` | a refund of one payment |
| `payment_events` | a webhook event we received, and whether our handler processed it |

To ask the same questions in plain English, connect the database to [FactQL](https://factql.ai/?ref=gh-paid-locked) with a read-only user.
