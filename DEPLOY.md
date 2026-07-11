# 🚀 Деплой бота 24/7 (бесплатно)

Бот работает через **long polling** — публичный IP, домен и открытые порты не нужны.
Достаточно любой Linux-машины с интернетом.

## Где хостить бесплатно 24/7 — сравнение

| Платформа | Бесплатно навсегда? | Плюсы | Минусы |
|-----------|:---:|-------|--------|
| **Oracle Cloud Always Free** | ✅ да | Полноценная VM (ARM Ampere: до 4 ядер / 24 ГБ ОЗУ). Идеально для 24/7 | Нужна карта для верификации; ARM-ёмкость иногда «Out of capacity» |
| **Google Cloud Free** | ✅ да | VM `e2-micro` в отдельных регионах США, always free | 1 ГБ ОЗУ, слабее Oracle |
| **Fly.io** | ⚠️ частично | Простой деплой из Dockerfile, есть бесплатный лимит | Требует карту, лимиты небольшие |
| **Koyeb** | ⚠️ частично | 1 бесплатный сервис, деплой из Git/Docker | Ограничения ресурсов |
| **Railway / Render** | ❌ нет | Очень удобны | Free-план засыпает или только триал-кредиты — для polling-бота не подходит |
| **PythonAnywhere Free** | ❌ нет | — | Always-on задачи только на платном тарифе |
| **Свой ПК / Raspberry Pi** | ✅ да | Ничего не платить | Должен быть всегда включён |

**Рекомендация:** Oracle Cloud Always Free (ARM VM). Если ARM «Out of capacity» —
берите 2 × AMD `VM.Standard.E2.1.Micro` (тоже always free) или Google Cloud `e2-micro`.

---

## Вариант A. Oracle Cloud (Ubuntu VM + systemd) — рекомендую

### 1. Создать VM
1. Зарегистрируйтесь на <https://www.oracle.com/cloud/free/> (нужна карта — списаний нет).
2. **Create a VM instance** → образ **Canonical Ubuntu 22.04**.
3. Shape: **Ampere (ARM)** `VM.Standard.A1.Flex`, 1 OCPU / 6 ГБ — с запасом.
   Если недоступно — `VM.Standard.E2.1.Micro` (AMD, always free).
4. Скачайте приватный SSH-ключ при создании.
5. Подключитесь: `ssh -i ключ.key ubuntu@<PUBLIC_IP>`

### 2. Установить окружение
```bash
sudo apt update && sudo apt install -y python3 python3-venv git
git clone <URL-вашего-репозитория> barbershop-bot
cd barbershop-bot
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### 3. Указать токен
```bash
cp .env.example .env
nano .env          # впишите BOT_TOKEN=... от @BotFather
```

### 4. Запустить как сервис (автозапуск + рестарт при падении)
```bash
sudo cp deploy/barbershop-bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now barbershop-bot
```

### 5. Проверить
```bash
systemctl status barbershop-bot        # active (running)
journalctl -u barbershop-bot -f        # живой лог; в нём "Run polling for bot @..."
```

Готово — бот работает 24/7 и сам поднимается после перезагрузки сервера.

> Путь в юните — `/home/ubuntu/barbershop-bot`. Если склонировали в другое место
> или под другим пользователем — поправьте `WorkingDirectory`, `ExecStart`, `User`
> в `deploy/barbershop-bot.service`.

**Обновить бота после изменений:**
```bash
cd ~/barbershop-bot && git pull && sudo systemctl restart barbershop-bot
```

---

## Вариант B. Docker (Oracle, Fly.io, Koyeb, любой VPS)

```bash
docker build -t barbershop-bot .
docker run -d --name barbershop-bot --restart=always \
  --env-file .env \
  -v $(pwd)/data:/app \
  barbershop-bot
```
`-v .../data:/app` сохраняет `barbershop.db` между перезапусками контейнера.

---

## Частые вопросы

**«Бот отвечает дважды / конфликт 409»** — где-то запущена вторая копия бота
с тем же токеном. Токен = ровно один активный процесс. Остановите лишние.

**Данные записей** лежат в `barbershop.db` рядом с ботом. Бэкап — просто копия файла.

**Токен нельзя коммитить** — он только в `.env` (уже в `.gitignore`).
