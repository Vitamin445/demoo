CREATE DATABASE IF NOT EXISTS building_materials;
USE building_materials;

-- Таблица ролей
CREATE TABLE IF NOT EXISTS Roles (
    role_id INT PRIMARY KEY AUTO_INCREMENT,
    role_name VARCHAR(50) NOT NULL UNIQUE
);

-- Таблица пользователей
CREATE TABLE IF NOT EXISTS Users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    passw VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    role_id INT,
    FOREIGN KEY (role_id) REFERENCES Roles(role_id)
);

-- Таблица категорий
CREATE TABLE IF NOT EXISTS Categories (
    category_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL
);

-- Таблица производителей
CREATE TABLE IF NOT EXISTS Manufacturers (
    manufacture_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL
);

-- Таблица поставщиков
CREATE TABLE IF NOT EXISTS Suppliers (
    supplier_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    contact_info TEXT
);

-- Таблица товаров
CREATE TABLE IF NOT EXISTS Products (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(200) NOT NULL,
    category_id INT,
    manufacture_id INT,
    supplier_id INT,
    price DECIMAL(10, 2) NOT NULL,
    unit VARCHAR(20) DEFAULT 'шт',
    quantity INT DEFAULT 0,
    discount DECIMAL(5, 2) DEFAULT 0,
    image_path VARCHAR(500),
    FOREIGN KEY (category_id) REFERENCES Categories(category_id),
    FOREIGN KEY (manufacture_id) REFERENCES Manufacturers(manufacture_id),
    FOREIGN KEY (supplier_id) REFERENCES Suppliers(supplier_id)
);

-- Таблица статусов заказов
CREATE TABLE IF NOT EXISTS Status (
    status_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL
);

-- Таблица заказов
CREATE TABLE IF NOT EXISTS Orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    status_id INT,
    address TEXT,
    order_date DATE,
    FOREIGN KEY (user_id) REFERENCES Users(user_id),
    FOREIGN KEY (status_id) REFERENCES Status(status_id)
);

-- Таблица элементов заказа
CREATE TABLE IF NOT EXISTS OrderItems (
    order_item_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT,
    product_id INT,
    quantity INT NOT NULL,
    FOREIGN KEY (order_id) REFERENCES Orders(order_id),
    FOREIGN KEY (product_id) REFERENCES Products(product_id)
);


-- Роли
INSERT INTO Roles (role_name) VALUES 
('admin'),
('manager'),
('client');

-- Пользователи
INSERT INTO Users (username, passw, first_name, last_name, role_id) VALUES 
('admin', 'admin123', 'Иван', 'Админов', 1),
('manager', 'manager123', 'Петр', 'Менеджеров', 2),
('client', 'client123', 'Мария', 'Клиентова', 3);

-- Категории (стройматериалы)
INSERT INTO Categories (name) VALUES 
('Крепеж'),
('Инструменты'),
('Лакокраска'),
('Сантехника'),
('Электрика');

-- Производители
INSERT INTO Manufacturers (name) VALUES 
('Knauf'),
('Makita'),
('Tikkurila'),
('Grundfos'),
('Legrand');

-- Поставщики
INSERT INTO Suppliers (name, contact_info) VALUES 
('СтройОпт', 'г. Москва, ул. Строителей, 1'),
('ИнструментПро', '8-800-123-45-67'),
('СантехСнаб', 'г. Санкт-Петербург, Невский пр-т, 25');

-- Статусы заказов
INSERT INTO Status (name) VALUES 
('Новый'),
('В обработке'),
('Доставлен'),
('Отменен');

-- Товары
INSERT INTO Products (name, category_id, manufacture_id, supplier_id, price, unit, quantity, discount) VALUES 
('Дюбель 6x40 мм', 1, 1, 1, 50.00, 'шт', 1000, 0),
('Шуруповерт аккумуляторный', 2, 2, 2, 5500.00, 'шт', 25, 10),
('Краска акриловая белая 1л', 3, 3, 1, 850.00, 'л', 150, 15),
('Смеситель для ванны', 4, 4, 3, 3500.00, 'шт', 30, 5),
('Розетка двойная', 5, 5, 2, 250.00, 'шт', 500, 0),
('Гипсокартон 2500x1200', 1, 1, 1, 650.00, 'лист', 200, 0),
('Перфоратор Makita', 2, 2, 2, 8500.00, 'шт', 10, 20),
('Водоэмульсионная краска', 3, 3, 1, 450.00, 'л', 300, 0);

-- Заказы (пример)
INSERT INTO Orders (user_id, status_id, address, order_date) VALUES 
(3, 1, 'г. Москва, ул. Ленина, д.10, кв.5', CURDATE()),
(3, 2, 'г. Санкт-Петербург, пр. Ветеранов, д.15', '2024-05-20');

-- Элементы заказов
INSERT INTO OrderItems (order_id, product_id, quantity) VALUES 
(1, 2, 1),  -- Заказ #1: Шуруповерт 1 шт
(1, 1, 20), -- Заказ #1: Дюбели 20 шт
(2, 3, 2);  -- Заказ #2: Краска 2 л

короч чтото типо такого