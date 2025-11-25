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


def upload_and_check(image_path="n01560419_13439.jpeg"):
    # Check if image exists, if not create dummy
    if not os.path.exists(image_path):
        print(f"Image {image_path} not found.")
        if image_path == "test_image.jpg":
            print("Creating dummy image...")
            try:
                from PIL import Image

                img = Image.new("RGB", (100, 100), color="red")
                img.save(image_path)
            except ImportError:
                print("PIL not installed, creating dummy file")
                with open(image_path, "w") as f:
                    f.write("dummy")
        else:
            print("Please provide a valid image path.")
            return

    try:
        # 2. Upload the file
        print(f"Uploading {image_path} to {BASE_URL}/predict...")
        with open(image_path, "rb") as f:
            files = {"file": (image_path, f, "image/jpeg")}
            response = requests.post(f"{BASE_URL}/predict", files=files)

        if response.status_code != 200:
            print(f"Error uploading file: {response.status_code} - {response.text}")
            return

        data = response.json()
        task_id = data.get("task_id")
        print(f"Task created with ID: {task_id}")
        print(f"Initial status: {data.get('status')}")

        # 3. Check status loop
        for _ in range(5):  # Wait a bit longer for inference
            check_status(task_id)
            time.sleep(2)

    finally:
        # Cleanup only if it was the dummy test image
        if image_path == "test_image.jpg" and os.path.exists(image_path):
            os.remove(image_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Client for AsyncBrain API")
    parser.add_argument("--task-id", help="Check status of a specific task ID")
    parser.add_argument(
        "--image",
        help="Path to the image file to upload",
        default="n01560419_13439.jpeg",
    )
    args = parser.parse_args()

    if args.task_id:
        check_status(args.task_id)
    else:
        upload_and_check(args.image)
