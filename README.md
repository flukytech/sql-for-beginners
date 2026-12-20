# SQL for Absolute Beginners: practice files

A small, made-up tea shop to practise SQL on. Pipalnook Tea, its customers and its orders are not real.

## Start

1. Click the green **Code** button, then **Codespaces**, then **Create codespace on main**. You need a GitHub account. Free personal accounts include a monthly amount of Codespaces time; stop the codespace when you finish.
2. In the terminal at the bottom, type:

   ```
   sqlite3 shop.db
   ```

3. Ask your first question:

   ```sql
   SELECT * FROM products;
   ```

4. To leave, type `.quit`

Already have SQLite on your own computer? Download `shop.db` and use the same commands there.

## The three tables

| Table | One row is | Columns |
|---|---|---|
| `products` (8 rows) | one thing the shop sells | `id`, `name`, `category`, `price` |
| `customers` (20 rows) | one customer | `id`, `name`, `city` |
| `orders` (566 rows) | one order in 2025 | `id`, `order_date`, `customer_id`, `product_id`, `quantity` |

Prices are in Indian rupees. Two customers have no city. That is on purpose.

## Changed something by mistake?

Make the shop new again:

```
python3 make_shop.py
```

## Files

- `shop.db`: the database
- `shop.sql`: the same shop as plain text
- `make_shop.py`: builds both files, the same way every time
