const { Telegraf } = require('telegraf');
const dotenv = require('dotenv');

dotenv.config();

const bot = new Telegraf(process.env.TELEGRAM_BOT_TOKEN);

// Приветственное сообщение
bot.start((ctx) => {
  ctx.reply('Добро пожаловать в бота для Авито! Здесь вы можете получать уведомления, статистику и управлять своими объявлениями.');
});

// Обработка команды /help
bot.help((ctx) => {
  ctx.reply(
    'Доступные команды:\n' +
    '/start - начать работу с ботом\n' +
    '/stats - получить статистику по продажам\n' +
    '/notifications - настроить уведомления\n' +
    '/admin - админ-панель (только для администраторов)'
  );
});

// Команда для получения статистики
bot.command('stats', async (ctx) => {
  try {
    // Заглушка для получения статистики
    ctx.reply('📊 Статистика по вашим объявлениям:\n\n' +
      'Просмотры: 124\n' +
      'Отклики: 8\n' +
      'Продажи: 2\n' +
      'Средняя цена продажи: 15 000 ₽');
  } catch (error) {
    console.error('Ошибка при получении статистики:', error);
    ctx.reply('Ошибка при получении статистики');
  }
});

// Команда для настройки уведомлений
bot.command('notifications', async (ctx) => {
  try {
    // Заглушка для настройки уведомлений
    ctx.reply('🔔 Настройки уведомлений:\n\n' +
      'Новые сообщения: ✅\n' +
      'Новые заказы: ✅\n' +
      'Изменения в статусе продаж: ✅\n\n' +
      'Используйте /settings для изменения настроек уведомлений');
  } catch (error) {
    console.error('Ошибка при настройке уведомлений:', error);
    ctx.reply('Ошибка при настройке уведомлений');
  }
});

// Команда для админ-панели
bot.command('admin', async (ctx) => {
  const adminChatId = process.env.ADMIN_CHAT_ID;
  
  if (ctx.chat.id.toString() === adminChatId) {
    ctx.reply('🔐 Добро пожаловать в админ-панель!\n\n' +
      'Доступные функции:\n' +
      '- Управление пользователями\n' +
      '- Статистика по боту\n' +
      '- Настройка уведомлений\n' +
      '- Обновления системы');
  } else {
    ctx.reply('❌ У вас нет доступа к админ-панели');
  }
});

// Обработка текстовых сообщений
bot.on('text', async (ctx) => {
  const message = ctx.message.text.toLowerCase();
  
  if (message.includes('привет') || message.includes('здравствуй')) {
    ctx.reply('Привет! Я бот для Авито. Используйте /help для просмотра доступных команд.');
  } else if (message.includes('статистика') || message.includes('отчет')) {
    ctx.reply('📊 Чтобы получить статистику, используйте команду /stats');
  } else {
    ctx.reply('Я не понимаю эту команду. Используйте /help для просмотра доступных команд.');
  }
});

module.exports = bot;