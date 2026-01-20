# Sakila Database Schema Documentation

## Connection Details

| Property | Value |
|----------|-------|
| Host | 127.0.0.1 |
| Port | 5433 |
| Database | sakila |
| User | sakila |
| Password | p_ssW0rd |
| PostgreSQL Version | 15.4 |

---

## Database Overview

The Sakila database is a sample database representing a DVD rental store. It includes:

- **15 Core Tables** (plus 6 payment partition tables)
- **7 Views** for reporting and denormalized access
- **10 Functions** for business logic
- **16 Triggers** for automatic timestamp updates and full-text indexing
- **13 Sequences** for auto-increment primary keys
- **1 Custom Enum Type** (`mpaa_rating`)

---

## Entity Relationship Summary

```
                                    +---------------+
                                    |    country    |
                                    +---------------+
                                           |
                                           v
+----------+     +----------+     +---------------+     +----------+
|  store   |<--->|  staff   |     |     city      |     | language |
+----------+     +----------+     +---------------+     +----------+
     |                |                  |                    |
     v                v                  v                    v
+----------+     +----------+     +---------------+     +----------+
| customer |---->| address  |<----|   (shared)    |     |   film   |
+----------+     +----------+     +---------------+     +----------+
     |                                                        |
     v                                                        v
+----------+     +----------+     +---------------+     +------------+
|  rental  |<--->| inventory|<--->|     film      |<--->| film_actor |
+----------+     +----------+     +---------------+     +------------+
     |                                   |                    |
     v                                   v                    v
+----------+                      +---------------+     +----------+
| payment  |                      | film_category |     |  actor   |
+----------+                      +---------------+     +----------+
                                         |
                                         v
                                  +---------------+
                                  |   category    |
                                  +---------------+
```

---

## Custom Types

### mpaa_rating (ENUM)

Motion Picture Association of America film rating system.

| Value | Description |
|-------|-------------|
| `G` | General Audiences |
| `PG` | Parental Guidance Suggested |
| `PG-13` | Parents Strongly Cautioned |
| `R` | Restricted |
| `NC-17` | Adults Only |

---

## Tables

### actor

Stores actor information.

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `actor_id` | INTEGER | NO | `nextval('actor_actor_id_seq')` | Primary key |
| `first_name` | VARCHAR(45) | NO | | Actor's first name |
| `last_name` | VARCHAR(45) | NO | | Actor's last name |
| `last_update` | TIMESTAMP | NO | `now()` | Last modification timestamp |

**Constraints:**
- `actor_pkey` - PRIMARY KEY (`actor_id`)

**Indexes:**
- `actor_pkey` - UNIQUE BTREE on (`actor_id`)
- `idx_actor_last_name` - BTREE on (`last_name`)

**Triggers:**
- `last_updated` - BEFORE UPDATE: Automatically updates `last_update`

**Row Count:** 200

---

### address

Stores address information for customers, staff, and stores.

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `address_id` | INTEGER | NO | `nextval('address_address_id_seq')` | Primary key |
| `address` | VARCHAR(50) | NO | | Street address line 1 |
| `address2` | VARCHAR(50) | YES | | Street address line 2 |
| `district` | VARCHAR(20) | NO | | District/Region |
| `city_id` | SMALLINT | NO | | Foreign key to city |
| `postal_code` | VARCHAR(10) | YES | | Postal/ZIP code |
| `phone` | VARCHAR(20) | NO | | Phone number |
| `last_update` | TIMESTAMP | NO | `now()` | Last modification timestamp |

**Constraints:**
- `address_pkey` - PRIMARY KEY (`address_id`)
- `address_city_id_fkey` - FOREIGN KEY (`city_id`) REFERENCES `city`(`city_id`)

**Indexes:**
- `address_pkey` - UNIQUE BTREE on (`address_id`)
- `idx_fk_city_id` - BTREE on (`city_id`)

**Triggers:**
- `last_updated` - BEFORE UPDATE: Automatically updates `last_update`

**Row Count:** 603

