CREATE ROLE hotel_replica WITH LOGIN REPLICATION PASSWORD 'replica-local';
SELECT pg_create_physical_replication_slot('hotel_replica', true);
