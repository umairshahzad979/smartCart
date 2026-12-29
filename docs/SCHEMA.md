# SmartCart database schema: two-week version
Five PostgreSQL databases, one per service, holding only what the original requirements ask for in Part A. "Required by" gives the section number of the requirement behind each table.

## How the databases relate

- **Inside one database: a foreign key.** PostgreSQL refuses an `order_items` row whose order does not exist.
- **Between databases: only an ID.** `orders.customer_id` holds a user's ID, but PostgreSQL cannot check it, because `users` is in another database.

```mermaid
flowchart LR
    U[("User<br/>users")]
    S[("Store<br/>stores, products, stock")]
    O[("Order<br/>orders, order_items")]
    P[("Payment<br/>payments, ledger")]
    D[("Delivery<br/>deliveries, offers")]
    O -. "customer_id, rider_id" .-> U
    O -. "store_id, product_id, vendor_id" .-> S
    S -. "reservations.order_id" .-> O
    P -. "payments.order_id" .-> O
    D -. "deliveries.order_id" .-> O
    P -. "customer_id, owner_id" .-> U
    D -. "riders.user_id" .-> U
    U -. "store_id, vendor_id" .-> S
```

## Build order

Create tables only when you reach that step.

| Step | Tables | What works at the end |
|---|---|---|
| 1 | `users` | Register, sign in, roles |
| 2 | `cities`, `stores`, `vendors`, `products`, `stock`, `stock_changes`, `audit_log` | Vendors sell, customers browse |
| 3 | `cart_items`, `orders`, `order_items`, `order_status_history`, `reservations` | Checkout with no overselling |
| 4 | `payments`, `gateway_webhooks`, `accounts`, `ledger_transactions`, `ledger_entries`, `refunds` | Paying, cancelling and refunding, run by Temporal |
| 5 | `outbox`, `processed_events` | Events through Kafka |
| 6 | `riders`, `deliveries`, `offers` | An order reaches the customer |
| 7 | `coupons`, `coupon_uses`, `cashback_rules`, `payouts`, `reconciliation_issues` | Promotions, payouts, reconciliation |

Steps 1 to 6 give one complete order from checkout to delivery. If time runs short, it runs short in step 7, not in the middle of an order.

**Reading the tables:** a column is required unless its rule says Optional. An arrow (→) shows what an ID points to. All money columns hold whole paisa, so a `price` of 20000 means Rs 200.

**Reading the diagrams:** only keys and IDs are shown.

| Symbol | Meaning |
|---|---|
| Arrow in the first diagram | This service stores an ID that belongs to the service it points to. There is no foreign key |
| Line in the other diagrams | A real foreign key inside one database |
| Two bars at the end of a line | Exactly one |
| Circle and bar | None or one |
| Circle and three-way fork | None, one or many |
| PK, FK, UK | Primary key, foreign key, unique |

## 1. User service (`user_db`)

```mermaid
erDiagram
    users {
        uuid id PK
        text phone UK
        uuid store_id  "ID from Store"
        uuid vendor_id  "ID from Store"
    }
```



### `users`
One row per person, whatever their role. *Required by: 1, user registration and role-based access.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `full_name` | text |  | Shown to staff and riders |
| `phone` | text | Unique | What people sign in with |
| `password_hash` | text |  | Proves the password without storing it |
| `role` | text | Starts as customer | Decides what the person may see and change |
| `store_id` | uuid | → Store service, ID only; Optional | Which store a picker or manager works at |
| `vendor_id` | uuid | → Store service, ID only; Optional | Which vendor a vendor user acts for |
| `created_at` | date and time |  | When the row was added |

**The database also checks:**
- Only the six roles are allowed
- Pickers and store managers must have a store, and nobody else has one
- Vendor users must have a vendor, and nobody else has one

## 2. Store service (`store_db`)

