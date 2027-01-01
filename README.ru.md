# Fun Games · Party Pack 01

[English](README.md) · **Русский**

Пять игр и три инструмента для [Fun](https://github.com/Danko118/Fun) 1.0.0. Версия пака 0.2.0. Автор Danko118. Разработано совместно с ИИ.

## Установка

1. Сохраните результаты и остановите сервер.
2. Скопируйте нужные папки из `games/` в каталог `games/` платформы. Пример пути после установки — `games/fuse/game.py`. Не заменяйте существующие модули без резервной копии.
3. Из корня Fun выполните `start.bat validate` или `sh start.sh validate`, затем запустите Fun как обычно. Пересборка клиента не требуется.

Код модулей выполняется на сервере и в браузере. Устанавливайте только доверенные файлы.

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

Язык игрового экрана определяется настройками Fun. В каталоге названия и правила двуязычные. В четырёх модулях текст хранится в environments/party/data.json. Первые две строки каждого массива — русский и английский тексты. В crown добавлена пара для награды.

При потере соединения отсчёт продолжается. Отправленные действия сохраняются в памяти сервера. Неотправленный рисунок или текст теряется при перезагрузке. Окончательный выход или исключение участника завершает игру с накопленными очками. Инструменты не меняют счёт.

[Запуск тестов](README.md#tests)

[PolyForm Noncommercial 1.0.0](LICENSE)

## Дополнительные наборы 18+

В играх [Карты против всех](games/punchline/rules.md) и [Король вечеринки](games/crown/rules.md) по умолчанию выбрана «Вечеринка». Для игры с матом и интимными шутками перед запуском выберите **18+ После полуночи / After Dark**. Вопросы и маркировку видят все, включая зрителей на ТВ. Проверки возраста нет.

Для семейной установки пропустите обе папки `environments/after_dark`. При обновлении сохраните свои изменения, установите обе обновлённые игры и перенесите старые папки `punchline_18` и `crown_18` за пределы `games/`. Перезапустите Fun.
