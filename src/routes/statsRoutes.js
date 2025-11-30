const express = require('express');
const router = express.Router();
const { 
  getUserStats, 
  updateUserStats, 
  getOverallStats 
} = require('../controllers/statsController');

// Middleware для аутентификации (заглушка)
const authenticateUser = (req, res, next) => {
  // В реальном приложении здесь будет проверка токена или сессии
  // Для упрощения в этом примере просто добавим фиктивного пользователя
  req.user = { telegramId: req.headers['user-id'] || 'default_user' };
  next();
};

// Получить статистику пользователя
router.get('/', authenticateUser, getUserStats);

// Обновить статистику пользователя
router.put('/', authenticateUser, updateUserStats);

// Получить общую статистику по боту (только для администраторов)
router.get('/overall', authenticateUser, getOverallStats);

module.exports = router;