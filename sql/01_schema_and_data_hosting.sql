-- Import this script only into a NEW, EMPTY MySQL database.
-- It does not create/drop the database or delete existing tables.
CREATE TABLE departments(department_id INT AUTO_INCREMENT PRIMARY KEY,name VARCHAR(150) NOT NULL UNIQUE,description TEXT) ENGINE=InnoDB;
CREATE TABLE positions(position_id INT AUTO_INCREMENT PRIMARY KEY,title VARCHAR(120) NOT NULL UNIQUE,description VARCHAR(255)) ENGINE=InnoDB;
CREATE TABLE employees(employee_id INT AUTO_INCREMENT PRIMARY KEY,department_id INT NOT NULL,position_id INT NOT NULL,last_name VARCHAR(80) NOT NULL,first_name VARCHAR(80) NOT NULL,middle_name VARCHAR(80),email VARCHAR(150) UNIQUE,phone VARCHAR(30),hire_date DATE,is_active BOOLEAN DEFAULT TRUE,created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(department_id) REFERENCES departments(department_id),FOREIGN KEY(position_id) REFERENCES positions(position_id)) ENGINE=InnoDB;
CREATE TABLE roles(role_id INT AUTO_INCREMENT PRIMARY KEY,role_name VARCHAR(50) NOT NULL UNIQUE,description VARCHAR(255)) ENGINE=InnoDB;
CREATE TABLE users(user_id INT AUTO_INCREMENT PRIMARY KEY,employee_id INT UNIQUE NULL,role_id INT NOT NULL,username VARCHAR(60) NOT NULL UNIQUE,password_hash VARCHAR(255) NOT NULL,is_active BOOLEAN DEFAULT TRUE,created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(employee_id) REFERENCES employees(employee_id) ON DELETE SET NULL,FOREIGN KEY(role_id) REFERENCES roles(role_id)) ENGINE=InnoDB;
CREATE TABLE permissions(permission_id INT AUTO_INCREMENT PRIMARY KEY,permission_code VARCHAR(80) NOT NULL UNIQUE,permission_name VARCHAR(150) NOT NULL) ENGINE=InnoDB;
CREATE TABLE role_permissions(role_id INT NOT NULL,permission_id INT NOT NULL,PRIMARY KEY(role_id,permission_id),FOREIGN KEY(role_id) REFERENCES roles(role_id) ON DELETE CASCADE,FOREIGN KEY(permission_id) REFERENCES permissions(permission_id) ON DELETE CASCADE) ENGINE=InnoDB;
CREATE TABLE categories(category_id INT AUTO_INCREMENT PRIMARY KEY,category_name VARCHAR(100) NOT NULL UNIQUE,description VARCHAR(255)) ENGINE=InnoDB;
CREATE TABLE recipients(recipient_id INT AUTO_INCREMENT PRIMARY KEY,department_id INT NULL,recipient_name VARCHAR(180) NOT NULL,recipient_type ENUM('Внутренний отдел','Внешняя организация','Сотрудник') DEFAULT 'Внутренний отдел',email VARCHAR(150),FOREIGN KEY(department_id) REFERENCES departments(department_id) ON DELETE SET NULL) ENGINE=InnoDB;
CREATE TABLE documents(document_id INT AUTO_INCREMENT PRIMARY KEY,registration_number VARCHAR(50) NOT NULL UNIQUE,title VARCHAR(255) NOT NULL,document_type ENUM('Входящий','Исходящий','Внутренний') NOT NULL,category_id INT NOT NULL,sender VARCHAR(180),recipient_id INT NULL,responsible_employee_id INT NULL,document_date DATE NOT NULL,due_date DATE,status ENUM('Черновик','На согласовании','Зарегистрирован','В работе','Исполнен','Отклонён') DEFAULT 'Зарегистрирован',description TEXT,created_by INT NULL,created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,FOREIGN KEY(category_id) REFERENCES categories(category_id),FOREIGN KEY(recipient_id) REFERENCES recipients(recipient_id) ON DELETE SET NULL,FOREIGN KEY(responsible_employee_id) REFERENCES employees(employee_id) ON DELETE SET NULL,FOREIGN KEY(created_by) REFERENCES users(user_id) ON DELETE SET NULL) ENGINE=InnoDB;
CREATE TABLE document_history(history_id BIGINT AUTO_INCREMENT PRIMARY KEY,document_id INT NOT NULL,changed_by INT NULL,old_status VARCHAR(40),new_status VARCHAR(40),action_text VARCHAR(255) NOT NULL,changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(document_id) REFERENCES documents(document_id) ON DELETE CASCADE,FOREIGN KEY(changed_by) REFERENCES users(user_id) ON DELETE SET NULL) ENGINE=InnoDB;