```mermaid
erDiagram
    cities ||--o{ stores : "city_id"
    vendors ||--o{ products : "vendor_id"
    stores ||--o{ stock : "store_id"
    products ||--o{ stock : "product_id"
    products ||--o{ reservations : "product_id"
    stores ||--o{ reservations : "store_id"
    stores ||--o{ stock_changes : "store_id"
    products ||--o{ stock_changes : "product_id"
    cities {
        uuid id PK
        text name UK
    }
    stores {
        uuid id PK
        uuid city_id FK
    }
    vendors {
        uuid id PK
        text business_name UK
    }
    products {
        uuid id PK
        uuid vendor_id FK
    }
    stock {
        uuid store_id PK, FK
        uuid product_id PK, FK
    }
    reservations {
        uuid order_id PK "ID from Order"
        uuid product_id PK, FK
        uuid store_id FK
    }
    stock_changes {
        uuid id PK
        uuid store_id FK
        uuid product_id FK
        uuid changed_by  "ID from User"
        text request_key UK
    }
```

Shared tables also in this database: `audit_log`, `outbox`. See section 6.

### `cities`
Where SmartCart operates. *Required by: 1, city management.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `name` | text | Unique | Shown when choosing a city |

### `stores`
The dark stores. *Required by: 1, opening hours and delivery radius per store.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `city_id` | uuid | → `cities` | Which city it is in |
| `name` | text |  | Shown to staff |
| `location` | map point |  | PostGIS uses it to find the customer's serving store |
| `radius_km` | numeric |  | How far the store delivers |
| `opens_at` | time |  | No orders before this |
| `closes_at` | time |  | No orders after this |

**The database also checks:**
- A store name is unique within its city
- The radius is above zero

### `vendors`
The businesses that sell products. *Required by: 1, vendor onboarding.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `business_name` | text | Unique | Shown to customers and admins |
| `created_at` | date and time |  | When the row was added |

### `products`
What vendors sell. *Required by: 1, each vendor owns its products and prices.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `vendor_id` | uuid | → `vendors` | Who owns it. Blocks other vendors from editing it |
| `name` | text |  | Shown to customers |
| `price` | whole number |  | Current price, in whole paisa |
| `is_active` | boolean | Starts as true | Stops selling it without deleting it, because old orders refer to it |
| `created_at` | date and time |  | When the row was added |

**The database also checks:**
- The price is above zero

### `stock`
How many units of a product a store has. *Required by: 2, stock never goes below zero.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `store_id` | uuid | Part of primary key; → `stores` | Which store |
| `product_id` | uuid | Part of primary key; → `products` | Which product |
| `on_hand` | integer | Starts as 0 | Units on the shelf |
| `reserved` | integer | Starts as 0 | Units promised to orders. What can be sold is `on_hand - reserved` |

**The database also checks:**
- Never promise more than the shelf holds. This stops overselling

### `reservations`
Stock held for an order, one row per product. *Required by: 2, reserve at checkout and release if unpaid.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `order_id` | uuid | Part of primary key; → Order service, ID only | The order it is for |
| `product_id` | uuid | Part of primary key; → `products` | Which product. With `order_id`, a repeated request cannot reserve twice |
| `store_id` | uuid | → `stores` | Which store holds it |
| `quantity` | integer |  | How many units to give back if it is released |
| `status` | text | Starts as active | Held, given back, or gone with the order |
| `created_at` | date and time |  | When the row was added |

**The database also checks:**
- At least one unit
- Only these three states

### `stock_changes`
The history behind every change to `on_hand`. *Required by: 2, restocks, returns and damaged goods.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `store_id` | uuid | → `stores` | Which store |
| `product_id` | uuid | → `products` | Which product |
| `type` | text |  | Why the number changed |
| `quantity_change` | integer |  | Units added, or removed if negative |
| `changed_by` | uuid | → User service, ID only; Optional | The vendor or store manager. Empty when an order did it |
| `request_key` | text | Unique | The same request sent twice changes stock once |
| `created_at` | date and time |  | When the row was added |

