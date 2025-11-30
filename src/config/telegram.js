const { Telegraf } = require('telegraf');
const dotenv = require('dotenv');

dotenv.config();

// Создание экземпляра бота
const bot = new Telegraf(process.env.TELEGRAM_BOT_TOKEN);

// Настройки клавиатуры для главного меню
const mainKeyboard = {
  reply_markup: {
    keyboard: [
      [
        { text: '📊 Статистика' },
        { text: '🔔 Уведомления' }
      ],
      [
        { text: '🔐 Админ-панель' }
      ]
    ],
    resize_keyboard: true
  }
};

// Настройки клавиатуры для меню уведомлений
const notificationsKeyboard = {
  reply_markup: {
    keyboard: [
      [
        { text: '🔔 Вкл/Выкл уведомления' },
        { text: '📝 Настройки уведомлений' }
      ],
      [
        { text: '🔙 Назад' }
      ]
    ],
    resize_keyboard: true
  }
};

// Настройки клавиатуры для админ-панели
const adminKeyboard = {
  reply_markup: {
    keyboard: [
      [
        { text: '👥 Пользователи' },
        { text: '📈 Общая статистика' }
      ],
      [
        { text: '🔧 Настройки' },
        { text: '🔙 Назад' }
      ]
    ],
    resize_keyboard: true
  }
};

module.exports = {
  bot,
  mainKeyboard,
  notificationsKeyboard,
  adminKeyboard
};