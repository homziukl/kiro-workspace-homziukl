# SQL Joins — Visual Reference

## Join Types

### INNER JOIN
Returns rows with matching values in both tables.
```sql
SELECT * FROM orders o
INNER JOIN customers c ON o.customer_id = c.id;
```
```
  A ∩ B    →  Only matching rows
```

### LEFT JOIN (LEFT OUTER JOIN)
Returns all rows from left table + matching from right.
```sql
SELECT * FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id;
```
```
  A (+ B∩A)  →  All from A, matching from B (NULL if no match)
```

### RIGHT JOIN (RIGHT OUTER JOIN)
Returns all rows from right table + matching from left.
```sql
SELECT * FROM orders o
RIGHT JOIN customers c ON o.customer_id = c.id;
```
```
  (A∩B +) B  →  All from B, matching from A (NULL if no match)
```

### FULL OUTER JOIN
Returns all rows from both tables.
```sql
SELECT * FROM customers c
FULL OUTER JOIN orders o ON c.id = o.customer_id;
```
```
  A ∪ B    →  All from both (NULL where no match)
```

### CROSS JOIN
Returns Cartesian product (every combination).
```sql
SELECT * FROM sizes CROSS JOIN colors;
```
```
  A × B    →  rows_A × rows_B total rows
```

### SELF JOIN
Table joined with itself.
```sql
SELECT e.name, m.name AS manager
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.id;
```

## Common Patterns

### Find unmatched (LEFT JOIN + NULL)
```sql
-- Customers with no orders
SELECT c.* FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id
WHERE o.id IS NULL;
```

### Multiple joins
```sql
SELECT o.id, c.name, p.title
FROM orders o
JOIN customers c ON o.customer_id = c.id
JOIN products p ON o.product_id = p.id;
```

### Aggregation with JOIN
```sql
SELECT c.name, COUNT(o.id) AS order_count, SUM(o.total) AS total_spent
FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id
GROUP BY c.name
HAVING COUNT(o.id) > 5;
```

## Performance Tips
- Index foreign key columns used in JOINs
- Use EXPLAIN ANALYZE to check query plan
- Prefer explicit JOIN syntax over WHERE-based joins
- Filter early (WHERE before JOIN when possible)
- Avoid SELECT * — specify needed columns
