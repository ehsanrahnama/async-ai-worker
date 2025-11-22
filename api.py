import json
import uuid
import pika
from fastapi import FastAPI, UploadFile, File, Depends
from sqlalchemy.orm import Session
from database import SessionLocal, Task, init_db

app = FastAPI()

init_db()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# RabbitMQ Publisher
def publish_to_rabbitmq(message: dict):
    connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
    channel = connection.channel()
    channel.queue_declare(queue='sql_tasks', durable=True)
    channel.basic_publish(
        exchange='',
        routing_key='sql_tasks',
        body=json.dumps(message),
        properties=pika.BasicProperties(delivery_mode=2)
    )
    connection.close()


@app.post("/predict")
async def create_task(file: UploadFile = File(...), db: Session = Depends(get_db)):
    task_id = str(uuid.uuid4())
    file_path = f"temp_{task_id}_{file.filename}"
    

    with open(file_path, "wb") as f:
        f.write(file.file.read())

    # Insert task into DB
    new_task = Task(id=task_id, status="Pending", file_path=file_path)
    db.add(new_task)
    db.commit() 

    message = {"task_id": task_id, "file_path": file_path}
    publish_to_rabbitmq(message)

    return {"task_id": task_id, "status": "Queued"}


@app.get("/result/{task_id}")
async def get_result(task_id: str, db: Session = Depends(get_db)):

    # fetch task from DB
    task = db.query(Task).filter(Task.id == task_id).first()
    
    if not task:
        return {"error": "Task not found"}
    
    return {
        "task_id": task.id,
        "status": task.status,
        "result": task.result
    }