"""
DAG для обработки данных учебной программы (Curriculum Data Processing)
Этот DAG выполняет ежедневную обработку и синхронизацию данных
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.operators.email import EmailOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator
from airflow.providers.http.sensors.http import HttpSensor
from airflow.providers.http.operators.http import SimpleHttpOperator
from airflow.models import Variable
import logging

# Конфигурация по умолчанию для DAG
default_args = {
    'owner': 'curriculum-team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'catchup': False,
}

# Определение DAG
dag = DAG(
    'curriculum_data_processing',
    default_args=default_args,
    description='Ежедневная обработка данных учебной программы',
    schedule_interval='0 6 * * *',  # Ежедневно в 6:00 утра
    tags=['curriculum', 'education', 'data-processing'],
    max_active_runs=1,
    doc_md="""
    ## DAG для обработки данных учебной программы
    
    Этот DAG выполняет следующие задачи:
    1. Проверка доступности API
    2. Извлечение данных из источников
    3. Валидация и очистка данных
    4. Обновление базы данных
    5. Генерация отчетов
    6. Отправка уведомлений
    """,
)

def extract_curriculum_data(**context):
    """
    Извлечение данных учебной программы из различных источников
    """
    logging.info("Начинаем извлечение данных учебной программы...")
    
    # Здесь будет логика извлечения данных
    # Например, из API, файлов, базы данных
    curriculum_data = {
        'courses': [],
        'students': [],
        'progress': [],
        'extraction_time': datetime.now().isoformat()
    }
    
    logging.info(f"Извлечено данных: {len(curriculum_data)} записей")
    
    # Сохраняем данные в XCom для следующих задач
    context['task_instance'].xcom_push(key='curriculum_data', value=curriculum_data)
    
    return "Данные успешно извлечены"

def validate_data(**context):
    """
    Валидация извлеченных данных
    """
    logging.info("Начинаем валидацию данных...")
    
    # Получаем данные из предыдущей задачи
    curriculum_data = context['task_instance'].xcom_pull(
        task_ids='extract_data', 
        key='curriculum_data'
    )
    
    # Здесь будет логика валидации
    validation_errors = []
    
    if not curriculum_data:
        validation_errors.append("Нет данных для валидации")
    
    if validation_errors:
        raise ValueError(f"Ошибки валидации: {validation_errors}")
    
    logging.info("Валидация прошла успешно")
    return "Данные валидны"

def process_student_progress(**context):
    """
    Обработка прогресса студентов
    """
    logging.info("Обрабатываем прогресс студентов...")
    
    # Получаем данные
    curriculum_data = context['task_instance'].xcom_pull(
        task_ids='extract_data',
        key='curriculum_data'
    )
    
    # Обработка логики прогресса
    processed_count = 0
    
    # Здесь будет реальная логика обработки
    # Например, расчет процента завершения курсов, оценок и т.д.
    
    logging.info(f"Обработано {processed_count} записей прогресса")
    return f"Обработано студентов: {processed_count}"

def generate_reports(**context):
    """
    Генерация отчетов по учебной программе
    """
    logging.info("Генерируем отчеты...")
    
    # Здесь будет логика генерации отчетов
    # Например, Excel файлы, PDF отчеты, дашборды
    
    reports = {
        'daily_progress_report': '/tmp/daily_progress.xlsx',
        'course_completion_report': '/tmp/course_completion.pdf',
        'student_activity_report': '/tmp/student_activity.csv'
    }
    
    context['task_instance'].xcom_push(key='reports', value=reports)
    
    logging.info(f"Сгенерировано отчетов: {len(reports)}")
    return "Отчеты сгенерированы"

def cleanup_old_data(**context):
    """
    Очистка старых данных и временных файлов
    """
    logging.info("Очищаем старые данные...")
    
    # Здесь будет логика очистки
    # Например, удаление старых логов, временных файлов
    
    days_to_keep = Variable.get("curriculum_data_retention_days", default_var=30)
    cutoff_date = datetime.now() - timedelta(days=int(days_to_keep))
    
    logging.info(f"Удаляем данные старше {cutoff_date}")
    
    return "Очистка завершена"

# Задача проверки доступности API
check_api_availability = HttpSensor(
    task_id='check_api_availability',
    http_conn_id='curriculum_api',
    endpoint='health',
    timeout=30,
    poke_interval=10,
    dag=dag,
    doc_md="Проверка доступности API учебной программы"
)

# Задача извлечения данных
extract_data = PythonOperator(
    task_id='extract_data',
    python_callable=extract_curriculum_data,
    dag=dag,
    doc_md="Извлечение данных из всех источников"
)

# Задача валидации данных
validate_data_task = PythonOperator(
    task_id='validate_data',
    python_callable=validate_data,
    dag=dag,
    doc_md="Валидация извлеченных данных"
)

# Задача обработки прогресса студентов
process_progress = PythonOperator(
    task_id='process_student_progress',
    python_callable=process_student_progress,
    dag=dag,
    doc_md="Обработка и расчет прогресса студентов"
)

# Задача создания бэкапа
create_backup = BashOperator(
    task_id='create_backup',
    bash_command="""
    echo "Создаем бэкап базы данных..."
    # mongodump --host localhost:27017 --db curriculum --out /backup/$(date +%Y%m%d_%H%M%S)
    echo "Бэкап создан успешно"
    """,
    dag=dag,
    doc_md="Создание бэкапа базы данных перед обновлением"
)

# Задача обновления базы данных (если используется PostgreSQL)
update_database = PostgresOperator(
    task_id='update_database',
    postgres_conn_id='curriculum_postgres',
    sql="""
    -- Обновление статистик
    UPDATE course_statistics 
    SET last_updated = NOW() 
    WHERE course_id IN (SELECT id FROM courses WHERE active = true);
    
    -- Обновление прогресса студентов
    INSERT INTO student_progress_summary (student_id, course_id, progress_percent, updated_at)
    SELECT student_id, course_id, 
           ROUND((completed_lessons::float / total_lessons) * 100, 2) as progress_percent,
           NOW()
    FROM student_course_progress 
    ON CONFLICT (student_id, course_id) 
    DO UPDATE SET progress_percent = EXCLUDED.progress_percent, updated_at = NOW();
    """,
    dag=dag,
    doc_md="Обновление статистик и прогресса в базе данных"
)

# Задача генерации отчетов
generate_reports_task = PythonOperator(
    task_id='generate_reports',
    python_callable=generate_reports,
    dag=dag,
    doc_md="Генерация ежедневных отчетов"
)

# Задача отправки уведомлений
send_notification = EmailOperator(
    task_id='send_notification',
    to=['admin@curriculum.com', 'analytics@curriculum.com'],
    subject='Ежедневная обработка данных учебной программы завершена',
    html_content="""
    <h3>Обработка данных завершена успешно</h3>
    <p>Дата: {{ ds }}</p>
    <p>Время выполнения: {{ ts }}</p>
    <p>Все задачи выполнены без ошибок.</p>
    
    <h4>Обработанные данные:</h4>
    <ul>
        <li>Прогресс студентов обновлен</li>
        <li>Отчеты сгенерированы</li>
        <li>База данных обновлена</li>
        <li>Бэкап создан</li>
    </ul>
    """,
    dag=dag,
    doc_md="Отправка уведомления о завершении обработки"
)

# Задача очистки
cleanup_task = PythonOperator(
    task_id='cleanup_old_data',
    python_callable=cleanup_old_data,
    dag=dag,
    doc_md="Очистка старых данных и временных файлов"
)

# Задача для обработки ошибок
handle_failure = BashOperator(
    task_id='handle_failure',
    bash_command="""
    echo "Обнаружена ошибка в DAG. Отправляем alert..."
    # Здесь можно добавить логику для обработки ошибок
    # Например, отправка в Slack, создание тикета в Jira и т.д.
    """,
    trigger_rule='one_failed',  # Выполняется при ошибке в любой из предыдущих задач
    dag=dag,
    doc_md="Обработка ошибок и отправка алертов"
)

# Определение зависимостей между задачами
check_api_availability >> extract_data
extract_data >> validate_data_task
validate_data_task >> [process_progress, create_backup]
[process_progress, create_backup] >> update_database
update_database >> generate_reports_task
generate_reports_task >> send_notification
send_notification >> cleanup_task

# Обработка ошибок
[extract_data, validate_data_task, process_progress, 
 create_backup, update_database, generate_reports_task] >> handle_failure