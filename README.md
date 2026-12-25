# DayPilot 🗓️

**DayPilot** is a Telegram assistant designed to help users organize their daily activities, manage tasks, track deadlines, and plan their schedules.

The bot allows users to manage their personal tasks and weekly schedules directly through Telegram. It also automatically generates a daily plan based on the user's tasks and available time.

## 🤖 Live Bot

**Telegram:** https://t.me/DayPilotAssistantBot

To start using the bot, open it in Telegram and send:

`/start`

## ✨ Features

### 1. Task Management

* Create personal tasks.
* Set task deadlines.
* Specify estimated task duration.
* View all saved tasks.
* Mark tasks as completed.
* Delete tasks.
* Track task completion statistics.

### 2. Automatic Reminders

* Background reminder system.
* Notifications 30 minutes before a task deadline.
* Notifications when a deadline has already arrived.
* Automatic checking of pending tasks every 30 seconds.

### 3. Weekly Schedule

* Create a personal weekly schedule using text messages.
* Add multiple time intervals for one day.
* Identify study, work, and free periods.
* View and update the saved schedule.
* Detect overlapping time intervals.

Example:

`On Monday I have classes from 14:00 to 20:00.`

### 4. Daily Planning

* Generate a daily plan based on saved tasks.
* Consider existing schedule blocks.
* Display planned activities and available time.
* Identify tasks that could not be scheduled.

### 5. Personal Statistics

* Total number of tasks.
* Completed tasks.
* Pending tasks.
* Overall completion percentage.

### 6. Data Storage

* SQLite database.
* Individual user data.
* Persistent database storage on Railway.

## 🛠️ Technology Stack

| Technology    | Purpose                    |
| ------------- | -------------------------- |
| Python 3.12+  | Main programming language  |
| aiogram 3     | Telegram Bot API framework |
| SQLite        | Database                   |
| asyncio       | Asynchronous operations    |
| python-dotenv | Environment configuration  |
| Railway       | Cloud deployment           |
| GitHub        | Source code management     |

## 📁 Project Structure

```text
DayPilot/
│
├── handlers/
│   ├── general.py
│   ├── tasks.py
│   ├── schedule.py
│   └── planner.py
│
├── services/
│   ├── planner.py
│   └── schedule_parser.py
│
├── bot.py
├── config.py
├── database.py
├── scheduler.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 📌 Bot Commands

| Command       | Description                          |
| ------------- | ------------------------------------ |
| `/start`      | Start the bot and open the main menu |
| `/help`       | Display available features           |
| `/add`        | Create a new task                    |
| `/tasks`      | View saved tasks                     |
| `/schedule`   | Create or update weekly schedule     |
| `/myschedule` | View weekly schedule                 |
| `/plan`       | Generate a daily plan                |
| `/stats`      | View task statistics                 |
| `/cancel`     | Cancel the current operation         |

The bot also provides an interactive keyboard menu.

## ⚙️ Local Installation

### Requirements

* Python 3.12 or newer.
* A Telegram Bot Token from [@BotFather](https://t.me/BotFather).

### 1. Clone the repository

```bash
git clone https://github.com/wwsoda-mans/DayPilot.git
cd DayPilot
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root directory:

```env
BOT_TOKEN=your_telegram_bot_token
DATABASE_PATH=daypilot.db
TIMEZONE=Asia/Almaty
```

Never publish your actual bot token or `.env` file.

### 5. Run the bot

```bash
python bot.py
```

## ☁️ Deployment

DayPilot is deployed on **Railway** and connected to the GitHub repository.

The cloud deployment allows the bot to operate independently of the developer's computer.

Deployment configuration:

* Application entry point: `bot.py`
* Dependencies: `requirements.txt`
* Database: SQLite
* Persistent storage: Railway Volume mounted at `/data`
* Database path: `/data/daypilot.db`
* Time zone: `Asia/Almaty`

The bot uses Telegram long polling to receive updates and runs its reminder scheduler as a background asynchronous task.

## 🔐 Privacy and Data

* Each user's tasks and schedule are associated with their Telegram user ID.
* Database operations filter personal records by user ID.
* Bot credentials are stored in environment variables.
* Persistent storage is used to retain database information across container restarts.

## 👨‍💻 Project

**Project Name:** DayPilot
**Type:** Telegram Productivity Assistant
**Repository:** https://github.com/wwsoda-mans/DayPilot
**Live Bot:** https://t.me/DayPilotAssistantBot

---

*DayPilot — Organize your day. Stay on track.*
