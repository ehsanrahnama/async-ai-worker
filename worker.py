import pika
import json
import time
import torch
import torchvision.transforms as transforms
from torchvision import models
from PIL import Image
import io
from database import SessionLocal, Task

# RabbitMQ Consumer
connection = pika.BlockingConnection(pika.ConnectionParameters("localhost"))
channel = connection.channel()
channel.queue_declare(queue="sql_tasks", durable=True)
channel.basic_qos(prefetch_count=1)

print("Worker started...")

# Load pre-trained model
print("Loading ResNet18 model...")
model = models.resnet18(pretrained=True)
model.eval()

# Define transforms
transform = transforms.Compose(
    [
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ]
)

# Load ImageNet labels
try:
    import requests

    LABELS_URL = (
        "https://raw.githubusercontent.com/pytorch/hub/master/imagenet_classes.txt"
    )
    labels = requests.get(LABELS_URL).text.splitlines()
except:
    labels = [str(i) for i in range(1000)]


def predict_image(image_path):
    try:
        image = Image.open(image_path)
        # Handle RGBA images
        if image.mode != "RGB":
            image = image.convert("RGB")

        input_tensor = transform(image)
        input_batch = input_tensor.unsqueeze(
            0
        )  # create a mini-batch as expected by the model

        if torch.cuda.is_available():
            input_batch = input_batch.to("cuda")
            model.to("cuda")

        with torch.no_grad():
            output = model(input_batch)

        # Tensor of shape 1000, with confidence scores over Imagenet's 1000 classes
        probabilities = torch.nn.functional.softmax(output[0], dim=0)

        top5_prob, top5_catid = torch.topk(probabilities, 1)

        predicted_label = labels[top5_catid[0]]
        confidence = top5_prob[0].item() * 100

        return f"{predicted_label} ({confidence:.2f}%)"
    except Exception as e:
        return f"Error processing image: {e}"


def callback(ch, method, properties, body):
    payload = json.loads(body)
    task_id = payload["task_id"]

    # Create a new DB session
    db = SessionLocal()

    try:
        print(f"Processing -> {task_id}")

        task_record = db.query(Task).filter(Task.id == task_id).first()
        if task_record:
            task_record.status = "Processing"
            db.commit()

        # Run inference
        ai_result = predict_image(payload["file_path"])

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


channel.basic_consume(queue="sql_tasks", on_message_callback=callback)
channel.start_consuming()
