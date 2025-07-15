"""
Простой пример DAG для демонстрации основных возможностей Apache Airflow
Этот DAG подходит для изучения основ Airflow
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.operators.dummy import DummyOperator

# Конфигурация по умолчанию
default_args = {
    'owner': 'airflow-beginner',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=2),
}

# Создание DAG
dag = DAG(
    'simple_example_dag',
    default_args=default_args,
    description='Простой пример DAG для изучения Airflow',
    schedule_interval=timedelta(hours=1),  # Выполняется каждый час
    tags=['example', 'tutorial', 'beginner'],
    catchup=False,
)

def greet():
    """Простая функция приветствия"""
    print("Привет из Airflow!")
    print("Этот DAG выполняется успешно!")
    return "Приветствие завершено"

def process_data():
    """Имитация обработки данных"""
    import time
    import random
    
    print("Начинаем обработку данных...")
    
    # Имитируем работу с данными
    data = [random.randint(1, 100) for _ in range(10)]
    print(f"Сгенерированы данные: {data}")
    
    # Имитируем время обработки
    time.sleep(2)
    
    # Простая обработка
    result = {
        'sum': sum(data),
        'avg': sum(data) / len(data),
        'max': max(data),
        'min': min(data)
    }
    
    print(f"Результат обработки: {result}")
    return result

def save_result(**context):
    """Сохранение результата"""
    # Получаем результат из предыдущей задачи
    result = context['task_instance'].xcom_pull(task_ids='process_data_task')
    
    print(f"Сохраняем результат: {result}")
    
    # Здесь можно добавить код для сохранения в базу данных
    # Например:
    # save_to_database(result)
    
    return "Результат сохранен"

# Задача начала (dummy)
start_task = DummyOperator(
    task_id='start',
    dag=dag,
)

# Задача приветствия
greet_task = PythonOperator(
    task_id='greet_task',
    python_callable=greet,
    dag=dag,
)

# Задача с bash командой
bash_task = BashOperator(
    task_id='bash_task',
    bash_command='echo "Выполняем bash команду!" && date',
    dag=dag,
)

# Задача обработки данных
process_data_task = PythonOperator(
    task_id='process_data_task',
    python_callable=process_data,
    dag=dag,
)

# Задача сохранения результата
save_task = PythonOperator(
    task_id='save_task',
    python_callable=save_result,
    dag=dag,
)

# Задача завершения
end_task = DummyOperator(
    task_id='end',
    dag=dag,
)

# Определение зависимостей (последовательность выполнения)
start_task >> greet_task >> bash_task >> process_data_task >> save_task >> end_task