---

### category

Stores film category/genre information.

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `category_id` | INTEGER | NO | `nextval('category_category_id_seq')` | Primary key |
| `name` | VARCHAR(25) | NO | | Category name (e.g., Action, Comedy) |
| `last_update` | TIMESTAMP | NO | `now()` | Last modification timestamp |

**Constraints:**
- `category_pkey` - PRIMARY KEY (`category_id`)

**Indexes:**
- `category_pkey` - UNIQUE BTREE on (`category_id`)

**Triggers:**
- `last_updated` - BEFORE UPDATE: Automatically updates `last_update`

**Row Count:** 16

---

### city

Stores city names linked to countries.

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `city_id` | INTEGER | NO | `nextval('city_city_id_seq')` | Primary key |
| `city` | VARCHAR(50) | NO | | City name |
| `country_id` | SMALLINT | NO | | Foreign key to country |
| `last_update` | TIMESTAMP | NO | `now()` | Last modification timestamp |

**Constraints:**
- `city_pkey` - PRIMARY KEY (`city_id`)
- `city_country_id_fkey` - FOREIGN KEY (`country_id`) REFERENCES `country`(`country_id`)

**Indexes:**
- `city_pkey` - UNIQUE BTREE on (`city_id`)
- `idx_fk_country_id` - BTREE on (`country_id`)

**Triggers:**
- `last_updated` - BEFORE UPDATE: Automatically updates `last_update`

**Row Count:** 600

---

### country

Stores country names.

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `country_id` | INTEGER | NO | `nextval('country_country_id_seq')` | Primary key |
| `country` | VARCHAR(50) | NO | | Country name |
| `last_update` | TIMESTAMP | NO | `now()` | Last modification timestamp |

**Constraints:**
- `country_pkey` - PRIMARY KEY (`country_id`)

**Indexes:**
- `country_pkey` - UNIQUE BTREE on (`country_id`)

**Triggers:**
- `last_updated` - BEFORE UPDATE: Automatically updates `last_update`

**Row Count:** 109

---

### customer

Stores customer information.

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `customer_id` | INTEGER | NO | `nextval('customer_customer_id_seq')` | Primary key |
| `store_id` | SMALLINT | NO | | Home store (FK to store) |
| `first_name` | VARCHAR(45) | NO | | Customer's first name |
| `last_name` | VARCHAR(45) | NO | | Customer's last name |
| `email` | VARCHAR(50) | YES | | Email address |
| `address_id` | SMALLINT | NO | | Foreign key to address |
| `activebool` | BOOLEAN | NO | `true` | Active status (boolean) |
| `create_date` | DATE | NO | `('now'::text)::date` | Account creation date |
| `last_update` | TIMESTAMP | YES | `now()` | Last modification timestamp |
| `active` | INTEGER | YES | | Active status (integer, legacy) |

**Constraints:**
- `customer_pkey` - PRIMARY KEY (`customer_id`)
- `customer_address_id_fkey` - FOREIGN KEY (`address_id`) REFERENCES `address`(`address_id`)
- `customer_store_id_fkey` - FOREIGN KEY (`store_id`) REFERENCES `store`(`store_id`)

**Indexes:**
- `customer_pkey` - UNIQUE BTREE on (`customer_id`)
- `idx_fk_address_id` - BTREE on (`address_id`)
- `idx_fk_store_id` - BTREE on (`store_id`)
- `idx_last_name` - BTREE on (`last_name`)

**Triggers:**
- `last_updated` - BEFORE UPDATE: Automatically updates `last_update`

**Row Count:** 599

---

### film