**The database also checks:**
- Only these types

## 3. Order service (`order_db`)

```mermaid
erDiagram
    orders ||--o{ order_items : "order_id"
    orders ||--o{ order_status_history : "order_id"
    orders ||--o| coupon_uses : "order_id"
    coupons ||--o{ coupon_uses : "coupon_id"
    cart_items {
        uuid customer_id PK "ID from User"
        uuid product_id PK "ID from Store"
    }
    coupons {
        uuid id PK
        text code UK
    }
    orders {
        uuid id PK
        uuid customer_id  "ID from User"
        uuid store_id  "ID from Store"
        uuid rider_id  "ID from User"
    }
    order_items {
        uuid order_id PK, FK
        uuid product_id PK "ID from Store"
        uuid vendor_id  "ID from Store"
    }
    order_status_history {
        uuid id PK
        uuid order_id FK
        uuid changed_by  "ID from User"
    }
    coupon_uses {
        uuid order_id PK, FK
        uuid coupon_id FK
        uuid customer_id  "ID from User"
    }
    cashback_rules {
        uuid id PK
    }
```

Shared tables also in this database: `outbox`, `processed_events`. See section 6.

### `cart_items`
What is in each customer's cart. The price is read at checkout. *Required by: Business Goals, carts must be durable.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `customer_id` | uuid | Part of primary key; → User service, ID only | Whose cart it is |
| `product_id` | uuid | Part of primary key; → Store service, ID only | Which product |
| `quantity` | integer |  | How many |

**The database also checks:**
- At least one unit

### `coupons`
Discount codes. *Required by: 6, global and per-user limits.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `code` | text | Unique | What the customer types |
| `discount_type` | text |  | A fixed amount or a percentage |
| `discount_value` | whole number |  | Paisa for a fixed amount, or 1 to 100 for a percentage |
| `total_limit` | integer |  | Most uses overall, such as the first 1,000 |
| `per_customer_limit` | integer | Starts as 1 | Most uses for one person |
| `used_count` | integer | Starts as 0 | Uses so far. Kept here so the limit is checked on one row |
| `ends_at` | date and time |  | When it stops working |

**The database also checks:**
- Only these two types
- Above zero, and a percentage is at most 100
- The limit holds even when many people use it at once

### `orders`
One row per order. *Required by: 3, order workflow.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `customer_id` | uuid | → User service, ID only | Who ordered. People see only their own orders |
| `store_id` | uuid | → Store service, ID only | Which store packs it. Pickers see only their own store |
| `status` | text | Starts as reserved | Where the order is in the workflow |
| `payment_method` | text |  | Card, wallet or cash. Cash skips the payment wait |
| `delivery_address` | text |  | Where the rider goes |
| `delivery_lat` | numeric |  | Finds the serving store and the route |
| `delivery_lng` | numeric |  | Finds the serving store and the route |
| `items_total` | whole number |  | Sum of the items |
| `discount` | whole number | Starts as 0 | What the coupon took off |
| `delivery_fee` | whole number |  | The dynamic fee, fixed at checkout |
| `total` | whole number |  | What the customer pays |
| `rider_id` | uuid | → User service, ID only; Optional | Who delivers it. Only this rider can update it |
| `request_key` | text |  | Sent by the app, so a double tap creates one order |
| `created_at` | date and time |  | When the row was added |

**The database also checks:**
- The same checkout sent twice creates one order
- Only the workflow's states
- Only the three methods
- The total always adds up

### `order_items`
What was bought, as it was at that moment. *Required by: 1, price changes never affect placed orders; 3, partial fulfilment.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `order_id` | uuid | Part of primary key; → `orders` | Which order |
| `product_id` | uuid | Part of primary key; → Store service, ID only | Which product |
| `vendor_id` | uuid | → Store service, ID only | Who gets paid for it |
| `product_name` | text |  | Copied, so a renamed product does not change old orders |
| `unit_price` | whole number |  | Copied, so a new price does not change old orders |
| `quantity` | integer |  | How many were ordered |
| `picked_quantity` | integer | Optional | How many the picker found. Also gives the out-of-stock rate |

