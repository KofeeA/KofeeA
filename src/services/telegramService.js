const { Telegraf } = require('telegraf');
const dotenv = require('dotenv');

dotenv.config();

const bot = new Telegraf(process.env.TELEGRAM_BOT_TOKEN);

// Отправить сообщение пользователю
const sendMessage = async (chatId, message) => {
  try {
    await bot.telegram.sendMessage(chatId, message);
    return { success: true };
  } catch (error) {
    console.error('Ошибка при отправке сообщения в Telegram:', error);
    return { success: false, error: error.message };
  }
};

// Отправить сообщение с клавиатурой
const sendMessageWithKeyboard = async (chatId, message, keyboard) => {
  try {
    await bot.telegram.sendMessage(chatId, message, {
      reply_markup: keyboard
    });
    return { success: true };
  } catch (error) {
    console.error('Ошибка при отправке сообщения с клавиатурой в Telegram:', error);
    return { success: false, error: error.message };
  }
};

// Редактировать сообщение
const editMessage = async (chatId, messageId, message) => {
  try {
    await bot.telegram.editMessageText(chatId, messageId, null, message);
    return { success: true };
  } catch (error) {
    console.error('Ошибка при редактировании сообщения в Telegram:', error);
    return { success: false, error: error.message };
  }
};

// Удалить сообщение
const deleteMessage = async (chatId, messageId) => {
  try {
    await bot.telegram.deleteMessage(chatId, messageId);
    return { success: true };
  } catch (error) {
    console.error('Ошибка при удалении сообщения в Telegram:', error);
    return { success: false, error: error.message };
  }
};

// Отправить уведомление о новом сообщении от покупателя
const sendNewMessageNotification = async (chatId, messageData) => {
  try {
    const message = `🔔 Новое сообщение от покупателя!\n\n` +
      `Имя: ${messageData.senderName || 'Неизвестно'}\n` +
      `Товар: ${messageData.itemTitle || 'Неизвестно'}\n` +
      `Сообщение: ${messageData.text || 'Пустое сообщение'}\n\n` +
      `Время: ${new Date().toLocaleString('ru-RU')}`;
    
    await bot.telegram.sendMessage(chatId, message);
    return { success: true };
  } catch (error) {
    console.error('Ошибка при отправке уведомления о новом сообщении:', error);
    return { success: false, error: error.message };
  }
};

// Отправить уведомление о новом заказе
const sendNewOrderNotification = async (chatId, orderData) => {
  try {
    const message = `📦 Новый заказ!\n\n` +
      `Товар: ${orderData.itemTitle || 'Неизвестно'}\n` +
      `Покупатель: ${orderData.buyerName || 'Неизвестно'}\n` +
      `Цена: ${orderData.price ? orderData.price + ' ₽' : 'Не указана'}\n` +
      `Дата заказа: ${new Date(orderData.date || Date.now()).toLocaleString('ru-RU')}`;
    
    await bot.telegram.sendMessage(chatId, message);
    return { success: true };
  } catch (error) {
    console.error('Ошибка при отправке уведомления о новом заказе:', error);
    return { success: false, error: error.message };
  }
};

// Отправить ежедневную статистику
const sendDailyStats = async (chatId, statsData) => {
  try {
    const message = `📊 Ежедневная статистика (${new Date().toLocaleDateString('ru-RU')}):\n\n` +
      `Просмотры: ${statsData.totalViews || 0}\n` +
      `Отклики: ${statsData.totalResponses || 0}\n` +
      `Продажи: ${statsData.totalSales || 0}\n` +
      `Доход: ${statsData.totalRevenue ? statsData.totalRevenue + ' ₽' : '0 ₽'}\n\n` +
      `Всего объявлений: ${statsData.totalAds || 0}`;
    
    await bot.telegram.sendMessage(chatId, message);
    return { success: true };
  } catch (error) {
    console.error('Ошибка при отправке ежедневной статистики:', error);
    return { success: false, error: error.message };
  }
};

module.exports = {
  sendMessage,
  sendMessageWithKeyboard,
  editMessage,
  deleteMessage,
  sendNewMessageNotification,
  sendNewOrderNotification,
  sendDailyStats
};