Stores film/movie information.

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `film_id` | INTEGER | NO | `nextval('film_film_id_seq')` | Primary key |
| `title` | VARCHAR(255) | NO | | Film title |
| `description` | TEXT | YES | | Film synopsis/description |
| `release_year` | INTEGER | YES | | Year of release |
| `language_id` | SMALLINT | NO | | Primary language (FK to language) |
| `original_language_id` | SMALLINT | YES | | Original language (FK to language) |
| `rental_duration` | SMALLINT | NO | `3` | Rental duration in days |
| `rental_rate` | NUMERIC(4,2) | NO | `4.99` | Rental price |
| `length` | SMALLINT | YES | | Film duration in minutes |
| `replacement_cost` | NUMERIC(5,2) | NO | `19.99` | Replacement cost if lost/damaged |
| `rating` | mpaa_rating | YES | `'G'` | MPAA rating (G, PG, PG-13, R, NC-17) |
| `last_update` | TIMESTAMP | NO | `now()` | Last modification timestamp |
| `special_features` | TEXT[] | YES | | Array of special features |
| `fulltext` | TSVECTOR | NO | | Full-text search vector |

**Constraints:**
- `film_pkey` - PRIMARY KEY (`film_id`)
- `film_language_id_fkey` - FOREIGN KEY (`language_id`) REFERENCES `language`(`language_id`)
- `film_original_language_id_fkey` - FOREIGN KEY (`original_language_id`) REFERENCES `language`(`language_id`)

**Indexes:**
- `film_pkey` - UNIQUE BTREE on (`film_id`)
- `idx_fk_language_id` - BTREE on (`language_id`)
- `idx_fk_original_language_id` - BTREE on (`original_language_id`)
- `idx_title` - BTREE on (`title`)
- `film_fulltext_idx` - GiST on (`fulltext`) - for full-text search

**Triggers:**
- `film_fulltext_trigger` - BEFORE INSERT/UPDATE: Updates `fulltext` tsvector from `title` and `description`
- `last_updated` - BEFORE UPDATE: Automatically updates `last_update`

**Row Count:** 1000

**Notes:**
- `special_features` may contain: "Trailers", "Commentaries", "Deleted Scenes", "Behind the Scenes"
- Full-text search is enabled on `title` and `description` using English dictionary

---

### film_actor

Junction table linking films to actors (many-to-many).

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `actor_id` | SMALLINT | NO | | Foreign key to actor |
| `film_id` | SMALLINT | NO | | Foreign key to film |
| `last_update` | TIMESTAMP | NO | `now()` | Last modification timestamp |

**Constraints:**
- `film_actor_pkey` - PRIMARY KEY (`actor_id`, `film_id`)
- `film_actor_actor_id_fkey` - FOREIGN KEY (`actor_id`) REFERENCES `actor`(`actor_id`)
- `film_actor_film_id_fkey` - FOREIGN KEY (`film_id`) REFERENCES `film`(`film_id`)

**Indexes:**
- `film_actor_pkey` - UNIQUE BTREE on (`actor_id`, `film_id`)
- `idx_fk_film_id` - BTREE on (`film_id`)

**Triggers:**
- `last_updated` - BEFORE UPDATE: Automatically updates `last_update`

**Row Count:** 5462

---

### film_category

Junction table linking films to categories (many-to-many).

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `film_id` | SMALLINT | NO | | Foreign key to film |
| `category_id` | SMALLINT | NO | | Foreign key to category |
| `last_update` | TIMESTAMP | NO | `now()` | Last modification timestamp |

**Constraints:**
- `film_category_pkey` - PRIMARY KEY (`film_id`, `category_id`)
- `film_category_film_id_fkey` - FOREIGN KEY (`film_id`) REFERENCES `film`(`film_id`)
- `film_category_category_id_fkey` - FOREIGN KEY (`category_id`) REFERENCES `category`(`category_id`)

**Indexes:**
- `film_category_pkey` - UNIQUE BTREE on (`film_id`, `category_id`)

**Triggers:**
- `last_updated` - BEFORE UPDATE: Automatically updates `last_update`

**Row Count:** 1000

---

### inventory

Stores copies of films available at each store.

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `inventory_id` | INTEGER | NO | `nextval('inventory_inventory_id_seq')` | Primary key |
| `film_id` | SMALLINT | NO | | Foreign key to film |
| `store_id` | SMALLINT | NO | | Foreign key to store |
| `last_update` | TIMESTAMP | NO | `now()` | Last modification timestamp |

