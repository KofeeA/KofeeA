const User = require('../models/User');

// Получить список всех пользователей (только для администраторов)
const getAllUsers = async (req, res) => {
  try {
    // Проверяем, является ли пользователь администратором
    const adminChatId = process.env.ADMIN_CHAT_ID;
    if (req.user.telegramId !== adminChatId) {
      return res.status(403).json({ error: 'Доступ запрещен' });
    }
    
    const users = await User.find({}, {
      telegramId: 1,
      username: 1,
      firstName: 1,
      lastName: 1,
      avitoId: 1,
      createdAt: 1,
      lastActive: 1,
      'stats.totalSales': 1,
      'stats.totalRevenue': 1
    }).sort({ createdAt: -1 });
    
    res.status(200).json({
      users: users,
      total: users.length
    });
  } catch (error) {
    console.error('Ошибка при получении списка пользователей:', error);
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
};

// Получить информацию о конкретном пользователе (только для администраторов)
const getUserById = async (req, res) => {
  try {
    // Проверяем, является ли пользователь администратором
    const adminChatId = process.env.ADMIN_CHAT_ID;
    if (req.user.telegramId !== adminChatId) {
      return res.status(403).json({ error: 'Доступ запрещен' });
    }
    
    const { userId } = req.params;
    
    const user = await User.findOne({ telegramId: userId }, {
      avitoToken: 0 // исключаем токен из ответа
    });
    
    if (!user) {
      return res.status(404).json({ error: 'Пользователь не найден' });
    }
    
    res.status(200).json({ user });
  } catch (error) {
    console.error('Ошибка при получении информации о пользователе:', error);
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
};

// Удалить пользователя (только для администраторов)
const deleteUser = async (req, res) => {
  try {
    // Проверяем, является ли пользователь администратором
    const adminChatId = process.env.ADMIN_CHAT_ID;
    if (req.user.telegramId !== adminChatId) {
      return res.status(403).json({ error: 'Доступ запрещен' });
    }
    
    const { userId } = req.params;
    
    const deletedUser = await User.findOneAndDelete({ telegramId: userId });
    
    if (!deletedUser) {
      return res.status(404).json({ error: 'Пользователь не найден' });
    }
    
    res.status(200).json({
      success: true,
      message: 'Пользователь удален'
    });
  } catch (error) {
    console.error('Ошибка при удалении пользователя:', error);
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
};

// Обновить информацию о пользователе (только для администраторов)
const updateUser = async (req, res) => {
  try {
    // Проверяем, является ли пользователь администратором
    const adminChatId = process.env.ADMIN_CHAT_ID;
    if (req.user.telegramId !== adminChatId) {
      return res.status(403).json({ error: 'Доступ запрещен' });
    }
    
    const { userId } = req.params;
    const updateData = req.body;
    
    // Удаляем поля, которые не должны обновляться через админку
    delete updateData.telegramId;
    delete updateData.avitoToken;
    
    const updatedUser = await User.findOneAndUpdate(
      { telegramId: userId },
      { $set: updateData },
      { new: true }
    );
    
    if (!updatedUser) {
      return res.status(404).json({ error: 'Пользователь не найден' });
    }
    
    res.status(200).json({
      success: true,
      message: 'Пользователь обновлен',
      user: updatedUser
    });
  } catch (error) {
    console.error('Ошибка при обновлении пользователя:', error);
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
};

// Сбросить статистику пользователя (только для администраторов)
const resetUserStats = async (req, res) => {
  try {
    // Проверяем, является ли пользователь администратором
    const adminChatId = process.env.ADMIN_CHAT_ID;
    if (req.user.telegramId !== adminChatId) {
      return res.status(403).json({ error: 'Доступ запрещен' });
    }
    
    const { userId } = req.params;
    
    const updatedUser = await User.findOneAndUpdate(
      { telegramId: userId },
      { 
        $set: { 
          'stats.totalViews': 0,
          'stats.totalResponses': 0,
          'stats.totalSales': 0,
          'stats.totalRevenue': 0
        }
      },
      { new: true }
    );
    
    if (!updatedUser) {
      return res.status(404).json({ error: 'Пользователь не найден' });
    }
    
    res.status(200).json({
      success: true,
      message: 'Статистика пользователя сброшена',
      user: updatedUser
    });
  } catch (error) {
    console.error('Ошибка при сбросе статистики пользователя:', error);
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
};

module.exports = {
  getAllUsers,
  getUserById,
  deleteUser,
  updateUser,
  resetUserStats
};