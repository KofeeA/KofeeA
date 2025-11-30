const User = require('../models/User');
const telegramService = require('../services/telegramService');

// Получить настройки уведомлений пользователя
const getNotificationSettings = async (req, res) => {
  try {
    const userId = req.user.telegramId; // предполагается, что user был добавлен через middleware
    
    const user = await User.findOne({ telegramId: userId });
    if (!user) {
      return res.status(404).json({ error: 'Пользователь не найден' });
    }
    
    res.status(200).json({
      notificationsEnabled: user.notificationsEnabled,
      settings: user.notificationSettings
    });
  } catch (error) {
    console.error('Ошибка при получении настроек уведомлений:', error);
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
};

// Обновить настройки уведомлений пользователя
const updateNotificationSettings = async (req, res) => {
  try {
    const userId = req.user.telegramId;
    const { newMessages, newOrders, statusChanges } = req.body;
    
    const updatedUser = await User.findOneAndUpdate(
      { telegramId: userId },
      { 
        $set: { 
          'notificationSettings.newMessages': newMessages !== undefined ? newMessages : true,
          'notificationSettings.newOrders': newOrders !== undefined ? newOrders : true,
          'notificationSettings.statusChanges': statusChanges !== undefined ? statusChanges : true
        }
      },
      { new: true }
    );
    
    if (!updatedUser) {
      return res.status(404).json({ error: 'Пользователь не найден' });
    }
    
    res.status(200).json({
      success: true,
      message: 'Настройки уведомлений обновлены',
      settings: updatedUser.notificationSettings
    });
  } catch (error) {
    console.error('Ошибка при обновлении настроек уведомлений:', error);
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
};

// Включить/выключить все уведомления
const toggleNotifications = async (req, res) => {
  try {
    const userId = req.user.telegramId;
    const { enabled } = req.body;
    
    const updatedUser = await User.findOneAndUpdate(
      { telegramId: userId },
      { $set: { notificationsEnabled: enabled } },
      { new: true }
    );
    
    if (!updatedUser) {
      return res.status(404).json({ error: 'Пользователь не найден' });
    }
    
    res.status(200).json({
      success: true,
      message: enabled ? 'Уведомления включены' : 'Уведомления отключены',
      enabled: updatedUser.notificationsEnabled
    });
  } catch (error) {
    console.error('Ошибка при переключении уведомлений:', error);
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
};

// Отправить уведомление пользователю
const sendNotification = async (req, res) => {
  try {
    const { userId, message } = req.body;
    
    // Проверяем, что пользователь разрешил уведомления
    const user = await User.findOne({ telegramId: userId });
    if (!user || !user.notificationsEnabled) {
      return res.status(400).json({ error: 'Уведомления отключены или пользователь не найден' });
    }
    
    // Отправляем уведомление через Telegram
    await telegramService.sendMessage(userId, message);
    
    res.status(200).json({
      success: true,
      message: 'Уведомление отправлено'
    });
  } catch (error) {
    console.error('Ошибка при отправке уведомления:', error);
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
};

module.exports = {
  getNotificationSettings,
  updateNotificationSettings,
  toggleNotifications,
  sendNotification
};