**The database also checks:**
- Both are above zero
- Cannot pick more than was ordered

### `order_status_history`
Every status an order has had. *Required by: 3, status visibility; 8, average delivery time.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `order_id` | uuid | → `orders` | Which order |
| `status` | text |  | The status it moved to |
| `changed_by` | uuid | → User service, ID only; Optional | Who did it. Empty when the workflow did |
| `created_at` | date and time |  | When the row was added |

### `coupon_uses`
Who used which coupon. *Required by: 6, per-user limits.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `order_id` | uuid | Primary key; → `orders` | One coupon per order |
| `coupon_id` | uuid | → `coupons` | Which coupon |
| `customer_id` | uuid | → User service, ID only | Counted against their limit |

### `cashback_rules`
Money back into the wallet after delivery. *Required by: 6, cashback rules.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `percentage` | integer |  | Share of the order given back |
| `cap` | whole number |  | Most that one order can earn |
| `is_active` | boolean | Starts as true | Turns the rule on or off |

**The database also checks:**
- Sensible amounts only

## 4. Payment service (`payment_db`)

```mermaid
erDiagram
    ledger_transactions ||--o{ ledger_entries : "transaction_id"
    accounts ||--o{ ledger_entries : "account_id"
    payments ||--o{ refunds : "payment_id"
    accounts ||--o{ payouts : "account_id"
    payments {
        uuid id PK
        uuid order_id  "ID from Order"
        uuid customer_id  "ID from User"
        text attempt_key UK
        text gateway_ref UK
    }
    gateway_webhooks {
        text gateway_event_id PK
    }
    accounts {
        uuid id PK
        uuid owner_id  "ID from User or Store"
    }
    ledger_transactions {
        uuid id PK
        uuid order_id  "ID from Order"
        text reference_key UK
    }
    ledger_entries {
        uuid id PK
        uuid transaction_id FK
        uuid account_id FK
    }
    refunds {
        uuid id PK
        uuid payment_id FK
        text request_key UK
    }
    payouts {
        uuid id PK
        uuid account_id FK
    }
    reconciliation_issues {
        uuid id PK
    }
```

Shared tables also in this database: `outbox`. See section 6.

### `payments`
One row per attempt to pay. *Required by: 4, three payment methods and no double charge.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `order_id` | uuid | → Order service, ID only; Optional | Which order. Empty for a wallet top-up |
| `customer_id` | uuid | → User service, ID only | Who is paying |
| `method` | text |  | Card, wallet or cash |
| `amount` | whole number |  | How much was held |
| `captured_amount` | whole number | Optional | How much was really taken. Less if an item was missing |
| `status` | text | Starts as pending | Where the payment is in its life |
| `attempt_key` | text | Unique | The same attempt sent twice charges once |
| `gateway_ref` | text | Unique; Optional | The gateway's own ID. Matches webhooks and reconciliation |
| `created_at` | date and time |  | When the row was added |

**The database also checks:**
- Only the three methods
- Only these states
- Never take more than was held
- Money can be taken only once per order

### `gateway_webhooks`
Every message from the simulated gateway. *Required by: 4, duplicate, late and out-of-order webhooks.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `gateway_event_id` | text | Primary key | The gateway's ID for the message. A repeat is refused |
| `gateway_ref` | text |  | Which payment it is about |
| `event_type` | text |  | Such as authorized or failed |
| `payload` | jsonb |  | The original message, for investigating problems |
| `received_at` | date and time |  | When it arrived |
| `processed_at` | date and time | Optional | Empty until handled, so a crash does not lose it |

