# Documentation index

This page lists every SmartCart document, both existing and planned. It also owns the rules for creating and maintaining them.

**Current stage:** building the Identity Service in small stages. Stage 1 is done: settings and a health check.

## Which source wins

1. **The original requirements PDF** decides what the project must do. It is not stored in this repository.
2. **Approved decisions** decide how we build it. They are ours, so never present them as original requirements.
3. **The product requirements document (PRD)** was written from the PDF and adds suggestions. Its Source column shows which is which. An added feature stays optional until it is approved.

## Existing documents

| Document | Owns |
|---|---|
| [Project README](../README.md) | Project introduction, capabilities and basic setup |
| [AGENTS.md](../AGENTS.md) | How coding agents work in this repository |
| This index | Documentation structure, responsibilities and rules |
| [Product requirements, Part A](SmartCart%20PRD%20-%20Part%20A.docx) | Product goals, user roles, requirements with their source, and acceptance criteria |
| [Identity requirements](services/identity/requirements.md) | What the Identity Service must do, and the stage that delivers each requirement |
| [Database schema](SCHEMA.md) | **Previous version, five services.** Tables, the reason for each column, and the build order |
| [Schema diagrams](schema-diagrams/) | **Previous version, five services.** Mermaid sources for that schema |
| [Order flow](order-flow.png) ([source](order-flow.mmd)) | **Previous version, five services.** Sequence of one order, from checkout to delivery |

The PRD was written before this structure existed and remains the detailed source for features, within the order above.

The three documents marked as previous versions describe the earlier User, Store, Order, Payment and Delivery services. They are kept unchanged as input for the nine-service schema. Do not take service names, boundaries or data ownership from them.

## Planned documents

Paths below are planned and do not exist yet, so they are not links. When you create one, move its row to the table above and link it.

### Architecture

Created in the architecture design stage, each one when its topic is being decided.

| Path in `docs/architecture/` | Owns |
|---|---|
| `overview.md` | Overall system, major components and high-level design |
| `service-boundaries.md` | What each service is and is not responsible for |
| `data-ownership.md` | Which service owns which data, database isolation, and rules for duplicating data |
| `service-interactions.md` | Service dependencies, communication patterns and cross-service workflows |
| `decisions/ADR-NNN-title.md` | One decision each: context, alternatives, decision, consequences, and when to reconsider |

The first three decision records planned are `ADR-001-monorepo.md`, `ADR-002-database-strategy.md` and `ADR-003-service-boundaries.md`. A decision record explains why a choice was made. The documents above it describe the architecture as it is now.

### Engineering standards

Created when a convention is agreed and about to be applied in code.

| Path in `docs/engineering/` | Owns |
|---|---|
| `coding-standards.md` | Python and FastAPI conventions, project organization, typing and dependency injection |
| `api-standards.md` | Endpoint design, request and response formats, errors, pagination and versioning |
| `database-standards.md` | ORM use, migrations, transactions, indexing and naming |
| `security-standards.md` | Authentication, authorization, passwords, secrets, validation and sensitive data |
| `testing-standards.md` | Unit, integration, contract and end-to-end testing |
| `observability-standards.md` | Logging, metrics, tracing, correlation IDs and health checks |

### Requirements

| Path in `docs/requirements/` | Owns | Created when |
|---|---|---|
| `assignment-traceability.md` | Which service covers each original requirement, and its status | The first service enters design |

### Infrastructure

Created when that infrastructure is being designed or built.

| Path in `docs/infrastructure/` | Owns |
|---|---|
| `local-development.md` | Running and working with the system locally |
| `deployment.md` | Deployment architecture and procedures |
| `messaging-and-events.md` | Messaging infrastructure, event conventions, schemas, versioning and delivery guarantees |

### Services

Each service gets its own folder when it enters design, before its code is written. Identity has its requirements, listed above. Its domain model and API documents come with the stages that need them. Its code goes in `services/<service>/` at the repository root.

| Path in `docs/services/<service>/` | Owns |
|---|---|
| `README.md` | Introduction, how to run it, and links to its other documents |
| `requirements.md` | Functional and non-functional requirements for this service |
| `domain-model.md` | Its concepts, entities, relationships and business rules |
| `api.md` | The API contract it exposes |
| `implementation-notes.md` | Constraints and decisions that fit none of the above |

#### Approved services

Approved on 2026-12-31: a monorepo holding nine independently deployable services, each with separate data ownership. They are implemented incrementally, not all at once.

| Service | Folder |
|---|---|
| Identity | `identity` |
| Catalog | `catalog` |
| Inventory | `inventory` |
| Cart & Pricing | `cart-pricing` |
| Order | `order` |
| Payment & Finance | `payment-finance` |
| Delivery | `delivery` |
| Notification | `notification` |
| Analytics & Read Model | `analytics` |

This section holds the decision until the architecture documents and decision records above are created. Ownership approved so far:

- **Identity:** user identity and authentication, in its own `identity_db`.
- **Catalog:** vendor and store information, and which vendor owns each product.
- **Inventory:** stock.

Services may share a PostgreSQL server, but none reads another's database. Each service enforces access to what it owns. The rest is decided when we reach each service.

## Documentation rules

1. **One owner per topic.** Each topic is explained in one document. Others link to it with a relative Markdown link.
2. **Check before creating.** Look for an existing document that already covers the topic, and extend it. Otherwise use the planned path that owns it.
3. **Create on need.** Create a document only when its stage above has arrived and there is real content for it. This rules out empty files, placeholders and empty folders.
4. **Stay in scope.** Content outside a document's "Owns" column goes in the document that owns it.
5. **Update the owner.** When information changes, change it in the owning document.
6. **Retire what is redundant.** Propose removing or merging a document that is no longer needed, and wait for approval.
7. **Keep this index current.** Update it in the same change that adds, moves or removes a document.
