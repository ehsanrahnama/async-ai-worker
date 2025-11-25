# Async AI Worker

This repo is a scalable asynchronous task processing system designed to handle heavy computational workloads, such as deep learning inference, without blocking the main application. It utilizes FastAPI for a responsive REST API, RabbitMQ for reliable message queuing, and a dedicated background worker to process tasks asynchronously, ensuring high performance and responsiveness.

## Handling Deep Learning Tasks in Event Loop

To handle deep learning tasks within an event loop (like in Python's `asyncio`), it is crucial to avoid blocking the loop with heavy CPU-bound operations. Since deep learning inference is typically synchronous and computationally intensive, running it directly in the main thread would freeze the application, making it unresponsive to other requests. The best practice is to offload these tasks to a separate thread or process using `await loop.run_in_executor(None, func)`, or ideally, decouple them entirely using a message queue and background workers (as implemented in this project). This architecture ensures that the API remains fast and responsive while heavy computations are processed independently.

## how to run 


1. run rabbitmq server with docker
```bash
docker run -d --rm --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management
```

2. run api
```bash
uvicorn main:app --reload
```


3. run worker
```bash
python worker.py
```

4. run client 
```bash
python client.py
```
