const axios = require('axios');
const dotenv = require('dotenv');

dotenv.config();

class AvitoService {
  constructor() {
    this.clientId = process.env.AVITO_CLIENT_ID;
    this.clientSecret = process.env.AVITO_CLIENT_SECRET;
    this.accessToken = null;
    this.tokenExpiration = null;
  }

  // Получить токен доступа к API Авито
  async getAccessToken() {
    // Проверяем, не истек ли срок действия текущего токена
    if (this.accessToken && this.tokenExpiration && new Date() < this.tokenExpiration) {
      return this.accessToken;
    }

    try {
      const response = await axios.post('https://api.avito.ru/token', null, {
        params: {
          grant_type: 'client_credentials',
          client_id: this.clientId,
          client_secret: this.clientSecret
        },
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded'
        }
      });

      const data = response.data;
      this.accessToken = data.access_token;
      // Устанавливаем время истечения токена за 100 секунд до истечения (чтобы был запас)
      this.tokenExpiration = new Date(Date.now() + (data.expires_in - 100) * 1000);

      return this.accessToken;
    } catch (error) {
      console.error('Ошибка при получении токена доступа к API Авито:', error);
      throw new Error('Не удалось получить токен доступа к API Авито');
    }
  }

  // Получить профиль пользователя Авито
  async getUserProfile(accessToken) {
    try {
      const response = await axios.get('https://api.avito.ru/core/v1/user', {
        headers: {
          'Authorization': `Bearer ${accessToken}`
        }
      });

      return response.data;
    } catch (error) {
      console.error('Ошибка при получении профиля пользователя Авито:', error);
      throw new Error('Не удалось получить профиль пользователя Авито');
    }
  }

  // Получить список объявлений пользователя
  async getUserAds(accessToken) {
    try {
      const response = await axios.get('https://api.avito.ru/core/v1/accounts/{account_id}/items', {
        headers: {
          'Authorization': `Bearer ${accessToken}`
        }
      });

      return response.data;
    } catch (error) {
      console.error('Ошибка при получении объявлений пользователя Авито:', error);
      throw new Error('Не удалось получить объявления пользователя Авито');
    }
  }

  // Получить статистику по объявлениям
  async getAdStats(accessToken, adIds) {
    try {
      const response = await axios.post('https://api.avito.ru/analytics/v1/accounts/{account_id}/items/stats', {
        item_ids: adIds
      }, {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        }
      });

      return response.data;
    } catch (error) {
      console.error('Ошибка при получении статистики объявлений Авито:', error);
      throw new Error('Не удалось получить статистику объявлений Авито');
    }
  }

  // Получить новые сообщения
  async getNewMessages(accessToken) {
    try {
      const response = await axios.get('https://api.avito.ru/messenger/v1/accounts/{account_id}/chats', {
        headers: {
          'Authorization': `Bearer ${accessToken}`
        }
      });

      return response.data;
    } catch (error) {
      console.error('Ошибка при получении сообщений Авито:', error);
      throw new Error('Не удалось получить сообщения Авито');
    }
  }

  // Отправить сообщение пользователю
  async sendMessage(accessToken, chatId, message) {
    try {
      const response = await axios.post('https://api.avito.ru/messenger/v1/accounts/{account_id}/chats/{chat_id}/messages', {
        text: message
      }, {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        },
        params: {
          chat_id: chatId
        }
      });

      return response.data;
    } catch (error) {
      console.error('Ошибка при отправке сообщения Авито:', error);
      throw new Error('Не удалось отправить сообщение Авито');
    }
  }

  // Интеграция с другими методами API Авито может быть добавлена по мере необходимости
}

module.exports = new AvitoService();