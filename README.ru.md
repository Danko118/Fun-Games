# Fun Games · Party Packs 01–03

[English](README.md) · **Русский**

15 игр и три инструмента для [Fun](https://github.com/Danko118/Fun) 1.0.0. Версия пака 0.4.1. Автор Danko118. Разработано совместно с ИИ.

## Установка

1. Сохраните результаты и остановите сервер.
2. Скопируйте нужные папки из `games/` в каталог `games/` платформы. Пример пути после установки — `games/fuse/game.py`. Не заменяйте существующие модули без резервной копии.
3. Из корня Fun выполните `start.bat validate` или `sh start.sh validate`, затем запустите Fun как обычно. Пересборка клиента не требуется.

Код модулей выполняется на сервере и в браузере. Устанавливайте только доверенные файлы.

## Party Pack 03 · Карты

| | Правила | Игроки |
| --- | --- | --- |
| <img width="112" src="games/poker/assets/cover.svg" alt=""> | [Покер · Техасский холдем](games/poker/rules.md) | 2–6 |
| <img width="112" src="games/durak/assets/cover.svg" alt=""> | [Дурак · Подкидной или переводной · 36/52 карты](games/durak/rules.md) | 2–6 |

Игры используют колоду из Fun 1.0.0. На ТВ виден общий стол. Карты на руках до вскрытия видит только владелец. В покере используются виртуальные фишки. Для короткой партии вчетвером попробуйте 6 раздач по 200 фишек на игрока. В дураке подсвечены доступные карты. Обновление страницы восстанавливает руку, таймер хода продолжает идти.

## Party Pack 02

Для четверых попробуйте начать с «Дилеммы», затем сыграть в «Анонимку» и разбиться на две команды в «Объясни за минуту». В «Бункере» два места на всю компанию.

| | Правила | Игроки |
| --- | --- | --- |
| <img width="112" src="games/decoy/assets/cover.svg" alt=""> | [Под прикрытием](games/decoy/rules.md) | 3–12 |
| <img width="112" src="games/fork/assets/cover.svg" alt=""> | [Дилемма](games/fork/rules.md) | 3–32 |
| <img width="112" src="games/never/assets/cover.svg" alt=""> | [Я никогда не…](games/never/rules.md) | 2–32 |
| <img width="112" src="games/whosaid/assets/cover.svg" alt=""> | [Анонимка](games/whosaid/rules.md) | 3–16 |
| <img width="112" src="games/describe/assets/cover.svg" alt=""> | [Объясни за минуту](games/describe/rules.md) | 4–20 |
| <img width="112" src="games/reflex/assets/cover.svg" alt=""> | [Реакция](games/reflex/rules.md) | 2–16 |
| <img width="112" src="games/dare/assets/cover.svg" alt=""> | [Правда или действие](games/dare/rules.md) | 2–16 |
| <img width="112" src="games/shelter/assets/cover.svg" alt=""> | [Бункер на четверых](games/shelter/rules.md) | 4–12 |

Обычный набор выбирается по умолчанию. Вариант «18+ После полуночи» есть у всех игр этого выпуска, кроме «Реакции» и «Бункера». В «Я никогда не…» перед игрой проверьте, включён ли показ имён. Личные вопросы можно пропускать. В «Анонимке» авторы раскрываются после голосования.

## Party Pack 01

| | Правила | Игроки |
| --- | --- | --- |
| <img width="112" src="games/fuse/assets/cover.svg" alt=""> | [Передай бомбу](games/fuse/rules.md) | 2–16 |
| <img width="112" src="games/spy/assets/cover.svg" alt=""> | [Кто шпион?](games/spy/rules.md) | 3–16 |
| <img width="112" src="games/punchline/assets/cover.svg" alt=""> | [Карты против всех](games/punchline/rules.md) | 3–16 |
| <img width="112" src="games/relayink/assets/cover.svg" alt=""> | [Испорченный рисунок](games/relayink/rules.md) | 4–12 |
| <img width="112" src="games/crown/assets/cover.svg" alt=""> | [Король вечеринки](games/crown/rules.md) | 3–32 |
| <img width="112" src="games/fun_dice/assets/cover.svg" alt=""> | [Кубики](games/fun_dice/rules.md) | 1–32 |
| <img width="112" src="games/wheel/assets/cover.svg" alt=""> | [Колесо фортуны](games/wheel/rules.md) | 1–32 |
| <img width="112" src="games/teams/assets/cover.svg" alt=""> | [Генератор команд](games/teams/rules.md) | 2–64 |

Язык игрового экрана определяется настройками Fun. В каталоге названия и правила двуязычные. В одиннадцати модулях текст хранится в environments/party/data.json. Первые две строки каждого массива — русский и английский тексты. В crown добавлена пара для награды.

При потере соединения отсчёт продолжается. Отправленные действия сохраняются в памяти сервера. Неотправленный рисунок или текст теряется при перезагрузке. Окончательный выход или исключение участника завершает игру с накопленными очками. Инструменты не меняют счёт.

[Запуск тестов](README.md#tests)

[PolyForm Noncommercial 1.0.0](LICENSE)

## Дополнительные наборы 18+

В играх [Карты против всех](games/punchline/rules.md) и [Король вечеринки](games/crown/rules.md) по умолчанию выбрана «Вечеринка». Для игры с матом и интимными шутками перед запуском выберите **18+ После полуночи / After Dark**. Вопросы и маркировку видят все, включая зрителей на ТВ. Проверки возраста нет.

Для семейной установки пропустите все папки `environments/after_dark`. При обновлении сохраните свои изменения, установите обе обновлённые игры и перенесите старые папки `punchline_18` и `crown_18` за пределы `games/`. Перезапустите Fun.
