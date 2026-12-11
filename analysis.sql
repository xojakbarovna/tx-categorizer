-- 1. Spending per category per month (money out only)
SELECT substr(date, 1, 7) AS month, category, SUM(-amount) AS spent
FROM transactions
WHERE amount < 0
GROUP BY month, category
ORDER BY month, spent DESC;

-- 2. Top 10 merchants by total spent (merchant = description minus city and PII tags)
SELECT merchant, COUNT(*) AS visits, SUM(-amount) AS spent
FROM transactions
WHERE amount < 0
GROUP BY merchant
ORDER BY spent DESC
LIMIT 10;

-- 3. Ten largest single payments
SELECT date, description, amount
FROM transactions
ORDER BY amount ASC
LIMIT 10;

-- 4. Busiest month by number of payments
SELECT substr(date, 1, 7) AS month, COUNT(*) AS payments
FROM transactions
WHERE amount < 0
GROUP BY month
ORDER BY payments DESC
LIMIT 1;
