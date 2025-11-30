const express = require('express');
const mongoose = require('mongoose');
const dotenv = require('dotenv');
const { Telegraf } = require('telegraf');

// Загрузка переменных окружения
dotenv.config();

// Импорт основного приложения
const app = require('./app');
const telegramBot = require('./bot');

const PORT = process.env.PORT || 3000;
const MONGODB_URI = process.env.MONGODB_URI || 'mongodb://localhost:27017/avito_bot';

// Подключение к MongoDB
mongoose.connect(MONGODB_URI)
  .then(() => {
    console.log('Подключено к MongoDB');
    
    // Запуск Express сервера
    app.listen(PORT, () => {
      console.log(`Сервер запущен на порту ${PORT}`);
    });
    
    // Запуск Telegram бота
    telegramBot.launch();
    console.log('Telegram бот запущен');
  })
  .catch((error) => {
    console.error('Ошибка подключения к MongoDB:', error);
  });

// graceful shutdown
process.once('SIGINT', () => telegramBot.stop('SIGINT'));
process.once('SIGTERM', () => telegramBot.stop('SIGTERM'));