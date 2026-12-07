# game_data.py — данные игры (предметы, техники, NPC, сцены, концовки)

ITEMS = {
    "bread": {"name": "Лепёшка", "price": 30, "type": "food", "hp": 10, "desc": "Восстанавливает 10 HP"},
    "water": {"name": "Вода", "price": 15, "type": "food", "hp": 5, "desc": "Восстанавливает 5 HP"},
    "plov": {"name": "Плов", "price": 120, "type": "food", "hp": 40, "desc": "Сытная еда, +40 HP"},
    "bandage": {"name": "Бинт", "price": 50, "type": "med", "hp": 25, "desc": "Восстанавливает 25 HP"},
    "potion": {"name": "Настойка", "price": 200, "type": "med", "hp": 60, "desc": "Восстанавливает 60 HP"},
    "kunai": {"name": "Кунай", "price": 200, "type": "weapon", "atk": 5, "desc": "Оружие +5 к силе"},
    "shuriken": {"name": "Сюрикен", "price": 150, "type": "weapon", "atk": 3, "desc": "Оружие +3 к силе"},
    "jacket": {"name": "Куртка", "price": 500, "type": "clothes", "def": 5, "desc": "Одежда +5 к защите"},
    "phone": {"name": "Телефон", "price": 3000, "type": "tool", "desc": "Средство связи"},
    "scroll": {"name": "Свиток", "price": 800, "type": "special", "desc": "Содержит секрет техники"},
}

TECHNIQUES = {
    "substitution": {"name": "Замена", "cost": 5, "req": {"control": 3}, "desc": "Базовая техника уклонения. Тратит 5 чакры.", "type": "ninjutsu"},
    "clone": {"name": "Клон", "cost": 10, "req": {"control": 6}, "desc": "Создаёт клона. Тратит 10 чакры.", "type": "ninjutsu"},
    "transformation": {"name": "Превращение", "cost": 8, "req": {"control": 8}, "desc": "Меняет внешность. Тратит 8 чакры.", "type": "ninjutsu"},
    "chakra_control": {"name": "Контроль чакры", "cost": 0, "req": {"control": 10}, "desc": "Пассивно увеличивает макс. чакру на 10.", "type": "passive"},
    "fireball": {"name": "Огненный шар", "cost": 20, "req": {"control": 15, "chakra": 30}, "desc": "Стихия огня. Тратит 20 чакры, наносит урон.", "type": "ninjutsu"},
    "water_wall": {"name": "Водяная стена", "cost": 18, "req": {"control": 15, "chakra": 30}, "desc": "Стихия воды. Защита. Тратит 18 чакры.", "type": "ninjutsu"},
    "sharingan": {"name": "Шаринган", "cost": 0, "req": {"control": 25, "intellect": 20}, "desc": "Додзюцу. Пассивно улучшает восприятие.", "type": "dojutsu"},
    "sage_mode": {"name": "Режим мудреца", "cost": 50, "req": {"control": 40, "chakra": 100, "intellect": 30}, "desc": "Усиление всех характеристик. Тратит 50 чакры.", "type": "special"},
}

NPCS = {
    "aigerim": {"name": "Айгерим", "age": 24, "job": "Продавец на базаре", "character": "Добрая, но осторожная", "bio": "Знакомая Бекнура с детства. Работает на базаре."},
    "azamat": {"name": "Азамат", "age": 27, "job": "Тренер по единоборствам", "character": "Строгий, справедливый", "bio": "Может научить тайдзюцу."},
    "nurse": {"name": "Мээрим", "age": 30, "job": "Медсестра", "character": "Заботливая", "bio": "Работает в городской больнице."},
}

