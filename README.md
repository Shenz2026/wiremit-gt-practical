# Wiremit transfers service

A small REST API for USD transfers. I focused on backend correctness: money uses `Decimal` and is rounded to cents, transfer ownership is checked before insertion, and the database enforces core amount, status, and relationship constraints.

## Start the service

Requirements: Docker Desktop with Compose.

```sh
Copy-Item .env.example .env # PowerShell
# macOS/Linux: cp .env.example .env
docker compose up --build
```

The API is at <http://localhost:8000>; interactive API docs are at <http://localhost:8000/docs>. The database loads `schema.sql` and `sample_data.sql` the first time its volume is created. To reload the sample database after changing the SQL, run `docker compose down -v` and then start it again.

The `.env.example` password is only a local development value. Set `POSTGRES_PASSWORD` in your untracked `.env` for a non-local environment. `APP_PORT` changes the host port.

## Run tests

```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

Tests use an isolated in-memory SQLite database, so they do not need Docker or sample data. CI runs the same suite on pushes and pull requests.

## API examples

Create a transfer:

```sh
curl -X POST http://localhost:8000/transfers -H "Content-Type: application/json" -d '{"customerId":1,"recipientId":1,"amount":"100.00"}'
```

Other routes: `GET /health`, `GET /transfers/{id}`, `PATCH /transfers/{id}/cancel`, and `GET /customers/{id}/transfers?status=PENDING`.

## SQL queries

`queries.sql` contains the pending transfers older than an hour report, current-month per-customer totals, and the customers with no transfers query.

## Assumptions and next steps

- Fee is `max(3% of amount, USD 2.00)`, rounded half-up to the nearest cent. Inputs may have at most two decimal places.
- The sample is synthetic and uses relative timestamps so the old-pending query and current-month report remain demonstrable whenever the database is initialized.
- API validation errors use HTTP 400 as requested; a transfer in any state other than `PENDING` cannot be cancelled and returns 409.
- For production, I would add authentication/authorization, idempotency keys, structured logging, migrations, and concurrent cancellation protection, then run integration tests against PostgreSQL.

## 10-minute presentation checklist

1. Start with `docker compose up --build` and check `GET /health`.
2. Create a valid transfer, then submit an amount below USD 10 and show the 400 response.
3. Cancel the new pending transfer and fetch it to show `CANCELLED`.
4. Run each query in `queries.sql`; point out the overdue pending rows, month totals, and customer with no transfer.
5. Explain decimal fee handling and mention authentication/idempotency as the next improvement.
