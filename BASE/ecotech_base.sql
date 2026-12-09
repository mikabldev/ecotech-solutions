CREATE TABLE IF NOT EXISTS departamento (
 id_departamento INT AUTO_INCREMENT PRIMARY KEY,
 nombre VARCHAR(150) NOT NULL UNIQUE,
 descripcion TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS empleado (
 id_empleado INT AUTO_INCREMENT PRIMARY KEY,
 rut VARCHAR(20) NOT NULL UNIQUE,
 nombre VARCHAR(100) NOT NULL,
 apellido VARCHAR(100) NOT NULL,
 correo VARCHAR(255) NOT NULL UNIQUE,
 telefono VARCHAR(30),
 cargo VARCHAR(100),
 id_departamento INT NOT NULL,
 fecha_ingreso VARCHAR(32),
 activo BOOLEAN NOT NULL DEFAULT TRUE,
 FOREIGN KEY (id_departamento) REFERENCES departamento(id_departamento)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS proyecto (
 id_proyecto INT AUTO_INCREMENT PRIMARY KEY,
 nombre VARCHAR(150) NOT NULL,
 descripcion TEXT,
 ciudad VARCHAR(150) NOT NULL,
 pais_codigo CHAR(2) NOT NULL,
 region VARCHAR(150),
 latitud DOUBLE,
 longitud DOUBLE,
 activo BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS asignacion_proyecto (
 id_asignacion INT AUTO_INCREMENT PRIMARY KEY,
 id_empleado INT NOT NULL,
 id_proyecto INT NOT NULL,
 fecha_inicio VARCHAR(32) NOT NULL,
 fecha_fin VARCHAR(32),
 activo BOOLEAN NOT NULL DEFAULT TRUE,
 FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado),
 FOREIGN KEY (id_proyecto) REFERENCES proyecto(id_proyecto)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS registro_tiempo (
 id_registro INT AUTO_INCREMENT PRIMARY KEY,
 id_empleado INT NOT NULL,
 id_proyecto INT NOT NULL,
 fecha VARCHAR(32) NOT NULL,
 horas DECIMAL(5,2) NOT NULL,
 tarea TEXT NOT NULL,
 FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado),
 FOREIGN KEY (id_proyecto) REFERENCES proyecto(id_proyecto),
 CHECK (horas > 0 AND horas <= 24)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS cuenta_acceso (
 id_usuario INT AUTO_INCREMENT PRIMARY KEY,
 id_empleado INT NOT NULL UNIQUE,
 correo VARCHAR(255) NOT NULL UNIQUE,
 clave_hash VARCHAR(255) NOT NULL,
 rol ENUM('empleado','gerente','administrador') NOT NULL,
 activo BOOLEAN NOT NULL DEFAULT TRUE,
 FOREIGN KEY (id_empleado) REFERENCES empleado(id_empleado)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS consulta_externa (
 id_consulta INT AUTO_INCREMENT PRIMARY KEY,
 tipo ENUM('clima','tipo_cambio') NOT NULL,
 id_proyecto INT,
 datos_json JSON NOT NULL,
 fuente VARCHAR(150) NOT NULL,
 fecha_dato VARCHAR(64),
 fecha_consulta VARCHAR(64) NOT NULL,
 FOREIGN KEY (id_proyecto) REFERENCES proyecto(id_proyecto)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