**Constraints:**
- `inventory_pkey` - PRIMARY KEY (`inventory_id`)
- `inventory_film_id_fkey` - FOREIGN KEY (`film_id`) REFERENCES `film`(`film_id`)
- `inventory_store_id_fkey` - FOREIGN KEY (`store_id`) REFERENCES `store`(`store_id`)

**Indexes:**
- `inventory_pkey` - UNIQUE BTREE on (`inventory_id`)
- `idx_store_id_film_id` - BTREE on (`store_id`, `film_id`)

**Triggers:**
- `last_updated` - BEFORE UPDATE: Automatically updates `last_update`

**Row Count:** 4581

---

### language

Stores language options for films.

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `language_id` | INTEGER | NO | `nextval('language_language_id_seq')` | Primary key |
| `name` | CHAR(20) | NO | | Language name |
| `last_update` | TIMESTAMP | NO | `now()` | Last modification timestamp |

**Constraints:**
- `language_pkey` - PRIMARY KEY (`language_id`)

**Indexes:**
- `language_pkey` - UNIQUE BTREE on (`language_id`)

**Triggers:**
- `last_updated` - BEFORE UPDATE: Automatically updates `last_update`

**Row Count:** 6

---

### payment

Stores customer payment transactions.

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `payment_id` | INTEGER | NO | `nextval('payment_payment_id_seq')` | Primary key |
| `customer_id` | SMALLINT | NO | | Foreign key to customer |
| `staff_id` | SMALLINT | NO | | Foreign key to staff |
| `rental_id` | INTEGER | NO | | Foreign key to rental |
| `amount` | NUMERIC(5,2) | NO | | Payment amount |
| `payment_date` | TIMESTAMP | NO | | Date/time of payment |

**Constraints:**
- `payment_pkey` - PRIMARY KEY (`payment_id`)
- `payment_customer_id_fkey` - FOREIGN KEY (`customer_id`) REFERENCES `customer`(`customer_id`)
- `payment_staff_id_fkey` - FOREIGN KEY (`staff_id`) REFERENCES `staff`(`staff_id`)
- `payment_rental_id_fkey` - FOREIGN KEY (`rental_id`) REFERENCES `rental`(`rental_id`)

**Indexes:**
- `payment_pkey` - UNIQUE BTREE on (`payment_id`)
- `idx_fk_customer_id` - BTREE on (`customer_id`)
- `idx_fk_staff_id` - BTREE on (`staff_id`)

**Row Count:** 16049

---

### payment_p2007_01 through payment_p2007_06

Partition tables for payment data by month (January-June 2007). These tables have the same structure as `payment` but are used for historical data partitioning.

| Table | Month | Row Count |
|-------|-------|-----------|
| `payment_p2007_01` | January 2007 | 0 |
| `payment_p2007_02` | February 2007 | 0 |
| `payment_p2007_03` | March 2007 | 0 |
| `payment_p2007_04` | April 2007 | 0 |
| `payment_p2007_05` | May 2007 | 0 |
| `payment_p2007_06` | June 2007 | 0 |

**Note:** These partition tables are currently empty. The main `payment` table contains all payment data.

---

### rental

Stores rental transactions.

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `rental_id` | INTEGER | NO | `nextval('rental_rental_id_seq')` | Primary key |
| `rental_date` | TIMESTAMP | NO | | Date/time of rental |
| `inventory_id` | INTEGER | NO | | Foreign key to inventory |
| `customer_id` | SMALLINT | NO | | Foreign key to customer |
| `return_date` | TIMESTAMP | YES | | Date/time of return (NULL if not returned) |
| `staff_id` | SMALLINT | NO | | Foreign key to staff |
| `last_update` | TIMESTAMP | NO | `now()` | Last modification timestamp |

