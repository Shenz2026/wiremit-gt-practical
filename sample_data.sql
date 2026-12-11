INSERT INTO customers (id, name, email) VALUES
 (1, 'Tariro Moyo', 'tariro@example.test'),
 (2, 'Kuda Ndlovu', 'kuda@example.test'),
 (3, 'Rudo Chirwa', 'rudo@example.test')
ON CONFLICT (id) DO NOTHING;

INSERT INTO recipients (id, customer_id, name, email) VALUES
 (1, 1, 'Munashe Moyo', 'munashe@example.test'),
 (2, 1, 'Nyasha Dube', 'nyasha@example.test'),
 (3, 2, 'Tendai Ndlovu', 'tendai@example.test'),
 (4, 2, 'Farai Chuma', 'farai@example.test')
ON CONFLICT (id) DO NOTHING;

INSERT INTO transfers (id, customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
 (1, 1, 1, 10.00, 2.00, 12.00, 'PENDING', NOW() - INTERVAL '3 hours'),
 (2, 1, 2, 50.00, 2.00, 52.00, 'PAID', NOW() - INTERVAL '2 days'),
 (3, 1, 1, 66.67, 2.00, 68.67, 'FAILED', NOW() - INTERVAL '5 days'),
 (4, 1, 2, 100.00, 3.00, 103.00, 'CANCELLED', NOW() - INTERVAL '10 days'),
 (5, 1, 1, 250.00, 7.50, 257.50, 'PENDING', NOW() - INTERVAL '30 minutes'),
 (6, 1, 2, 1000.00, 30.00, 1030.00, 'PAID', NOW() - INTERVAL '40 days'),
 (7, 2, 3, 75.00, 2.25, 77.25, 'PENDING', NOW() - INTERVAL '4 hours'),
 (8, 2, 4, 150.00, 4.50, 154.50, 'FAILED', NOW() - INTERVAL '1 day'),
 (9, 2, 3, 30.00, 2.00, 32.00, 'PAID', NOW() - INTERVAL '15 days'),
 (10, 2, 4, 400.00, 12.00, 412.00, 'CANCELLED', NOW() - INTERVAL '2 months')
ON CONFLICT (id) DO NOTHING;

SELECT setval(pg_get_serial_sequence('customers', 'id'), (SELECT MAX(id) FROM customers));
SELECT setval(pg_get_serial_sequence('recipients', 'id'), (SELECT MAX(id) FROM recipients));
SELECT setval(pg_get_serial_sequence('transfers', 'id'), (SELECT MAX(id) FROM transfers));
