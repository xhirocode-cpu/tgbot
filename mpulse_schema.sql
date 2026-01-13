-- MPpulse Support: schema for tickets, messages, users, managers, ratings

CREATE DATABASE IF NOT EXISTS mpulse_support CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE mpulse_support;

-- Пользователи (telegram users)
CREATE TABLE IF NOT EXISTS users (
  id BIGINT PRIMARY KEY, -- telegram user id
  username VARCHAR(255),
  first_name VARCHAR(255),
  last_name VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Менеджеры
CREATE TABLE IF NOT EXISTS managers (
  id BIGINT PRIMARY KEY, -- telegram user id
  username VARCHAR(255),
  first_name VARCHAR(255),
  last_name VARCHAR(255),
  added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Тикеты
CREATE TABLE IF NOT EXISTS tickets (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  user_id BIGINT NOT NULL,
  status ENUM('NEW','ASSIGNED','RESOLVED','CLOSED','REOPENED') DEFAULT 'NEW',
  assigned_manager_id BIGINT DEFAULT NULL,
  manager_group_thread_id BIGINT DEFAULT NULL, -- message_thread_id (forum topic id)
  manager_topic_message_id BIGINT DEFAULT NULL, -- the message id in group that started topic (for pining)
  subject VARCHAR(255) DEFAULT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  first_response_at TIMESTAMP NULL,
  closed_at TIMESTAMP NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Сообщения (лог тикета)
CREATE TABLE IF NOT EXISTS messages (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  ticket_id BIGINT NOT NULL,
  from_role ENUM('user','manager','system') NOT NULL,
  from_user_id BIGINT NULL,
  text TEXT,
  attachments JSON NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX(ticket_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Оценки и отзывы
CREATE TABLE IF NOT EXISTS ratings (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  ticket_id BIGINT NOT NULL,
  rating TINYINT NOT NULL,
  feedback_text TEXT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX(ticket_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Администраторы (хранится для удобства)
CREATE TABLE IF NOT EXISTS admins (
  id BIGINT PRIMARY KEY,
  added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ИНДЕКСЫ и внешние ключи можно добавить по желанию.