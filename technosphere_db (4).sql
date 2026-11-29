-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Хост: localhost:3306
-- Время создания: Ноя 28 2026 г., 15:32
-- Версия сервера: 8.4.3
-- Версия PHP: 8.3.30

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- База данных: `technosphere_db`
--

-- --------------------------------------------------------

--
-- Структура таблицы `categories`
--

CREATE TABLE `categories` (
  `id` int NOT NULL,
  `name` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Дамп данных таблицы `categories`
--

INSERT INTO `categories` (`id`, `name`) VALUES
(1, 'Ноутбуки'),
(2, 'Видеокарты'),
(3, 'Процессоры'),
(4, 'Консоли'),
(5, 'Рули');

-- --------------------------------------------------------

--
-- Структура таблицы `orders`
--

CREATE TABLE `orders` (
  `id` int NOT NULL,
  `order_number` varchar(255) NOT NULL,
  `order_date` date NOT NULL,
  `clients_last_name` varchar(255) NOT NULL,
  `clients_first_name` varchar(255) NOT NULL,
  `client_middle_name` varchar(255) NOT NULL,
  `client_login` varchar(255) NOT NULL,
  `total_amount` decimal(10,0) NOT NULL,
  `status` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Дамп данных таблицы `orders`
--

INSERT INTO `orders` (`id`, `order_number`, `order_date`, `clients_last_name`, `clients_first_name`, `client_middle_name`, `client_login`, `total_amount`, `status`) VALUES
(1, 'ORD-20260721-0001', '2026-11-30', 'Иванов', 'Иван', 'Иванович', 'ivanov', 195000, 'В работе'),
(2, 'ORD-20260721-0002', '2026-11-28', 'Петров', 'Пётр', 'Петрович', 'petrov', 55000, 'В работе'),
(3, 'ORD-20260722-0001', '2026-12-01', 'Олегов', 'Олег', 'Олегович', 'olegov', 185000, 'Новый'),
(4, 'ORD-20260722-0002', '2026-11-29', 'Петрова', 'Алёна', 'Андреевна', 'petrova', 75000, 'Новый'),
(5, 'ORD-20260723-0001', '2026-11-25', 'Васильев', 'Григорий', 'Игоревич', 'vasiliev', 125000, 'Доставлен');

-- --------------------------------------------------------

--
-- Структура таблицы `order_items`
--

CREATE TABLE `order_items` (
  `id` int NOT NULL,
  `order_id` int NOT NULL,
  `product_model_id` int NOT NULL,
  `product_modification_id` int NOT NULL,
  `quantity` int NOT NULL,
  `price` decimal(10,0) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Дамп данных таблицы `order_items`
--

INSERT INTO `order_items` (`id`, `order_id`, `product_model_id`, `product_modification_id`, `quantity`, `price`) VALUES
(1, 1, 1, 4, 16, 210000),
(2, 2, 4, 5, 20, 55000),
(3, 3, 2, 2, 50, 80000),
(4, 4, 2, 3, 12, 75000),
(5, 5, 1, 1, 40, 125000);

-- --------------------------------------------------------

--
-- Структура таблицы `product_model`
--

CREATE TABLE `product_model` (
  `id` int NOT NULL,
  `category_id` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `sub_category` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `name` varchar(255) NOT NULL,
  `production` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `image` varchar(255) NOT NULL,
  `description` varchar(255) NOT NULL,
  `technical_specs` varchar(255) NOT NULL,
  `price` decimal(10,0) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Дамп данных таблицы `product_model`
--

INSERT INTO `product_model` (`id`, `category_id`, `sub_category`, `name`, `production`, `image`, `description`, `technical_specs`, `price`) VALUES
(1, '1', 'Игровые', 'MacBook Pro 14” M3 Pro', 'Apple', '1.png', 'Мощный ноутбук для профессионалов', '16 ГБ ОЗУ, 1 ТБ SSD, чип M3 Pro', 180000),
(2, '2', 'Мощные', 'GeForce RTX 4080', 'NVIDIA', '2.png', 'Высокопроизводительная видеокарта', '16 ГБ GDDR6X, DLSS 3', 120000),
(3, '3', 'Мощные', 'Core i9-14900K	', 'Intel', '3.png', 'Флагманский процессор для игр и работы', '24 ядра, 32 потока, до 6.0 GHz', 55000),
(4, '4', 'Игровые', 'ROG Ally', 'ASUS', '4.png', 'Портативная игровая консоль', 'AMD Ryzen Z1 Extreme, 16 ГБ оперативной памяти, 512 ГБ SSD-накопителя', 75000),
(5, '5', 'Игровые', 'Движущая сила G920', 'Logitech', '5.png', 'Игровой руль с педалями', 'USB, Принудительная Обратная связь', 25000);

-- --------------------------------------------------------

--
-- Структура таблицы `product_modification`
--

CREATE TABLE `product_modification` (
  `id` int NOT NULL,
  `name` varchar(255) NOT NULL,
  `value` varchar(255) NOT NULL,
  `product_model_id` int NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Дамп данных таблицы `product_modification`
--

INSERT INTO `product_modification` (`id`, `name`, `value`, `product_model_id`) VALUES
(1, 'Объем ОЗУ', '16 ГБ', 4),
(2, 'Объем ОЗУ', '1 ТБ', 1),
(3, 'Объем ОЗУ', '32 ГБ', 3),
(4, 'Объем ОЗУ', '256 ГБ', 2),
(5, 'Объем ОЗУ', '512 ГБ', 5);

-- --------------------------------------------------------

--
-- Структура таблицы `stock_items`
--

CREATE TABLE `stock_items` (
  `id` int NOT NULL,
  `product_model_id` int NOT NULL,
  `product_modification_id` int NOT NULL,
  `quantity` int NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Дамп данных таблицы `stock_items`
--

INSERT INTO `stock_items` (`id`, `product_model_id`, `product_modification_id`, `quantity`) VALUES
(1, 1, 3, 16),
(2, 1, 2, 20),
(3, 2, 1, 50),
(4, 5, 3, 12),
(5, 3, 5, 40);

-- --------------------------------------------------------

--
-- Структура таблицы `users`
--

CREATE TABLE `users` (
  `id` int NOT NULL,
  `last_name` varchar(255) NOT NULL,
  `first_name` varchar(255) NOT NULL,
  `middle_name` varchar(255) NOT NULL,
  `login` varchar(255) NOT NULL,
  `role` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Дамп данных таблицы `users`
--

INSERT INTO `users` (`id`, `last_name`, `first_name`, `middle_name`, `login`, `role`) VALUES
(1, 'Иванов', 'Иван', 'Иванович', 'ivanov', 'admin'),
(2, 'Петров', 'Пётр', 'Петрович', 'petrov', 'manager'),
(3, 'Олегов', 'Олег', 'Олегович', 'olegov', 'user'),
(4, 'Петрова', 'Алёна', 'Андреевна', 'petrova', 'manager'),
(5, 'Васильев', 'Григорий', 'Игоревич', 'vasiliev', 'user');

--
-- Индексы сохранённых таблиц
--

--
-- Индексы таблицы `categories`
--
ALTER TABLE `categories`
  ADD PRIMARY KEY (`id`);

--
-- Индексы таблицы `orders`
--
ALTER TABLE `orders`
  ADD PRIMARY KEY (`id`);

--
-- Индексы таблицы `order_items`
--
ALTER TABLE `order_items`
  ADD PRIMARY KEY (`id`);

--
-- Индексы таблицы `product_model`
--
ALTER TABLE `product_model`
  ADD PRIMARY KEY (`id`);

--
-- Индексы таблицы `product_modification`
--
ALTER TABLE `product_modification`
  ADD PRIMARY KEY (`id`);

--
-- Индексы таблицы `stock_items`
--
ALTER TABLE `stock_items`
  ADD PRIMARY KEY (`id`);

--
-- Индексы таблицы `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`);

--
-- AUTO_INCREMENT для сохранённых таблиц
--

--
-- AUTO_INCREMENT для таблицы `categories`
--
ALTER TABLE `categories`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT для таблицы `orders`
--
ALTER TABLE `orders`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=19;

--
-- AUTO_INCREMENT для таблицы `order_items`
--
ALTER TABLE `order_items`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT для таблицы `product_model`
--
ALTER TABLE `product_model`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT для таблицы `product_modification`
--
ALTER TABLE `product_modification`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT для таблицы `stock_items`
--
ALTER TABLE `stock_items`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT для таблицы `users`
--
ALTER TABLE `users`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