SCENES = {
    "start": {"location": "Бишкек, квартира Бекнура", "text": "Утро в Бишкеке. Бекнур просыпается в съёмной квартире.\nДенег мало, аренда 700 сом в день. Сегодня нужно решить, чем заняться.", "choices": [
        {"t": "Пойти на работу (зарплата 800)", "effects": {"money": 800, "hour": 8}, "next": "after_work"},
        {"t": "Тренироваться во дворе", "effects": {"stats.control": 1, "stats.strength": 1, "hour": 3}, "next": "training"},
        {"t": "Пойти на базар", "effects": {"hour": 2}, "next": "bazaar"},
    ]},
    "after_work": {"location": "Улица Бишкека", "text": "Тяжёлый день. Ты получил 800 сом. По пути домой чувствуешь странную энергию в теле.", "choices": [
        {"t": "Прислушаться к энергии", "effects": {"stats.chakra": 5, "flags": {"awakened": True}}, "next": "awakening"},
        {"t": "Игнорировать, пойти домой", "effects": {}, "next": "home"},
    ]},
    "training": {"location": "Двор", "text": "Ты тренировался. Контроль чакры вырос. Внутри что-то просыпается.", "choices": [
        {"t": "Попробовать медитацию", "effects": {"stats.control": 2, "stats.chakra": 5, "flags": {"awakened": True}}, "next": "awakening"},
        {"t": "Закончить", "effects": {}, "next": "home"},
    ]},
    "bazaar": {"location": "Ошский базар, Бишкек", "text": "Базар шумит. Ты встречаешь Айгерим — знакомую с детства.", "choices": [
        {"t": "Поздороваться", "effects": {"relations.aigerim": 5}, "next": "home"},
        {"t": "Купить продукты (100 сом)", "effects": {"money": -100, "inventory": {"bread": 2, "water": 2}}, "next": "home"},
        {"t": "Пройти мимо", "effects": {"relations.aigerim": -3}, "next": "home"},
    ]},
    "awakening": {"location": "Двор", "text": "Энергия вспыхивает! Ты чувствуешь чакру.\nСистема: 'Пробуждение завершено. Доступна техника Замены (нужен контроль 3)'.", "choices": [
        {"t": "Тренировать контроль", "effects": {"stats.control": 2}, "next": "home"},
        {"t": "Изучить Замену", "effects": {"learn": "substitution"}, "next": "home"},
        {"t": "Пойти к Азамату (тренер)", "effects": {"hour": 2}, "next": "azamat_meet"},
    ]},
    "azamat_meet": {"location": "Спортзал Азамата", "text": "Азамат смотрит на тебя: 'Хочешь научиться драться? Приходи завтра, покажу пару приёмов.'", "choices": [
        {"t": "Согласиться", "effects": {"relations.azamat": 10, "flags": {"azamat_agreed": True}}, "next": "home"},
        {"t": "Отказаться", "effects": {"relations.azamat": -5}, "next": "home"},
    ]},
    "home": {"location": "Квартира Бекнура", "text": "Ты дома. День прошёл. Можно отдохнуть или заняться делами.", "choices": [
        {"t": "Лечь спать (новый день, -700 аренда)", "effects": {"sleep": True}, "next": "start"},
        {"t": "Тренироваться", "effects": {"stats.control": 1, "hour": 2}, "next": "home"},
        {"t": "Проверить технику", "effects": {}, "next": "tech_practice"},
    ]},
    "tech_practice": {"location": "Квартира", "text": "Ты пытаешься тренировать техники. Что попробуешь?", "choices": [
        {"t": "Тренировать контроль чакры", "effects": {"stats.control": 2, "stats.chakra": 3}, "next": "home"},
        {"t": "Тренировать силу", "effects": {"stats.strength": 2, "stats.hp": -10}, "next": "home"},
        {"t": "Вернуться", "effects": {}, "next": "home"},
    ]},
}

ENDINGS = {
    "normal_life": "Ты прожил обычную жизнь. Без славы, но в покое.",
    "rich": "Ты разбогател. Деньги стали твоей силой.",
    "hero": "Ты защищал людей. Тебя помнят.",
    "death": "Ты погиб. История обрывается.",
    "hokage_kg": "Ты стал легендой Кыргызстана.",
}
