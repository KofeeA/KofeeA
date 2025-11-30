const express = require('express');
const router = express.Router();
const { 
  getNotificationSettings, 
  updateNotificationSettings, 
  toggleNotifications,
  sendNotification 
} = require('../controllers/notificationController');

// Middleware для аутентификации (заглушка)
const authenticateUser = (req, res, next) => {
  // В реальном приложении здесь будет проверка токена или сессии
  // Для упрощения в этом примере просто добавим фиктивного пользователя
  req.user = { telegramId: req.headers['user-id'] || 'default_user' };
  next();
};

// Получить настройки уведомлений
router.get('/settings', authenticateUser, getNotificationSettings);

// Обновить настройки уведомлений
router.put('/settings', authenticateUser, updateNotificationSettings);

// Включить/выключить все уведомления
router.put('/toggle', authenticateUser, toggleNotifications);

// Отправить уведомление (обычно этот маршрут будет использоваться внутренне, а не через API)
router.post('/send', authenticateUser, sendNotification);

module.exports = router;