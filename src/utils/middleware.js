const User = require('../models/User');
const { isAdmin } = require('./helpers');

// Middleware для аутентификации пользователя
const authenticateUser = async (req, res, next) => {
  try {
    // В реальном приложении здесь будет проверка токена или сессии
    // Для упрощения в этом примере будем использовать заголовок user-id
    const userId = req.headers['user-id'];
    
    if (!userId) {
      return res.status(401).json({ error: 'Требуется идентификатор пользователя' });
    }
    
    // Проверяем, существует ли пользователь в базе данных
    const user = await User.findOne({ telegramId: userId });
    
    if (!user) {
      return res.status(401).json({ error: 'Пользователь не найден' });
    }
    
    // Добавляем информацию о пользователе в объект запроса
    req.user = user;
    next();
  } catch (error) {
    console.error('Ошибка аутентификации:', error);
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
};

// Middleware для проверки прав администратора
const requireAdmin = async (req, res, next) => {
  try {
    // Проверяем, является ли пользователь администратором
    if (!req.user || !isAdmin(req.user.telegramId)) {
      return res.status(403).json({ error: 'Доступ запрещен' });
    }
    
    next();
  } catch (error) {
    console.error('Ошибка проверки прав администратора:', error);
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
};

// Middleware для логирования запросов
const requestLogger = (req, res, next) => {
  const startTime = Date.now();
  
  res.on('finish', () => {
    const duration = Date.now() - startTime;
    console.log(`${req.method} ${req.path} - ${res.statusCode} - ${duration}ms`);
  });
  
  next();
};

// Middleware для обработки ошибок
const errorHandler = (err, req, res, next) => {
  console.error('Ошибка сервера:', err);
  
  // Если ошибка уже обработана, передаем её дальше
  if (res.headersSent) {
    return next(err);
  }
  
  // Возвращаем JSON-ответ с ошибкой
  res.status(500).json({
    error: 'Внутренняя ошибка сервера',
    message: process.env.NODE_ENV === 'development' ? err.message : undefined
  });
};

// Middleware для проверки валидности данных
const validateData = (schema) => {
  return (req, res, next) => {
    try {
      // В реальном приложении здесь будет валидация с использованием Joi, Yup или другой библиотеки
      // Для упрощения просто передаем дальше
      next();
    } catch (error) {
      return res.status(400).json({ error: 'Неверные данные запроса', details: error.details });
    }
  };
};

// Middleware для ограничения частоты запросов
const rateLimiter = (maxRequests = 100, windowMs = 15 * 60 * 1000) => {
  const clients = new Map();
  
  return (req, res, next) => {
    const clientId = req.headers['x-forwarded-for'] || req.connection.remoteAddress;
    const now = Date.now();
    
    if (!clients.has(clientId)) {
      clients.set(clientId, []);
    }
    
    const clientRequests = clients.get(clientId);
    
    // Удаляем старые запросы
    const validRequests = clientRequests.filter(timestamp => now - timestamp < windowMs);
    
    if (validRequests.length >= maxRequests) {
      return res.status(429).json({ error: 'Слишком много запросов' });
    }
    
    // Добавляем текущий запрос
    validRequests.push(now);
    clients.set(clientId, validRequests);
    
    next();
  };
};

module.exports = {
  authenticateUser,
  requireAdmin,
  requestLogger,
  errorHandler,
  validateData,
  rateLimiter
};