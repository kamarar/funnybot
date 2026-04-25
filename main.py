import telebot
from telebot import types
import random
import json
import os

class GameBot:
    def __init__(self, token):
        self.bot = telebot.TeleBot(token)
        self.scores_file = 'scores.json'
        self.scores = self.load_scores()
        self.setup_handlers()
    
    def load_scores(self):
        """Загружает статистику игроков"""
        if os.path.exists(self.scores_file):
            with open(self.scores_file, 'r') as f:
                return json.load(f)
        return {}
    
    def save_scores(self):
        """Сохраняет статистику"""
        with open(self.scores_file, 'w') as f:
            json.dump(self.scores, f)
    
    def get_user_score(self, user_id):
        """Получает статистику пользователя"""
        user_id = str(user_id)
        if user_id not in self.scores:
            self.scores[user_id] = {'wins': 0, 'losses': 0, 'draws': 0}
        return self.scores[user_id]
    
    def setup_handlers(self):
        @self.bot.message_handler(commands=['start'])
        def start(message):
            self.show_menu(message)
        
        @self.bot.message_handler(commands=['stats'])
        def stats(message):
            self.show_stats(message)
        
        @self.bot.message_handler(func=lambda message: True)
        def handle_game(message):
            self.process_game(message)
    
    def show_menu(self, message):
        """Главное меню с играми"""
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        games = [
            '✊ Камень-Ножницы-Бумага',
            '🪙 Подбросить монетку',
            '🎲 Бросок кубика',
            '🔢 Угадай число',
            '📊 Моя статистика'
        ]
        for game in games:
            markup.add(types.KeyboardButton(game))
        
        self.bot.send_message(
            message.chat.id,
            "🎮 *Добро пожаловать в игровой бот!*\n\n"
            "Выбери игру из меню ниже:",
            reply_markup=markup,
            parse_mode='Markdown'
        )
    
    def process_game(self, message):
        text = message.text
        user_id = str(message.from_user.id)
        
        if text == '✊ Камень-Ножницы-Бумага':
            self.play_rps(message)
        
        elif text == '🪙 Подбросить монетку':
            self.play_coin(message)
        
        elif text == '🎲 Бросок кубика':
            self.play_dice(message)
        
        elif text == '🔢 Угадай число':
            self.start_number_game(message)
        
        elif text == '📊 Моя статистика':
            self.show_stats(message)
        
        elif text.startswith('Угадал') or text.startswith('Число'):
            self.check_guess(message)
        
        elif text == '🔙 Назад в меню':
            self.show_menu(message)
    
    # 🎮 ИГРА 1: Камень-Ножницы-Бумага
    def play_rps(self, message):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=3)
        choices = ['✊ Камень', '✂️ Ножницы', '📄 Бумага', '🔙 Назад в меню']
        for choice in choices:
            markup.add(types.KeyboardButton(choice))
        
        self.bot.send_message(
            message.chat.id,
            "Выбери свой ход:",
            reply_markup=markup
        )
        self.bot.register_next_step_handler(message, self.rps_result)
    
    def rps_result(self, message):
        user_choice = message.text
        choices_map = {
            '✊ Камень': 'камень',
            '✂️ Ножницы': 'ножницы',
            '📄 Бумага': 'бумага'
        }
        
        if user_choice not in choices_map:
            self.show_menu(message)
            return
        
        user = choices_map[user_choice]
        bot_choice = random.choice(['камень', 'ножницы', 'бумага'])
        
        # Определяем победителя
        if user == bot_choice:
            result = "ничья"
            emoji = "🤝"
            self.update_score(message.from_user.id, 'draw')
        elif (user == 'камень' and bot_choice == 'ножницы') or \
             (user == 'ножницы' and bot_choice == 'бумага') or \
             (user == 'бумага' and bot_choice == 'камень'):
            result = "победа"
            emoji = "🎉"
            self.update_score(message.from_user.id, 'win')
        else:
            result = "поражение"
            emoji = "😢"
            self.update_score(message.from_user.id, 'loss')
        
        # Эмодзи для ходов
        emojis = {'камень': '✊', 'ножницы': '✂️', 'бумага': '📄'}
        
        response = (f"{emoji} *Результат:*\n\n"
                   f"Твой ход: {emojis[user]} {user}\n"
                   f"Мой ход: {emojis[bot_choice]} {bot_choice}\n\n"
                   f"*{result.upper()}!*")
        
        self.bot.send_message(message.chat.id, response, parse_mode='Markdown')
        self.show_menu(message)
    
    # 🪙 ИГРА 2: Подбрасывание монетки
    def play_coin(self, message):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add('Орёл', 'Решка', '🔙 Назад в меню')
        
        self.bot.send_message(
            message.chat.id,
            "🪙 Выбери: Орёл или Решка?",
            reply_markup=markup
        )
        self.bot.register_next_step_handler(message, self.coin_result)
    
    def coin_result(self, message):
        user_choice = message.text
        
        if user_choice not in ['Орёл', 'Решка']:
            self.show_menu(message)
            return
        
        result = random.choice(['Орёл', 'Решка'])
        
        if user_choice == result:
            self.update_score(message.from_user.id, 'win')
            response = f"🪙 Монетка показала *{result}*!\n\n🎉 Ты угадал! +1 победа"
        else:
            self.update_score(message.from_user.id, 'loss')
            response = f"🪙 Монетка показала *{result}*!\n\n😢 Ты не угадал..."
        
        self.bot.send_message(message.chat.id, response, parse_mode='Markdown')
        self.show_menu(message)
    
    # 🎲 ИГРА 3: Бросок кубика
    def play_dice(self, message):
        user_roll = random.randint(1, 6)
        bot_roll = random.randint(1, 6)
        
        if user_roll > bot_roll:
            result = "победа"
            emoji = "🎉"
            self.update_score(message.from_user.id, 'win')
        elif user_roll < bot_roll:
            result = "поражение"
            emoji = "😢"
            self.update_score(message.from_user.id, 'loss')
        else:
            result = "ничья"
            emoji = "🤝"
            self.update_score(message.from_user.id, 'draw')
        
        # Визуализация кубиков
        dice_faces = {
            1: "⚀", 2: "⚁", 3: "⚂",
            4: "⚃", 5: "⚄", 6: "⚅"
        }
        
        response = (f"{emoji} *Бросок кубика*\n\n"
                   f"Твой бросок: {dice_faces[user_roll]} *{user_roll}*\n"
                   f"Мой бросок: {dice_faces[bot_roll]} *{bot_roll}*\n\n"
                   f"*{result.upper()}!*")
        
        self.bot.send_message(message.chat.id, response, parse_mode='Markdown')
        self.show_menu(message)
    
    # 🔢 ИГРА 4: Угадай число
    def start_number_game(self, message):
        secret_number = random.randint(1, 10)
        # Сохраняем загаданное число для этого пользователя
        if not hasattr(self, 'secret_numbers'):
            self.secret_numbers = {}
        self.secret_numbers[message.from_user.id] = secret_number
        
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=5)
        buttons = [str(i) for i in range(1, 11)] + ['🔙 Назад в меню']
        markup.add(*buttons)
        
        self.bot.send_message(
            message.chat.id,
            f"🔢 Я загадал число от 1 до 10!\nПопробуй угадать:",
            reply_markup=markup
        )
    
    def check_guess(self, message):
        try:
            guess = int(message.text)
            user_id = message.from_user.id
            
            if not hasattr(self, 'secret_numbers') or user_id not in self.secret_numbers:
                self.start_number_game(message)
                return
            
            secret = self.secret_numbers[user_id]
            
            if guess == secret:
                self.update_score(user_id, 'win')
                response = f"🎉 *Правильно!* Число было {secret}!\nТы угадал с 1 попытки!"
                del self.secret_numbers[user_id]
                self.bot.send_message(message.chat.id, response, parse_mode='Markdown')
                self.show_menu(message)
            else:
                self.update_score(user_id, 'loss')
                hint = "больше" if guess < secret else "меньше"
                response = f"❌ Не угадал! Загаданное число *{hint}*, чем {guess}\nПопробуй еще раз /start"
                self.bot.send_message(message.chat.id, response, parse_mode='Markdown')
                # Очищаем загаданное число для новой игры
                if user_id in self.secret_numbers:
                    del self.secret_numbers[user_id]
                self.show_menu(message)
        except ValueError:
            self.show_menu(message)
    
    def update_score(self, user_id, result):
        """Обновляет статистику"""
        user_id = str(user_id)
        if user_id not in self.scores:
            self.scores[user_id] = {'wins': 0, 'losses': 0, 'draws': 0}
        
        if result == 'win':
            self.scores[user_id]['wins'] += 1
        elif result == 'loss':
            self.scores[user_id]['losses'] += 1
        elif result == 'draw':
            self.scores[user_id]['draws'] += 1
        
        self.save_scores()
    
    def show_stats(self, message):
        """Показывает статистику игрока"""
        user_id = str(message.from_user.id)
        stats = self.get_user_score(user_id)
        
        total_games = stats['wins'] + stats['losses'] + stats['draws']
        win_rate = (stats['wins'] / total_games * 100) if total_games > 0 else 0
        
        response = (f"📊 *Твоя статистика*\n\n"
                   f"🏆 Побед: *{stats['wins']}*\n"
                   f"💔 Поражений: *{stats['losses']}*\n"
                   f"🤝 Ничьих: *{stats['draws']}*\n"
                   f"📈 Всего игр: *{total_games}*\n"
                   f"⭐ Процент побед: *{win_rate:.1f}%*")
        
        self.bot.send_message(message.chat.id, response, parse_mode='Markdown')
    
    def run(self):
        print("🎮 Бот с играми запущен!")
        self.bot.infinity_polling()


# Запуск бота
if __name__ == '__main__':
    # Замени на свой токен!
    TOKEN = 'YOUR_BOT_TOKEN_HERE'
    bot = GameBot(TOKEN)
    bot.run()