// Форматирование чисел с пробелами в качестве разделителей тысяч
const formatNumber = (num) => {
  return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
};

// Форматирование даты в русском формате
const formatDate = (date) => {
  return new Date(date).toLocaleDateString('ru-RU');
};

// Форматирование даты и времени в русском формате
const formatDateTime = (date) => {
  return new Date(date).toLocaleString('ru-RU');
};

// Форматирование цены в российском формате
const formatPrice = (price, currency = '₽') => {
  return `${formatNumber(price)} ${currency}`;
};

// Проверка, является ли строка валидным ID в Telegram
const isValidTelegramId = (id) => {
  return /^[0-9]+$/.test(id) && id.length > 0;
};

// Проверка, является ли строка валидным ID пользователя Авито
const isValidAvitoId = (id) => {
  return /^[a-zA-Z0-9_-]+$/.test(id) && id.length > 0;
};

// Генерация уникального ID
const generateId = () => {
  return Date.now().toString(36) + Math.random().toString(36).substr(2);
};

// Проверка, является ли пользователь администратором
const isAdmin = (telegramId) => {
  return telegramId === process.env.ADMIN_CHAT_ID;
};

// Обработка ошибок
const handleAsyncError = (fn) => {
  return (req, res, next) => {
    Promise.resolve(fn(req, res, next)).catch(next);
  };
};

// Определение типа устройства по user agent
const getDeviceType = (userAgent) => {
  if (/mobile/i.test(userAgent)) {
    return 'mobile';
  } else if (/tablet/i.test(userAgent)) {
    return 'tablet';
  }
  return 'desktop';
};

module.exports = {
  formatNumber,
  formatDate,
  formatDateTime,
  formatPrice,
  isValidTelegramId,
  isValidAvitoId,
  generateId,
  isAdmin,
  handleAsyncError,
  getDeviceType
};