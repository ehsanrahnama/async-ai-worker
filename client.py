import requests
import time
import os
import argparse

BASE_URL = "http://127.0.0.1:8000"

def check_status(task_id):
    print(f"Checking status for task {task_id}...")
    response = requests.get(f"{BASE_URL}/result/{task_id}")
    if response.status_code == 200:
        result_data = response.json()
        print(f"Current status: {result_data.get('status')}")
        if result_data.get("result"):
                print(f"Result: {result_data.get('result')}")
    else:
        print(f"Error checking status: {response.status_code} - {response.text}")

def upload_and_check():
    # 1. Create a dummy file
    filename = "test_data.txt"
    with open(filename, "w") as f:
        f.write("This is some test data for the API.")

    try:
        # 2. Upload the file
        print(f"Uploading {filename} to {BASE_URL}/predict...")
        with open(filename, "rb") as f:
            files = {"file": (filename, f, "text/plain")}
            response = requests.post(f"{BASE_URL}/predict", files=files)
        
        if response.status_code != 200:
            print(f"Error uploading file: {response.status_code} - {response.text}")
            return

        data = response.json()
        task_id = data.get("task_id")
        print(f"Task created with ID: {task_id}")
        print(f"Initial status: {data.get('status')}")

        # 3. Check status loop
        for _ in range(5):
            check_status(task_id)
            time.sleep(1)

    finally:
        # Cleanup
        if os.path.exists(filename):
            os.remove(filename)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Client for AsyncBrain API")
    parser.add_argument("--task-id", help="Check status of a specific task ID")
    args = parser.parse_args()

    if args.task_id:
        check_status(args.task_id)
    else:
        upload_and_check()