**Constraints:**
- `rental_pkey` - PRIMARY KEY (`rental_id`)
- `rental_customer_id_fkey` - FOREIGN KEY (`customer_id`) REFERENCES `customer`(`customer_id`)
- `rental_inventory_id_fkey` - FOREIGN KEY (`inventory_id`) REFERENCES `inventory`(`inventory_id`)
- `rental_staff_id_fkey` - FOREIGN KEY (`staff_id`) REFERENCES `staff`(`staff_id`)

**Indexes:**
- `rental_pkey` - UNIQUE BTREE on (`rental_id`)
- `idx_fk_inventory_id` - BTREE on (`inventory_id`)
- `idx_unq_rental_rental_date_inventory_id_customer_id` - UNIQUE BTREE on (`rental_date`, `inventory_id`, `customer_id`)

**Triggers:**
- `last_updated` - BEFORE UPDATE: Automatically updates `last_update`

**Row Count:** 16044

**Notes:**
- The unique index on (`rental_date`, `inventory_id`, `customer_id`) prevents duplicate rentals
- `return_date` being NULL indicates the item is currently rented out

---

### staff

Stores employee/staff information.

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `staff_id` | INTEGER | NO | `nextval('staff_staff_id_seq')` | Primary key |
| `first_name` | VARCHAR(45) | NO | | Staff member's first name |
| `last_name` | VARCHAR(45) | NO | | Staff member's last name |
| `address_id` | SMALLINT | NO | | Foreign key to address |
| `email` | VARCHAR(50) | YES | | Email address |
| `store_id` | SMALLINT | NO | | Foreign key to store (work location) |
| `active` | BOOLEAN | NO | `true` | Employment status |
| `username` | VARCHAR(16) | NO | | Login username |
| `password` | VARCHAR(40) | YES | | Login password (hashed) |
| `last_update` | TIMESTAMP | NO | `now()` | Last modification timestamp |
| `picture` | BYTEA | YES | | Staff photo (binary data) |

**Constraints:**
- `staff_pkey` - PRIMARY KEY (`staff_id`)
- `staff_address_id_fkey` - FOREIGN KEY (`address_id`) REFERENCES `address`(`address_id`)
- `staff_store_id_fkey` - FOREIGN KEY (`store_id`) REFERENCES `store`(`store_id`)

**Indexes:**
- `staff_pkey` - UNIQUE BTREE on (`staff_id`)

**Triggers:**
- `last_updated` - BEFORE UPDATE: Automatically updates `last_update`

**Row Count:** 2

---

### store

Stores retail location information.

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `store_id` | INTEGER | NO | `nextval('store_store_id_seq')` | Primary key |
| `manager_staff_id` | SMALLINT | NO | | Store manager (FK to staff) |
| `address_id` | SMALLINT | NO | | Store location (FK to address) |
| `last_update` | TIMESTAMP | NO | `now()` | Last modification timestamp |

**Constraints:**
- `store_pkey` - PRIMARY KEY (`store_id`)
- `store_address_id_fkey` - FOREIGN KEY (`address_id`) REFERENCES `address`(`address_id`)
- `store_manager_staff_id_fkey` - FOREIGN KEY (`manager_staff_id`) REFERENCES `staff`(`staff_id`)

**Indexes:**
- `store_pkey` - UNIQUE BTREE on (`store_id`)
- `idx_unq_manager_staff_id` - UNIQUE BTREE on (`manager_staff_id`)

**Triggers:**
- `last_updated` - BEFORE UPDATE: Automatically updates `last_update`

**Row Count:** 2

**Notes:**
- Each store has exactly one manager (enforced by unique index on `manager_staff_id`)

---

## Views

### actor_info

Aggregated view of actors with their films grouped by category.

| Column | Type | Description |
|--------|------|-------------|
| `actor_id` | INTEGER | Actor identifier |
| `first_name` | VARCHAR(45) | Actor's first name |
| `last_name` | VARCHAR(45) | Actor's last name |
| `film_info` | TEXT | Comma-separated list of films by category |

