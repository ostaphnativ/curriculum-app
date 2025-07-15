# Airflow DAG для обработки данных учебной программы

Этот проект содержит DAG (Directed Acyclic Graph) для Apache Airflow, предназначенный для автоматизации обработки данных учебной программы.

## 📋 Содержание

- [Обзор](#обзор)
- [Структура проекта](#структура-проекта)
- [Установка и настройка](#установка-и-настройка)
- [Запуск](#запуск)
- [Использование](#использование)
- [Мониторинг](#мониторинг)
- [Настройки](#настройки)

## 🔍 Обзор

DAG `curriculum_data_processing` выполняет следующие задачи:

1. **Проверка доступности API** - проверяет состояние API учебной программы
2. **Извлечение данных** - собирает данные из различных источников
3. **Валидация данных** - проверяет качество и целостность данных
4. **Обработка прогресса студентов** - вычисляет метрики прогресса
5. **Создание бэкапа** - создает резервную копию базы данных
6. **Обновление базы данных** - обновляет статистики и метрики
7. **Генерация отчетов** - создает ежедневные отчеты
8. **Отправка уведомлений** - уведомляет о завершении обработки
9. **Очистка данных** - удаляет устаревшие данные

## 📁 Структура проекта

```
devops/airflow/
├── dags/
│   └── curriculum_dag.py       # Основной DAG файл
├── docker-compose.airflow.yml  # Docker Compose для Airflow
├── requirements.txt            # Python зависимости
├── .env                       # Переменные окружения
├── README.md                  # Этот файл
├── logs/                      # Логи Airflow (создается автоматически)
├── plugins/                   # Плагины Airflow (создается автоматически)
└── config/                    # Конфигурационные файлы (создается автоматически)
```

## ⚙️ Установка и настройка

### Предварительные требования

- Docker и Docker Compose
- Минимум 4GB RAM
- Минимум 2 CPU cores
- Минимум 10GB свободного места на диске

### Шаг 1: Клонирование и подготовка

```bash
# Перейдите в директорию Airflow
cd devops/airflow

# Создайте необходимые директории
mkdir -p dags logs plugins config

# Установите правильные права доступа
echo -e "AIRFLOW_UID=$(id -u)" > .env
```

### Шаг 2: Настройка переменных окружения

Отредактируйте файл `.env` и укажите ваши настройки:

```bash
# Email настройки для уведомлений
AIRFLOW_SMTP_USER=your-email@gmail.com
AIRFLOW_SMTP_PASSWORD=your-app-password

# Подключения к базам данных вашего проекта
CURRICULUM_API_HOST=http://your-api-host:5000
CURRICULUM_POSTGRES_HOST=your-postgres-host
CURRICULUM_POSTGRES_USER=your-db-user
CURRICULUM_POSTGRES_PASSWORD=your-db-password
```

### Шаг 3: Настройка подключений в Airflow

После запуска Airflow необходимо настроить подключения:

1. Откройте веб-интерфейс Airflow: http://localhost:8080
2. Войдите как admin/admin
3. Перейдите в Admin → Connections
4. Добавьте следующие подключения:

#### Подключение к API учебной программы:
- Connection Id: `curriculum_api`
- Connection Type: `HTTP`
- Host: `localhost` (или ваш хост API)
- Port: `5000`

#### Подключение к PostgreSQL:
- Connection Id: `curriculum_postgres`
- Connection Type: `Postgres`
- Host: `localhost` (или ваш хост PostgreSQL)
- Database: `curriculum`
- Login: `curriculum_user`
- Password: `curriculum_password`
- Port: `5432`

## 🚀 Запуск

### Запуск через Docker Compose

```bash
# Инициализация Airflow (первый запуск)
docker-compose -f docker-compose.airflow.yml up airflow-init

# Запуск всех сервисов
docker-compose -f docker-compose.airflow.yml up -d

# Проверка статуса сервисов
docker-compose -f docker-compose.airflow.yml ps
```

### Доступ к интерфейсам

- **Airflow Web UI**: http://localhost:8080 (admin/admin)
- **Flower (мониторинг Celery)**: http://localhost:5555

### Остановка сервисов

```bash
# Остановка всех сервисов
docker-compose -f docker-compose.airflow.yml down

# Остановка с удалением volumes (внимание: удалит все данные!)
docker-compose -f docker-compose.airflow.yml down --volumes
```

## 📊 Использование

### Ручной запуск DAG

1. Откройте веб-интерфейс Airflow
2. Найдите DAG `curriculum_data_processing`
3. Включите DAG (переключатель слева от названия)
4. Нажмите кнопку "Trigger DAG" для ручного запуска

### Расписание выполнения

DAG настроен на ежедневный запуск в 6:00 утра. Расписание можно изменить в файле `curriculum_dag.py`:

```python
schedule_interval='0 6 * * *'  # Ежедневно в 6:00
```

Примеры других расписаний:
- `'0 */4 * * *'` - каждые 4 часа
- `'0 0 * * 1'` - каждый понедельник в полночь
- `'@daily'` - ежедневно в полночь
- `'@hourly'` - каждый час

### Мониторинг выполнения

#### Просмотр логов
1. В веб-интерфейсе откройте DAG
2. Нажмите на конкретную задачу
3. Выберите "Log" для просмотра логов

#### Просмотр графа выполнения
- Graph View: показывает текущее состояние всех задач
- Tree View: показывает историю выполнений
- Gantt Chart: показывает временные рамки выполнения

## 🔧 Настройки

### Переменные Airflow

Добавьте переменные в Admin → Variables:

- `curriculum_data_retention_days`: количество дней хранения данных (по умолчанию 30)

### Настройка email уведомлений

1. Настройте SMTP в переменных окружения
2. Добавьте получателей в задачу `send_notification`
3. Настройте шаблон письма в DAG файле

### Конфигурация задач

Основные параметры можно изменить в `default_args`:

```python
default_args = {
    'owner': 'curriculum-team',
    'retries': 2,                    # Количество повторов при ошибке
    'retry_delay': timedelta(minutes=5),  # Задержка между повторами
    'email_on_failure': True,        # Отправка email при ошибке
    'email_on_retry': False,         # Отправка email при повторе
}
```

## 🚨 Устранение неполадок

### Частые проблемы

**1. DAG не отображается в интерфейсе**
- Проверьте синтаксис Python файла
- Убедитесь, что файл находится в папке `dags/`
- Проверьте логи scheduler'а

**2. Ошибки подключения к базе данных**
- Проверьте настройки подключений в Admin → Connections
- Убедитесь, что база данных доступна из контейнера Airflow

**3. Проблемы с правами доступа**
```bash
# Исправление прав доступа
sudo chown -R $USER:$USER logs dags plugins
```

**4. Недостаточно ресурсов**
- Увеличьте выделенную Docker память (минимум 4GB)
- Проверьте доступное место на диске

### Логи

Основные файлы логов:
- Scheduler: `logs/scheduler/`
- Webserver: `logs/webserver/`
- Task logs: `logs/dag_id/task_id/`

### Полезные команды

```bash
# Просмотр логов scheduler'а
docker-compose -f docker-compose.airflow.yml logs airflow-scheduler

# Подключение к контейнеру Airflow
docker-compose -f docker-compose.airflow.yml exec airflow-webserver bash

# Тестирование DAG
docker-compose -f docker-compose.airflow.yml exec airflow-webserver airflow dags test curriculum_data_processing 2024-01-01

# Тестирование отдельной задачи
docker-compose -f docker-compose.airflow.yml exec airflow-webserver airflow tasks test curriculum_data_processing extract_data 2024-01-01
```

## 📚 Дополнительные ресурсы

- [Официальная документация Apache Airflow](https://airflow.apache.org/docs/)
- [Airflow Docker Compose Guide](https://airflow.apache.org/docs/apache-airflow/stable/howto/docker-compose/index.html)
- [Best Practices для Airflow](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html)

## 🤝 Поддержка

При возникновении проблем:
1. Проверьте логи Airflow
2. Убедитесь в правильности настроек подключений
3. Проверьте доступность внешних сервисов
4. Обратитесь к документации или создайте issue в репозитории