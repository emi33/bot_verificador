CREATE DATABASE IF NOT EXISTS bot_telegram_contratos;
USE bot_telegram_contratos;

CREATE TABLE IF NOT EXISTS solicitud (
    id INT AUTO_INCREMENT PRIMARY KEY,
    dni_cliente VARCHAR(20),
    estado_cliente VARCHAR(50),
    latitud DECIMAL(10,6),
    longitud DECIMAL(10,6),
    resumen_gemini TEXT,    
    fecha_creacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    calle VARCHAR(255),
    numero VARCHAR(20),
    tipo_domicilio VARCHAR(50) DEFAULT 'desconocido',
    ductos_internos VARCHAR(20) DEFAULT 'desconocido',
    observaciones VARCHAR(255) DEFAULT 'ninguna',
    estado_solicitud ENUM('reservado', 'en proceso', 'sin cobertura', 'cancelado', 'en lista de espera') DEFAULT 'en proceso'
);

CREATE TABLE IF NOT EXISTS cliente_deudor (
    id INT AUTO_INCREMENT PRIMARY KEY,
    dni VARCHAR(20) NOT NULL UNIQUE,
    nombre VARCHAR(100) NOT NULL,
    bool_morosidad BOOLEAN NOT NULL DEFAULT FALSE,
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS nap (
    id_nap INT AUTO_INCREMENT PRIMARY KEY,
    numero_nap INT NOT NULL UNIQUE,
    estado_nap ENUM('activa', 'inactiva', 'lleno') NOT NULL DEFAULT 'inactiva',
    latitud DECIMAL(10,6) NOT NULL,
    longitud DECIMAL(10,6) NOT NULL
);

CREATE TABLE IF NOT EXISTS puertos (
    id_puerto INT AUTO_INCREMENT PRIMARY KEY,
    id_nap INT NOT NULL,
    puerto_num INT NOT NULL,
    puerto_estado ENUM('reservado', 'disponible', 'no disponible') NOT NULL DEFAULT 'disponible',
    id_solicitud INT NULL,
    FOREIGN KEY (id_nap) REFERENCES nap(id_nap)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    FOREIGN KEY (id_solicitud) REFERENCES solicitud(id)
        ON DELETE SET NULL
        ON UPDATE CASCADE,
    UNIQUE (id_nap, puerto_num)
);

DELIMITER $$

CREATE TRIGGER actualizar_estado_nap_update
AFTER UPDATE ON puertos
FOR EACH ROW
BEGIN
    DECLARE total_puertos INT DEFAULT 0;
    DECLARE total_ocupados INT DEFAULT 0;
    DECLARE total_disponibles INT DEFAULT 0;

    SELECT COUNT(*) INTO total_puertos
    FROM puertos
    WHERE id_nap = NEW.id_nap;

    SELECT COUNT(*) INTO total_ocupados
    FROM puertos
    WHERE id_nap = NEW.id_nap
      AND puerto_estado IN ('no disponible', 'reservado');

    SELECT COUNT(*) INTO total_disponibles
    FROM puertos
    WHERE id_nap = NEW.id_nap
      AND puerto_estado = 'disponible';

    IF total_ocupados = total_puertos THEN
        UPDATE nap SET estado_nap = 'lleno' WHERE id_nap = NEW.id_nap;
    ELSEIF total_disponibles > 0 THEN
        UPDATE nap SET estado_nap = 'activa' WHERE id_nap = NEW.id_nap;
    END IF;
END$$

DELIMITER ;

DELIMITER $$

CREATE TRIGGER actualizar_estado_nap_insert
AFTER INSERT ON puertos
FOR EACH ROW
BEGIN
    DECLARE total_puertos INT DEFAULT 0;
    DECLARE total_ocupados INT DEFAULT 0;
    DECLARE total_disponibles INT DEFAULT 0;

    -- Contar puertos totales de la NAP
    SELECT COUNT(*) INTO total_puertos
    FROM puertos
    WHERE id_nap = NEW.id_nap;

    -- Contar puertos ocupados o no disponibles
    SELECT COUNT(*) INTO total_ocupados
    FROM puertos
    WHERE id_nap = NEW.id_nap
      AND puerto_estado IN ('no disponible', 'reservado');

    -- Contar puertos disponibles
    SELECT COUNT(*) INTO total_disponibles
    FROM puertos
    WHERE id_nap = NEW.id_nap
      AND puerto_estado = 'disponible';

    -- Lógica de actualización
    IF total_ocupados = total_puertos THEN
        -- Todos los puertos no disponibles → la NAP está llena
        UPDATE nap 
        SET estado_nap = 'lleno' 
        WHERE id_nap = NEW.id_nap;

    ELSEIF total_disponibles > 0 THEN
        -- Al menos un puerto disponible → NAP activa
        UPDATE nap 
        SET estado_nap = 'activa' 
        WHERE id_nap = NEW.id_nap;

    END IF;

END$$

DELIMITER ;