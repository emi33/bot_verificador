INSERT INTO cliente_deudor (dni, nombre, bool_morosidad)
VALUES 
('25123456', 'Juan Pérez', 0),
('30222333', 'María González', 1),
('33999888', 'Carlos López', 0),
('40111222', 'Ana Fernández', 1),
('42888999', 'Sofía Martínez', 0);

INSERT INTO nap (numero_nap, latitud, longitud) VALUES
(201, -33.196194, -68.478306),
(202, -33.174250, -68.464583),
(203, -33.185278, -68.449528),
(204, -33.201194, -68.459667);

-- 🔹 NAP 1 (16 puertos)
INSERT INTO puertos (id_nap, puerto_num, puerto_estado) VALUES
(1, 1, 'disponible'), (1, 2, 'disponible'), (1, 3, 'reservado'), (1, 4, 'disponible'),
(1, 5, 'reservado'), (1, 6, 'disponible'), (1, 7, 'disponible'), (1, 8, 'reservado'),
(1, 9, 'disponible'), (1, 10, 'disponible'), (1, 11, 'reservado'), (1, 12, 'disponible'),
(1, 13, 'disponible'), (1, 14, 'no disponible'), (1, 15, 'disponible'), (1, 16, 'disponible');

-- 🔹 NAP 2 (16 puertos)
INSERT INTO puertos (id_nap, puerto_num, puerto_estado) VALUES
(2, 1, 'disponible'), (2, 2, 'reservado'), (2, 3, 'disponible'), (2, 4, 'disponible'),
(2, 5, 'disponible'), (2, 6, 'reservado'), (2, 7, 'disponible'), (2, 8, 'disponible'),
(2, 9, 'reservado'), (2, 10, 'disponible'), (2, 11, 'reservado'), (2, 12, 'disponible'),
(2, 13, 'disponible'), (2, 14, 'disponible'), (2, 15, 'reservado'), (2, 16, 'disponible');

-- 🔹 NAP 3 (8 puertos)
INSERT INTO puertos (id_nap, puerto_num, puerto_estado) VALUES
(3, 1, 'disponible'), (3, 2, 'reservado'), (3, 3, 'disponible'), (3, 4, 'reservado'),
(3, 5, 'disponible'), (3, 6, 'disponible'), (3, 7, 'no disponible'), (3, 8, 'disponible');

-- 🔹 NAP 4 (8 puertos)
INSERT INTO puertos (id_nap, puerto_num, puerto_estado) VALUES
(4, 1, 'no disponible'), (4, 2, 'no disponible'), (4, 3, 'no disponible'), (4, 4, 'no disponible'),
(4, 5, 'no disponible'), (4, 6, 'no disponible'), (4, 7, 'disponible'), (4, 8, 'no disponible');


-- nueva NAP

INSERT INTO nap (id_nap, numero_nap, estado_nap, latitud, longitud)
VALUES (5, 205, 'activa', -33.1972778, -68.4779167);

-- 🔹 NAP 5 (16 puertos
INSERT INTO puertos (id_nap, puerto_num, puerto_estado) VALUES
(5, 1, 'disponible'), (5, 2, 'disponible'), (5, 3, 'disponible'), (5, 4, 'disponible'),
(5, 5, 'disponible'), (5, 6, 'disponible'), (5, 7, 'disponible'), (5, 8, 'disponible'),
(5, 9, 'disponible'), (5, 10, 'disponible'), (5, 11, 'disponible'), (5, 12, 'disponible'),
(5, 13, 'disponible'), (5, 14, 'disponible'), (5, 15, 'disponible'), (5, 16, 'disponible');


-- NAP 6 (8 PUERTOS)
INSERT INTO nap (numero_nap, latitud, longitud)
VALUES (206, -33.200300, -68.461150);

-- SELECT LAST_INSERT_ID() AS id_nap_creado;



INSERT INTO puertos (id_nap, puerto_num, puerto_estado)
VALUES
    (6, 1, 'no disponible'),
    (6, 2, 'no disponible'),
    (6, 3, 'no disponible'),
    (6, 4, 'no disponible'),
    (6, 5, 'no disponible'),
    (6, 6, 'no disponible'),
    (6, 7, 'no disponible'),
    (6, 8, 'no disponible');