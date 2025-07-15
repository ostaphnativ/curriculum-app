#!/bin/bash

# Скрипт для запуска Apache Airflow
# Использование: ./start.sh [команда]
# Команды: init, up, down, logs, status

set -e

COMPOSE_FILE="docker-compose.airflow.yml"

# Функция для отображения справки
show_help() {
    echo "Использование: $0 [команда]"
    echo ""
    echo "Команды:"
    echo "  init      - Инициализация Airflow (первый запуск)"
    echo "  up        - Запуск всех сервисов Airflow"
    echo "  down      - Остановка всех сервисов"
    echo "  logs      - Просмотр логов"
    echo "  status    - Показать статус сервисов"
    echo "  restart   - Перезапуск сервисов"
    echo "  clean     - Остановка и удаление всех данных (ВНИМАНИЕ!)"
    echo "  help      - Показать эту справку"
    echo ""
    echo "Примеры:"
    echo "  $0 init           # Первоначальная настройка"
    echo "  $0 up             # Запуск Airflow"
    echo "  $0 logs scheduler # Просмотр логов scheduler'а"
}

# Функция для проверки зависимостей
check_dependencies() {
    if ! command -v docker &> /dev/null; then
        echo "❌ Docker не установлен. Пожалуйста, установите Docker."
        exit 1
    fi

    if ! command -v docker-compose &> /dev/null; then
        echo "❌ Docker Compose не установлен. Пожалуйста, установите Docker Compose."
        exit 1
    fi

    echo "✅ Зависимости проверены успешно"
}

# Функция инициализации
init_airflow() {
    echo "🚀 Инициализация Apache Airflow..."
    
    # Создание необходимых директорий
    echo "📁 Создание директорий..."
    mkdir -p dags logs plugins config
    
    # Установка прав доступа
    echo "🔐 Настройка прав доступа..."
    if [[ -f .env ]]; then
        source .env
    fi
    
    if [[ -z "${AIRFLOW_UID}" ]]; then
        echo "AIRFLOW_UID=$(id -u)" >> .env
        echo "AIRFLOW_GID=0" >> .env
    fi
    
    # Инициализация базы данных Airflow
    echo "💾 Инициализация базы данных..."
    docker-compose -f $COMPOSE_FILE up airflow-init
    
    echo "✅ Инициализация завершена!"
    echo ""
    echo "Теперь вы можете запустить Airflow командой: $0 up"
}

# Функция запуска сервисов
start_services() {
    echo "🚀 Запуск Apache Airflow..."
    docker-compose -f $COMPOSE_FILE up -d
    
    echo "⏳ Ожидание запуска сервисов..."
    sleep 10
    
    echo "📊 Статус сервисов:"
    docker-compose -f $COMPOSE_FILE ps
    
    echo ""
    echo "✅ Airflow запущен успешно!"
    echo "🌐 Веб-интерфейс: http://localhost:8080"
    echo "👤 Логин: admin"
    echo "🔑 Пароль: admin"
}

# Функция остановки сервисов
stop_services() {
    echo "🛑 Остановка Apache Airflow..."
    docker-compose -f $COMPOSE_FILE down
    echo "✅ Сервисы остановлены"
}

# Функция просмотра логов
show_logs() {
    local service=${1:-}
    if [[ -n "$service" ]]; then
        echo "📄 Просмотр логов сервиса: $service"
        docker-compose -f $COMPOSE_FILE logs -f $service
    else
        echo "📄 Просмотр всех логов"
        docker-compose -f $COMPOSE_FILE logs -f
    fi
}

# Функция показа статуса
show_status() {
    echo "📊 Статус сервисов Apache Airflow:"
    docker-compose -f $COMPOSE_FILE ps
    
    echo ""
    echo "🐳 Использование ресурсов Docker:"
    docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}" $(docker-compose -f $COMPOSE_FILE ps -q) 2>/dev/null || echo "Нет запущенных контейнеров"
}

# Функция перезапуска
restart_services() {
    echo "🔄 Перезапуск Apache Airflow..."
    docker-compose -f $COMPOSE_FILE restart
    echo "✅ Сервисы перезапущены"
}

# Функция очистки (удаление всех данных)
clean_all() {
    echo "⚠️  ВНИМАНИЕ: Эта операция удалит ВСЕ данные Airflow!"
    read -p "Вы уверены? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "🧹 Очистка всех данных..."
        docker-compose -f $COMPOSE_FILE down --volumes --remove-orphans
        docker system prune -f
        echo "✅ Очистка завершена"
    else
        echo "❌ Операция отменена"
    fi
}

# Основная логика
main() {
    local command=${1:-help}
    
    # Проверка зависимостей для всех команд кроме help
    if [[ "$command" != "help" ]]; then
        check_dependencies
    fi
    
    case $command in
        init)
            init_airflow
            ;;
        up|start)
            start_services
            ;;
        down|stop)
            stop_services
            ;;
        logs)
            show_logs ${2:-}
            ;;
        status)
            show_status
            ;;
        restart)
            restart_services
            ;;
        clean)
            clean_all
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            echo "❌ Неизвестная команда: $command"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

# Запуск основной функции
main "$@"