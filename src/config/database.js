const mongoose = require('mongoose');
const dotenv = require('dotenv');

dotenv.config();

const connectDB = async () => {
  try {
    const conn = await mongoose.connect(process.env.MONGODB_URI, {
      useNewUrlParser: true,
      useUnifiedTopology: true,
    });

    console.log(`База данных подключена: ${conn.connection.host}`);
  } catch (error) {
    console.error(`Ошибка подключения к базе данных: ${error.message}`);
    process.exit(1);
  }
};

module.exports = connectDB;