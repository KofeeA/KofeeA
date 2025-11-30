const User = require('../models/User');

// Получить статистику пользователя
const getUserStats = async (req, res) => {
  try {
    const userId = req.user.telegramId; // предполагается, что user был добавлен через middleware
    
    const user = await User.findOne({ telegramId: userId });
    if (!user) {
      return res.status(404).json({ error: 'Пользователь не найден' });
    }
    
    res.status(200).json({
      stats: user.stats,
      lastUpdated: user.lastActive
    });
  } catch (error) {
    console.error('Ошибка при получении статистики пользователя:', error);
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
};

// Обновить статистику пользователя
const updateUserStats = async (req, res) => {
  try {
    const userId = req.user.telegramId;
    const { totalViews, totalResponses, totalSales, totalRevenue } = req.body;
    
    const updatedUser = await User.findOneAndUpdate(
      { telegramId: userId },
      { 
        $inc: { 
          'stats.totalViews': totalViews || 0,
          'stats.totalResponses': totalResponses || 0,
          'stats.totalSales': totalSales || 0,
          'stats.totalRevenue': totalRevenue || 0
        },
        $set: { lastActive: new Date() }
      },
      { new: true }
    );
    
    if (!updatedUser) {
      return res.status(404).json({ error: 'Пользователь не найден' });
    }
    
    res.status(200).json({
      success: true,
      message: 'Статистика обновлена',
      stats: updatedUser.stats
    });
  } catch (error) {
    console.error('Ошибка при обновлении статистики пользователя:', error);
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
};

// Получить общую статистику по боту (только для администраторов)
const getOverallStats = async (req, res) => {
  try {
    // Проверяем, является ли пользователь администратором
    const adminChatId = process.env.ADMIN_CHAT_ID;
    if (req.user.telegramId !== adminChatId) {
      return res.status(403).json({ error: 'Доступ запрещен' });
    }
    
    // Получаем общую статистику из базы данных
    const stats = await User.aggregate([
      {
        $group: {
          _id: null,
          totalUsers: { $sum: 1 },
          totalViews: { $sum: '$stats.totalViews' },
          totalResponses: { $sum: '$stats.totalResponses' },
          totalSales: { $sum: '$stats.totalSales' },
          totalRevenue: { $sum: '$stats.totalRevenue' }
        }
      }
    ]);
    
    if (stats.length === 0) {
      return res.status(200).json({
        totalUsers: 0,
        totalViews: 0,
        totalResponses: 0,
        totalSales: 0,
        totalRevenue: 0
      });
    }
    
    const overallStats = stats[0];
    res.status(200).json({
      totalUsers: overallStats.totalUsers,
      totalViews: overallStats.totalViews,
      totalResponses: overallStats.totalResponses,
      totalSales: overallStats.totalSales,
      totalRevenue: overallStats.totalRevenue
    });
  } catch (error) {
    console.error('Ошибка при получении общей статистики:', error);
    res.status(500).json({ error: 'Внутренняя ошибка сервера' });
  }
};

module.exports = {
  getUserStats,
  updateUserStats,
  getOverallStats
};