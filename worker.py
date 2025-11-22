import pika
import json
import time
from database import SessionLocal, Task

# RabbitMQ Consumer
connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
channel = connection.channel()
channel.queue_declare(queue='sql_tasks', durable=True)
channel.basic_qos(prefetch_count=1)

print("Worker started...")

def mock_deep_learning(path):
    time.sleep(5) 
    return "Golden Retriever (99%)"

def callback(ch, method, properties, body):
    payload = json.loads(body)
    task_id = payload['task_id']

    # Create a new DB session
    db = SessionLocal()
    
    try:
        print(f"Processing -> {task_id}")
        

        task_record = db.query(Task).filter(Task.id == task_id).first()
        if task_record:
            task_record.status = "Processing"
            db.commit()
        

        ai_result = mock_deep_learning(payload['file_path'])
        
    
        task_record.status = "Completed"
        task_record.result = ai_result
        db.commit()
        
        print(f" [Done] DB Updated for {task_id}")
        
        # Approve RabbitMQ
        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        print(f"Error: {e}")
        db.rollback() 
        task_record = db.query(Task).filter(Task.id == task_id).first()
        if task_record:
            task_record.status = "Failed"
            task_record.result = str(e)
            db.commit()
            
    finally:
        db.close() 

channel.basic_consume(queue='sql_tasks', on_message_callback=callback)
channel.start_consuming()