**Definition:**
```sql
SELECT a.actor_id, a.first_name, a.last_name,
    group_concat(DISTINCT c.name || ': ' || (
        SELECT group_concat(f.title)
        FROM film f
        JOIN film_category fc ON f.film_id = fc.film_id
        JOIN film_actor fa ON f.film_id = fa.film_id
        WHERE fc.category_id = c.category_id AND fa.actor_id = a.actor_id
        GROUP BY fa.actor_id
    )) AS film_info
FROM actor a
LEFT JOIN film_actor fa ON a.actor_id = fa.actor_id
LEFT JOIN film_category fc ON fa.film_id = fc.film_id
LEFT JOIN category c ON fc.category_id = c.category_id
GROUP BY a.actor_id, a.first_name, a.last_name;
```

---

### customer_list

Denormalized view of customers with full address information.

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Customer ID |
| `name` | TEXT | Full name (first + last) |
| `address` | VARCHAR(50) | Street address |
| `zip code` | VARCHAR(10) | Postal code |
| `phone` | VARCHAR(20) | Phone number |
| `city` | VARCHAR(50) | City name |
| `country` | VARCHAR(50) | Country name |
| `notes` | TEXT | 'active' if active, empty otherwise |
| `sid` | SMALLINT | Store ID |

---

### film_list

Denormalized view of films with category and actor information.

| Column | Type | Description |
|--------|------|-------------|
| `fid` | INTEGER | Film ID |
| `title` | VARCHAR(255) | Film title |
| `description` | TEXT | Film description |
| `category` | VARCHAR(25) | Category name |
| `price` | NUMERIC(4,2) | Rental rate |
| `length` | SMALLINT | Duration in minutes |
| `rating` | mpaa_rating | MPAA rating |
| `actors` | TEXT | Comma-separated list of actors |

---

### nicer_but_slower_film_list

Same as `film_list` but with properly capitalized actor names (Title Case).

| Column | Type | Description |
|--------|------|-------------|
| `fid` | INTEGER | Film ID |
| `title` | VARCHAR(255) | Film title |
| `description` | TEXT | Film description |
| `category` | VARCHAR(25) | Category name |
| `price` | NUMERIC(4,2) | Rental rate |
| `length` | SMALLINT | Duration in minutes |
| `rating` | mpaa_rating | MPAA rating |
| `actors` | TEXT | Comma-separated list of actors (Title Case) |

**Note:** This view is slower due to string manipulation for proper name capitalization.

---

### sales_by_film_category

Aggregated sales totals by film category.

| Column | Type | Description |
|--------|------|-------------|
| `category` | VARCHAR(25) | Category name |
| `total_sales` | NUMERIC | Sum of payment amounts |

**Definition:**
```sql
SELECT c.name AS category, sum(p.amount) AS total_sales
FROM payment p
JOIN rental r ON p.rental_id = r.rental_id
JOIN inventory i ON r.inventory_id = i.inventory_id
JOIN film f ON i.film_id = f.film_id
JOIN film_category fc ON f.film_id = fc.film_id
JOIN category c ON fc.category_id = c.category_id
GROUP BY c.name
ORDER BY sum(p.amount) DESC;
```

---

### sales_by_store

Aggregated sales totals by store with manager information.

| Column | Type | Description |
|--------|------|-------------|
| `store` | TEXT | Store location (city, country) |
| `manager` | TEXT | Manager's full name |
| `total_sales` | NUMERIC | Sum of payment amounts |

---

### staff_list

Denormalized view of staff with full address information.

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Staff ID |
| `name` | TEXT | Full name (first + last) |
| `address` | VARCHAR(50) | Street address |
| `zip code` | VARCHAR(10) | Postal code |
| `phone` | VARCHAR(20) | Phone number |
| `city` | VARCHAR(50) | City name |
| `country` | VARCHAR(50) | Country name |
| `sid` | SMALLINT | Store ID |

---

## Functions

### last_updated()

**Returns:** `trigger`  
**Language:** PL/pgSQL

Trigger function that automatically sets `last_update` to the current timestamp before any UPDATE operation.

