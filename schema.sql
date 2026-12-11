DROP TABLE IF EXISTS transfers, recipients, customers;
2
3 CREATE TABLE customers (
4 id SERIAL PRIMARY KEY,
5 name TEXT NOT NULL);
7
8 CREATE TABLE recipients (
9 id SERIAL PRIMARY KEY,
10 customer_id INT NOT NULL REFERENCES customers(id),
11 name TEXT NOT NULL
12 );
13
14 CREATE TABLE transfers (
15 id SERIAL PRIMARY KEY,
16 customer_id INT NOT NULL REFERENCES customers(id),
17 recipient_id INT NOT NULL REFERENCES recipients(id),
18 amount NUMERIC(10, 2) NOT NULL CHECK (amount BETWEEN 10 AND 1000), -- 2 deci places and amount range 
19 fee NUMERIC(10, 2) NOT NULL CHECK (fee >= 2), -- check if fee equal or gretaer than the minimum of $2 
20 total NUMERIC(10, 2) NOT NULL CHECK (total = amount + fee), -- toatal is amount added with fee 
21 status TEXT NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'PAID', 'FAILED',
'CANCELLED')), -- transaction statuses
22 created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
23 );
24
25 INSERT INTO customers (name) VALUES ('Tendai Chipandu'), ('Chiedza Gomo'), ('Farai Mabika'), ('Rumbi Goko');
26 INSERT INTO recipients (customer_id, name) VALUES (1, 'Nyasha Mombe'), (1, 'Tafadzwa Butekwa'), (2,
'Sibusiso Bhobho'), (3, 'Kuda Mwenje');
27 INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at)
VALUES
28 (1, 1, 100.00, 3.00, 103.00, 'PAID', NOW() - INTERVAL '2 days'), -- 
29 (1, 2, 500.00, 15.00, 515.00, 'PAID', NOW() - INTERVAL '1 day'),
30 (1, 1, 50.00, 2.00, 52.00, 'PENDING', NOW() - INTERVAL '2 hours'),
31 (1, 2, 25.00, 2.00, 27.00, 'CANCELLED', NOW() - INTERVAL '3 days'),
32 (1, 1, 200.00, 6.00, 206.00, 'PAID', NOW() - INTERVAL '40 days'),
33 (2, 3, 1000.00, 30.00, 1030.00, 'PAID', NOW() - INTERVAL '4 days'),
34 (2, 3, 75.00, 2.25, 77.25, 'PENDING', NOW() - INTERVAL '90 minutes'),
35 (2, 3, 40.00, 2.00, 42.00, 'FAILED', NOW() - INTERVAL '5 days'),
36 (3, 4, 300.00, 9.00, 309.00, 'PAID', NOW() - INTERVAL '6 hours'),
37 (3, 4, 10.00, 2.00, 12.00, 'PENDING', NOW() - INTERVAL '10 minutes');