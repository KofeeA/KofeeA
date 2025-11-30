const express = require('express');
const dotenv = require('dotenv');

dotenv.config();

const app = express();

// Middleware для парсинга JSON
app.use(express.json());

// Простой маршрут для проверки работоспособности
app.get('/health', (req, res) => {
  res.status(200).json({ status: 'OK', message: 'Сервер работает' });
});

// Маршруты для уведомлений, статистики и админ-панели
const notificationRoutes = require('./routes/notificationRoutes');
const statsRoutes = require('./routes/statsRoutes');
const adminRoutes = require('./routes/adminRoutes');

app.use('/api/notifications', notificationRoutes);
app.use('/api/stats', statsRoutes);
app.use('/api/admin', adminRoutes);

module.exports = app;