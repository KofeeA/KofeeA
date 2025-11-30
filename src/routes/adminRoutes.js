const express = require('express');
const router = express.Router();
const { 
  getAllUsers, 
  getUserById, 
  deleteUser, 
  updateUser,
  resetUserStats
} = require('../controllers/adminController');

// Middleware для аутентификации (заглушка)
const authenticateUser = (req, res, next) => {
  // В реальном приложении здесь будет проверка токена или сессии
  // Для упрощения в этом примере просто добавим фиктивного пользователя
  req.user = { telegramId: req.headers['user-id'] || 'default_user' };
  next();
};

// Middleware для проверки прав администратора
const requireAdmin = (req, res, next) => {
  const adminChatId = process.env.ADMIN_CHAT_ID;
  if (req.user.telegramId !== adminChatId) {
    return res.status(403).json({ error: 'Доступ запрещен' });
  }
  next();
};

// Получить список всех пользователей
router.get('/users', authenticateUser, requireAdmin, getAllUsers);

// Получить информацию о конкретном пользователе
router.get('/users/:userId', authenticateUser, requireAdmin, getUserById);

// Удалить пользователя
router.delete('/users/:userId', authenticateUser, requireAdmin, deleteUser);

// Обновить информацию о пользователе
router.put('/users/:userId', authenticateUser, requireAdmin, updateUser);

// Сбросить статистику пользователя
router.put('/users/:userId/reset-stats', authenticateUser, requireAdmin, resetUserStats);

module.exports = router;