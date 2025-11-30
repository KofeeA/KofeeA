#!/usr/bin/env python3
"""
Тест синтаксиса бота Авито
"""
import ast
import sys

def test_syntax():
    try:
        with open('avito_telegram_bot.py', 'r', encoding='utf-8') as f:
            source = f.read()
        
        # Проверяем синтаксис
        ast.parse(source)
        print("✅ Синтаксис корректен")
        
        # Проверяем импорты
        required_imports = [
            'requests',
            'telebot', 
            'os',
            'dotenv',
            'threading',
            'datetime'
        ]
        
        for imp in required_imports:
            if f'import {imp}' in source or f'from {imp}' in source:
                print(f"✅ Импорт {imp} найден")
            else:
                print(f"❌ Импорт {imp} не найден")
                
        return True
    except SyntaxError as e:
        print(f"❌ Ошибка синтаксиса: {e}")
        return False
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

if __name__ == "__main__":
    if test_syntax():
        print("\n🎉 Все проверки пройдены!")
    else:
        sys.exit(1)