```sql
CREATE OR REPLACE FUNCTION public.last_updated()
 RETURNS trigger
 LANGUAGE plpgsql
AS $function$
BEGIN
    NEW.last_update = CURRENT_TIMESTAMP;
    RETURN NEW;
END
$function$
```

---

### inventory_in_stock(p_inventory_id INTEGER)

**Returns:** `BOOLEAN`  
**Language:** PL/pgSQL

Checks if a specific inventory item is currently in stock (not rented out).

**Parameters:**
- `p_inventory_id` - The inventory ID to check

**Returns:** `TRUE` if the item is available, `FALSE` if currently rented

**Logic:**
1. If no rental records exist for the item, returns TRUE
2. If any rental record has NULL return_date, returns FALSE
3. Otherwise returns TRUE

---

### inventory_held_by_customer(p_inventory_id INTEGER)

**Returns:** `INTEGER`  
**Language:** PL/pgSQL

Returns the customer_id of the customer currently holding an inventory item.

**Parameters:**
- `p_inventory_id` - The inventory ID to check

**Returns:** The customer_id or NULL if not rented

---

### film_in_stock(p_film_id INTEGER, p_store_id INTEGER)

**Returns:** `SETOF INTEGER`  
**Language:** SQL

Returns all inventory IDs for a specific film at a specific store that are currently in stock.

**Parameters:**
- `p_film_id` - The film ID to check
- `p_store_id` - The store ID to check

**Returns:** Set of inventory_id values that are available

```sql
SELECT inventory_id
FROM inventory
WHERE film_id = $1 AND store_id = $2
AND inventory_in_stock(inventory_id);
```

---

### film_not_in_stock(p_film_id INTEGER, p_store_id INTEGER)

**Returns:** `SETOF INTEGER`  
**Language:** SQL

Returns all inventory IDs for a specific film at a specific store that are currently rented out.

---

### get_customer_balance(p_customer_id INTEGER, p_effective_date TIMESTAMP)

**Returns:** `NUMERIC`  
**Language:** PL/pgSQL

Calculates the current balance for a customer as of a specific date.

**Parameters:**
- `p_customer_id` - The customer ID
- `p_effective_date` - Calculate balance as of this date

**Balance Calculation:**
1. Sum of rental fees for all previous rentals
2. Plus $1 for every day overdue on previous rentals
3. Plus replacement cost if film is more than 2x rental_duration overdue
4. Minus all payments made before the effective date

---

### rewards_report(min_monthly_purchases INTEGER, min_dollar_amount_purchased NUMERIC)

**Returns:** `SETOF customer`  
**Language:** PL/pgSQL

Returns customers eligible for rewards based on purchase thresholds.

**Parameters:**
- `min_monthly_purchases` - Minimum number of purchases in the last month
- `min_dollar_amount_purchased` - Minimum dollar amount spent

---

### last_day(TIMESTAMP)

**Returns:** `DATE`  
**Language:** SQL

Returns the last day of the month for a given date.

---

### group_concat(TEXT)

**Returns:** `TEXT`  
**Aggregate Function**

