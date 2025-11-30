const dotenv = require('dotenv');

dotenv.config();

// Базовые URL для API Авито
const AVITO_API_BASE_URL = 'https://api.avito.ru';
const AVITO_AUTH_URL = 'https://api.avito.ru/token';
const AVITO_CORE_API_URL = `${AVITO_API_BASE_URL}/core/v1`;
const AVITO_ANALYTICS_API_URL = `${AVITO_API_BASE_URL}/analytics/v1`;
const AVITO_MESSENGER_API_URL = `${AVITO_API_BASE_URL}/messenger/v1`;

// Конфигурация API Авито
const avitoConfig = {
  clientId: process.env.AVITO_CLIENT_ID,
  clientSecret: process.env.AVITO_CLIENT_SECRET,
  redirectUri: process.env.AVITO_REDIRECT_URI || '',
  authUrl: AVITO_AUTH_URL,
  apiBaseUrl: AVITO_API_BASE_URL,
  coreApiUrl: AVITO_CORE_API_URL,
  analyticsApiUrl: AVITO_ANALYTICS_API_URL,
  messengerApiUrl: AVITO_MESSENGER_API_URL,
  defaultHeaders: {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
  },
  // Время жизни токена (в секундах) - стандартное значение для Avito API
  tokenExpiration: 3600,
  // Период обновления статистики (в миллисекундах)
  statsUpdateInterval: 300000, // 5 минут
  // Период проверки новых сообщений (в миллисекундах)
  messagesCheckInterval: 60000, // 1 минута
  // Ограничения API
  apiLimits: {
    requestsPerMinute: 100,
    requestsPerDay: 10000
  }
};

module.exports = avitoConfig;