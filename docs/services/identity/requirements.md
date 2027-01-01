# Identity Service requirements

What the Identity Service must do, written so each line can be tested. Where each feature comes from, and what was left out, is in "Identity scope" in section 4 of the [PRD](../../SmartCart%20PRD%20-%20Part%20A.docx).

The service is built in stages. A requirement is met only when its stage is finished and its tests pass. Progress is in the build tracker.

## What it is responsible for

Identity knows who a user is and which role they have. It registers accounts, signs users in and issues the token that other services trust.

It does not decide who may see an order, a store or a payout. Each service checks access to what it owns.

## Functional requirements

| ID | Requirement | Stage |
|---|---|---|
| ID-1 | `GET /health` returns `200` and `{"status": "ok"}` when the application is responding. It says nothing about the database or other services | 1 |
| ID-2 | A person can register an account, which gets the `customer` role. Naming a role is optional | 3 |
| ID-3 | A registration that asks for `customer` is accepted. One that asks for any other role is refused | 3 |
| ID-4 | The phone number is the login. Two accounts can never share one, even if both register at the same moment | 2, 3 |
| ID-5 | A phone number is accepted only as `+923` followed by nine digits, such as `+923001234567`. Any other form is refused, not converted | 3 |
| ID-6 | A user can sign in with their phone and password, and receives a signed JWT | 4 |
| ID-7 | Every account has exactly one role: customer, rider, picker, store manager, vendor or admin | 2 |
| ID-8 | Only an admin can change an account's role | 5 |

## Non-functional requirements

| ID | Requirement | Stage |
|---|---|---|
| ID-N1 | Configuration comes from environment variables starting with `IDENTITY_` | 1 |
| ID-N2 | The service refuses to start when a setting is invalid, and the error names the setting | 1 |
| ID-N3 | A setting has a default only if the default is safe. An essential one, such as the database address, has none and must be provided | Each stage that adds one |
| ID-N4 | `IDENTITY_LOG_LEVEL` sets how much the service logs: `DEBUG`, `INFO`, `WARNING` or `ERROR`. The default is `INFO` | 1 |
| ID-N5 | Secrets are never written in code or committed to Git | Every stage |
| ID-N6 | Passwords are stored only as hashes | 3 |
| ID-N7 | Identity has its own database, `identity_db`. No other service reads it | 2 |

## Not decided yet

These do not block the stages before them.

| Question | Needed before |
|---|---|
| The PRD's limits on name and password length, and its wording for sign-in errors | Stages 3 and 4 |
| How tokens are signed, and how long they last | Stage 4 |
| How the first admin is created | Stage 5 |
| Whether role changes belong in the audit trail | Stage 5 |