INSERT INTO departments(name,description) VALUES
('Руководство','Управление и координация'),('Отдел кадров','Работа с персоналом'),('Финансово-бухгалтерский отдел','Финансовый и бухгалтерский учёт'),('IT-отдел','Информационные системы'),('Технический отдел','Техническое сопровождение'),('Отдел снабжения и закупок','Закупки и поставки'),('Юридический отдел','Правовая и договорная работа'),('Отдел промышленной безопасности и охраны труда','Безопасность и охрана труда');
INSERT INTO positions(title) VALUES('Руководитель отдела'),('Главный специалист'),('Специалист'),('Ведущий специалист'),('Системный администратор');
INSERT INTO roles(role_name,description) VALUES('Администратор','Полный доступ'),('Оператор','Работа с документами'),('Просмотр','Только просмотр');
INSERT INTO permissions(permission_code,permission_name) VALUES('departments.read','Просмотр отделов'),('departments.manage','Управление отделами'),('employees.read','Просмотр сотрудников'),('employees.manage','Управление сотрудниками'),('documents.read','Просмотр документов'),('documents.create','Создание документов'),('documents.update','Изменение документов'),('documents.delete','Удаление документов'),('users.manage','Управление пользователями');
INSERT INTO role_permissions SELECT r.role_id,p.permission_id FROM roles r CROSS JOIN permissions p WHERE r.role_name='Администратор';
INSERT INTO role_permissions SELECT r.role_id,p.permission_id FROM roles r JOIN permissions p WHERE r.role_name='Оператор' AND p.permission_code IN('departments.read','employees.read','documents.read','documents.create','documents.update');
INSERT INTO role_permissions SELECT r.role_id,p.permission_id FROM roles r JOIN permissions p WHERE r.role_name='Просмотр' AND p.permission_code IN('departments.read','employees.read','documents.read');
INSERT INTO categories(category_name) VALUES('Приказы'),('Договоры'),('Служебные записки'),('Акты'),('Отчёты'),('Письма');
INSERT INTO recipients(department_id,recipient_name) SELECT department_id,name FROM departments;
INSERT INTO employees(department_id,position_id,last_name,first_name,middle_name,email,phone,hire_date) VALUES
(1,1,'Иванов','Алексей','Сергеевич','ivanov@example.local','+7 900 000-00-01','2021-02-01'),
(2,2,'Петрова','Мария','Игоревна','petrova@example.local','+7 900 000-00-02','2022-03-14'),
(3,3,'Сидоров','Павел','Андреевич','sidorov@example.local','+7 900 000-00-03','2020-06-10'),
(4,5,'Кузнецова','Анна','Олеговна','kuznetsova@example.local','+7 900 000-00-04','2023-01-16'),
(5,2,'Смирнов','Дмитрий','Викторович','smirnov@example.local','+7 900 000-00-05','2019-09-02'),
(6,3,'Попова','Елена','Денисовна','popova@example.local','+7 900 000-00-06','2022-11-21'),
(7,4,'Васильев','Илья','Романович','vasiliev@example.local','+7 900 000-00-07','2021-05-17'),
(8,2,'Морозова','Ольга','Павловна','morozova@example.local','+7 900 000-00-08','2020-08-03');
-- После выполнения SQL создайте администратора командой python init_admin.py
INSERT INTO users(employee_id,role_id,username,password_hash) VALUES(1,1,'admin','TEMP_HASH_REPLACED_BY_INIT_SCRIPT');
INSERT INTO documents(registration_number,title,document_type,category_id,sender,recipient_id,responsible_employee_id,document_date,due_date,status,description,created_by) VALUES
('ВХ-001/2026','Запрос сведений по подразделениям','Входящий',6,'Учебная организация',1,2,'2026-02-03','2026-02-10','В работе','Демонстрационная запись',1),
('ИСХ-002/2026','Сопроводительное письмо','Исходящий',6,'АО «Транснефть – Прикамье»',2,2,'2026-02-05','2026-02-12','Зарегистрирован','Демонстрационная запись',1),
('ВН-003/2026','Служебная записка о доступе к системе','Внутренний',3,'IT-отдел',4,4,'2026-02-06','2026-02-09','На согласовании','Демонстрационная запись',1);
DELIMITER $$
CREATE TRIGGER trg_documents_after_insert AFTER INSERT ON documents FOR EACH ROW
BEGIN INSERT INTO document_history(document_id,changed_by,new_status,action_text) VALUES(NEW.document_id,NEW.created_by,NEW.status,'Документ создан'); END$$
CREATE TRIGGER trg_documents_after_update AFTER UPDATE ON documents FOR EACH ROW
BEGIN IF OLD.status <> NEW.status THEN INSERT INTO document_history(document_id,changed_by,old_status,new_status,action_text) VALUES(NEW.document_id,NEW.created_by,OLD.status,NEW.status,'Изменён статус документа'); END IF; END$$
CREATE FUNCTION fn_documents_by_status(p_status VARCHAR(40)) RETURNS INT READS SQL DATA
BEGIN DECLARE n INT DEFAULT 0; SELECT COUNT(*) INTO n FROM documents WHERE status=p_status; RETURN n; END$$
CREATE PROCEDURE sp_documents_for_department(IN p_department_id INT)
BEGIN SELECT d.document_id,d.registration_number,d.title,d.status,d.document_date FROM documents d LEFT JOIN employees e ON e.employee_id=d.responsible_employee_id WHERE e.department_id=p_department_id ORDER BY d.document_date DESC; END$$
DELIMITER ;
-- Создать SQL-пользователя отдельно: CREATE USER 'transneft_app'@'localhost' IDENTIFIED BY 'ChangeThis_StrongPassword!';
-- GRANT SELECT,INSERT,UPDATE,DELETE,EXECUTE ON transneft_prikamye.* TO 'transneft_app'@'localhost'; FLUSH PRIVILEGES;