### `accounts`
Every place money can sit. *Required by: 4, wallet, vendor payouts, rider earnings and cash on delivery.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `owner_type` | text |  | Customer, rider, vendor or SmartCart |
| `owner_id` | uuid | → User or Store service, ID only; Optional | The user, or the vendor from Store. Empty for SmartCart |
| `kind` | text |  | What the money is, such as wallet, earnings or cash owed |
| `balance` | whole number | Starts as 0 | Current balance, updated together with the ledger |

**The database also checks:**
- Only these owners
- One account of each kind per owner
- A wallet can never go below zero

### `ledger_transactions`
One money movement. *Required by: 4, double-entry ledger.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `type` | text |  | Payment, refund, cashback, payout and so on |
| `order_id` | uuid | → Order service, ID only; Optional | The order behind it |
| `reference_key` | text | Unique | The same movement cannot be recorded twice |
| `created_at` | date and time |  | When the row was added |

### `ledger_entries`
The two or more sides of each movement. Never edited or deleted. *Required by: 4, balanced debits and credits.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `transaction_id` | uuid | → `ledger_transactions` | Which movement it belongs to |
| `account_id` | uuid | → `accounts` | Which account changed |
| `debit` | whole number | Starts as 0 | Amount on the debit side |
| `credit` | whole number | Starts as 0 | Amount on the credit side |

**The database also checks:**
- Each entry is a debit or a credit, never both

### `refunds`
Money going back to a customer. *Required by: 4, refunds.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `payment_id` | uuid | → `payments` | Which payment is being refunded |
| `amount` | whole number |  | How much. It can be part of the payment |
| `status` | text | Starts as pending | Shows whether the money has gone back |
| `request_key` | text | Unique | The same refund sent twice pays once |
| `created_at` | date and time |  | When the row was added |

**The database also checks:**
- Above zero
- Only these states

### `payouts`
Payments to vendors and riders. *Required by: 4, no payout may be made twice.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `account_id` | uuid | → `accounts` | Whose earnings are being paid |
| `period_start` | date |  | First day covered |
| `period_end` | date |  | Last day covered |
| `amount` | whole number |  | How much is paid |
| `status` | text | Starts as pending | Whether it has been paid |
| `created_at` | date and time |  | When the row was added |

**The database also checks:**
- Nobody is paid twice for the same period
- Sensible dates and amount
- Only these states

### `reconciliation_issues`
Differences between our records and the gateway's. *Required by: 4, flag mismatches.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `gateway_ref` | text |  | Which payment differs |
| `our_amount` | whole number | Optional | What we recorded. Empty if we have no record |
| `gateway_amount` | whole number | Optional | What the gateway recorded. Empty if it has no record |
| `created_at` | date and time |  | When the row was added |

## 5. Delivery service (`delivery_db`)

```mermaid
erDiagram
    riders |o--o{ deliveries : "rider_id"
    deliveries ||--o{ offers : "order_id"
    riders ||--o{ offers : "rider_id"
    riders {
        uuid user_id PK "ID from User"
    }
    deliveries {
        uuid order_id PK "ID from Order"
        uuid store_id  "ID from Store"
        uuid rider_id FK
    }
    offers {
        uuid id PK
        uuid order_id FK
        uuid rider_id FK
    }
```

Shared tables also in this database: `outbox`, `processed_events`. See section 6.

### `riders`
Whether each rider can take an order now. *Required by: 5, online and offline.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `user_id` | uuid | Primary key; → User service, ID only | Same ID as in User |
| `status` | text | Starts as offline | Only available riders get offers |
| `last_seen_at` | date and time | Optional | No update for a while means offline |

**The database also checks:**
- Only these states