Custom aggregate function that concatenates text values with comma separation (similar to MySQL's GROUP_CONCAT).

---

### _group_concat(TEXT, TEXT)

**Returns:** `TEXT`  
**Language:** SQL

Helper function for the group_concat aggregate.

---

## Sequences

All sequences use BIGINT type and are owned by their respective table columns.

| Sequence Name | Used By | Current Usage |
|--------------|---------|---------------|
| `actor_actor_id_seq` | actor.actor_id | Auto-increment PK |
| `address_address_id_seq` | address.address_id | Auto-increment PK |
| `category_category_id_seq` | category.category_id | Auto-increment PK |
| `city_city_id_seq` | city.city_id | Auto-increment PK |
| `country_country_id_seq` | country.country_id | Auto-increment PK |
| `customer_customer_id_seq` | customer.customer_id | Auto-increment PK |
| `film_film_id_seq` | film.film_id | Auto-increment PK |
| `inventory_inventory_id_seq` | inventory.inventory_id | Auto-increment PK |
| `language_language_id_seq` | language.language_id | Auto-increment PK |
| `payment_payment_id_seq` | payment.payment_id | Auto-increment PK |
| `rental_rental_id_seq` | rental.rental_id | Auto-increment PK |
| `staff_staff_id_seq` | staff.staff_id | Auto-increment PK |
| `store_store_id_seq` | store.store_id | Auto-increment PK |

---

## Triggers Summary

| Trigger Name | Table | Event | Action |
|-------------|-------|-------|--------|
| `last_updated` | actor | BEFORE UPDATE | Updates `last_update` to current timestamp |
| `last_updated` | address | BEFORE UPDATE | Updates `last_update` to current timestamp |
| `last_updated` | category | BEFORE UPDATE | Updates `last_update` to current timestamp |
| `last_updated` | city | BEFORE UPDATE | Updates `last_update` to current timestamp |
| `last_updated` | country | BEFORE UPDATE | Updates `last_update` to current timestamp |
| `last_updated` | customer | BEFORE UPDATE | Updates `last_update` to current timestamp |
| `last_updated` | film | BEFORE UPDATE | Updates `last_update` to current timestamp |
| `film_fulltext_trigger` | film | BEFORE INSERT/UPDATE | Updates `fulltext` tsvector |
| `last_updated` | film_actor | BEFORE UPDATE | Updates `last_update` to current timestamp |
| `last_updated` | film_category | BEFORE UPDATE | Updates `last_update` to current timestamp |
| `last_updated` | inventory | BEFORE UPDATE | Updates `last_update` to current timestamp |
| `last_updated` | language | BEFORE UPDATE | Updates `last_update` to current timestamp |
| `last_updated` | rental | BEFORE UPDATE | Updates `last_update` to current timestamp |
| `last_updated` | staff | BEFORE UPDATE | Updates `last_update` to current timestamp |
| `last_updated` | store | BEFORE UPDATE | Updates `last_update` to current timestamp |

---

## Data Statistics Summary

| Table | Row Count | Description |
|-------|-----------|-------------|
| actor | 200 | Movie actors |
| address | 603 | Physical addresses |
| category | 16 | Film categories/genres |
| city | 600 | Cities |
| country | 109 | Countries |
| customer | 599 | Registered customers |
| film | 1,000 | Movies in catalog |
| film_actor | 5,462 | Film-to-actor mappings |
| film_category | 1,000 | Film-to-category mappings |
| inventory | 4,581 | Physical copies of films |
| language | 6 | Available languages |
| payment | 16,049 | Payment transactions |
| rental | 16,044 | Rental transactions |
| staff | 2 | Employees |
| store | 2 | Retail locations |

---

## Common Query Patterns

### Find films by actor name
```sql
SELECT f.title, f.description, f.rating
FROM film f
JOIN film_actor fa ON f.film_id = fa.film_id
JOIN actor a ON fa.actor_id = a.actor_id
WHERE a.last_name = 'SMITH';
```

### Check inventory availability
```sql
SELECT * FROM film_in_stock(1, 1);  -- film_id=1, store_id=1
```

### Get customer balance
```sql
SELECT get_customer_balance(1, NOW());  -- customer_id=1
```

### Full-text search for films
```sql
SELECT title, description
FROM film
WHERE fulltext @@ to_tsquery('english', 'action & adventure');
```

### Sales report by category
```sql
SELECT * FROM sales_by_film_category;
```

---

## Performance Considerations

1. **Indexed Foreign Keys**: All foreign key columns have indexes for efficient joins
2. **Full-Text Search**: The `film` table has a GiST index on `fulltext` for fast text searches
3. **Unique Constraints**: Unique indexes prevent duplicate rentals and ensure one manager per store
4. **Automatic Timestamps**: Triggers maintain `last_update` columns without application logic
5. **Payment Partitioning**: Historical payment data can be partitioned by month using `payment_p2007_*` tables