### `deliveries`
One row per packed order. *Required by: 5, nearest rider and batching.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `order_id` | uuid | Primary key; → Order service, ID only | Which order. The key, so it cannot be sent out twice |
| `store_id` | uuid | → Store service, ID only | Orders from the same store can be carried together |
| `pickup_lat` | numeric |  | Finds the nearest rider to the store |
| `pickup_lng` | numeric |  | Finds the nearest rider to the store |
| `dropoff_lat` | numeric |  | Shows whether two drop-offs are close together |
| `dropoff_lng` | numeric |  | Shows whether two drop-offs are close together |
| `rider_id` | uuid | → `riders`; Optional | Who has it. Empty while searching |
| `status` | text | Starts as searching | Where the delivery is in its life |
| `created_at` | date and time |  | When the row was added |

**The database also checks:**
- Only these states
- A delivery on its way always has a rider

### `offers`
Each time a delivery is offered to a rider. *Required by: 5, reassign on reject or timeout.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `order_id` | uuid | → `deliveries` | Which delivery |
| `rider_id` | uuid | → `riders` | Who was asked. Also stops us asking the same rider again |
| `status` | text | Starts as pending | What the rider answered |
| `expires_at` | date and time |  | When the offer moves to the next rider |
| `created_at` | date and time |  | When the row was added |

**The database also checks:**
- Only these answers
- A delivery is offered to one rider at a time
- A rider gets one offer at a time

## 6. Shared tables

The same table design, copied into each service that needs it. They are not shared between databases.

### `audit_log`
Who changed what. Rows are only ever added. *Required by: 1, audit trail for catalog, price and operational changes.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | Identifies the row, and is safe to share with other services |
| `actor_id` | uuid | → User service, ID only | Who made the change |
| `action` | text |  | What they did, such as `price.changed` |
| `entity_id` | uuid |  | Which row was changed |
| `old_value` | jsonb | Optional | The value before. Empty when something is created |
| `new_value` | jsonb |  | The value after |
| `created_at` | date and time |  | When the row was added |

### `outbox`
Events waiting to go to Kafka, saved together with the change they describe. *Required by: 7, no lost or phantom events.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `id` | uuid | Primary key | The event ID. Consumers use it to spot repeats |
| `event_type` | text |  | Such as `order.confirmed` |
| `entity_id` | uuid |  | What the event is about. Used as the Kafka key, so events for one order stay in order |
| `data` | jsonb |  | The event itself. Its format version is kept in Schema Registry |
| `trace_id` | text | Optional | Follows one order across services |
| `created_at` | date and time |  | When the row was added |
| `published_at` | date and time | Optional | Empty until it has been sent |

### `processed_events`
Events already handled, so a repeat does nothing. *Required by: 7, avoid double-processing.*

| Column | Type | Rule | Why we need it |
|---|---|---|---|
| `event_id` | uuid | Primary key | The ID from the sender's outbox |
| `processed_at` | date and time |  | When it was handled |

## 7. What the database cannot check for you

| Rule | How your code handles it |
|---|---|
| Debits equal credits | Add up the entries before saving, all in one transaction |
| Coupon limit per customer | Lock the coupon row, count that customer's uses, then add one |
| A rider never has two conflicting orders | Lock the rider's row before assigning |
| An order only moves to an allowed next status | The workflow decides |
| Refunds never exceed the payment | Lock the payment row and add up its refunds first |

## 8. Kept outside PostgreSQL

| Data | Where |
|---|---|
| Rider positions | Redis, because they change every few seconds |
| Order history, live dashboard, store status, the six metrics | MongoDB, built from events |
| The timer on unpaid reservations | Temporal, in Order's workflow |
| Messages that keep failing | A dead-letter topic in Kafka |
| Base delivery fee and its maximum | A settings file |

## 9. Cut because the original requirements do not ask for it

Phone codes and password reset, signing out other devices, product categories, SKUs and units, announced vendor deliveries, recounts, picker claims, delivery codes, failed-delivery returns, problem reports with photos, cash hand-ins, platform commission.

One rule also changed: **vendors can change stock**, because the requirements say vendors manage their products, prices and stock.
