from flask import Flask, render_template, request, redirect, flash
import boto3
import uuid
from botocore.exceptions import ClientError
from config import AWS_REGION, TABLE_NAME

app = Flask(__name__)

app.secret_key = "cloud-todo-secret-key"


dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)

table = dynamodb.Table(TABLE_NAME)

@app.route("/")
def home():

    response = table.scan()

    tasks = response.get("Items", [])

    total_tasks = len(tasks)
    completed_tasks = sum(
        1 for task in tasks
        if task.get("completed", False)
    )

    pending_tasks = total_tasks - completed_tasks

    return render_template(
        "index.html",
        tasks=tasks,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks
    )


@app.route("/add", methods=["POST"])
@app.route("/add", methods=["POST"])
@app.route("/add", methods=["POST"])
def add_task():

    task = request.form.get("task")

    if not task:
        flash("Please enter a task.", "error")
        return redirect("/")

    try:

        table.put_item(
            Item={
                "user_id": "user1",
                "task_id": str(uuid.uuid4()),
                "task": task
            }
        )

        flash("Task added successfully!", "success")

    except ClientError as e:

        print("DynamoDB error:", e)

        flash("Unable to add task. Please try again.", "error")

    return redirect("/")

@app.route("/complete/<task_id>")
@app.route("/complete/<task_id>")
def complete_task(task_id):

    try:

        table.update_item(
            Key={
                "user_id": "user1",
                "task_id": task_id
            },
            UpdateExpression="SET completed = :value",
            ExpressionAttributeValues={
                ":value": True
            }
        )

        flash("Task completed successfully!", "success")

    except ClientError as e:

        print("DynamoDB error:", e)

        flash("Unable to complete task. Please try again.", "error")

    return redirect("/")


@app.route("/clear-completed")
@app.route("/clear-completed")
def clear_completed():

    try:

        response = table.scan()

        tasks = response.get("Items", [])

        for task in tasks:

            if task.get("completed", False):

                table.delete_item(
                    Key={
                        "user_id": "user1",
                        "task_id": task["task_id"]
                    }
                )

        flash("Completed tasks cleared successfully!", "success")

    except ClientError as e:

        print("DynamoDB error:", e)

        flash(
            "Unable to clear completed tasks. Please try again.",
            "error"
        )

    return redirect("/")



@app.route("/edit/<task_id>")
def edit_task(task_id):

    response = table.get_item(
        Key={
            "user_id": "user1",
            "task_id": task_id
        }
    )

    task = response.get("Item")

    if not task:
        return redirect("/")

    return render_template("edit.html", task=task)


@app.route("/update/<task_id>", methods=["POST"])
@app.route("/update/<task_id>", methods=["POST"])
def update_task(task_id):

    new_task = request.form.get("task")

    if not new_task:
        flash("Task cannot be empty.", "error")
        return redirect("/")

    try:

        table.update_item(
            Key={
                "user_id": "user1",
                "task_id": task_id
            },
            UpdateExpression="SET #task = :task",
            ExpressionAttributeNames={
                "#task": "task"
            },
            ExpressionAttributeValues={
                ":task": new_task
            }
        )

        flash("Task updated successfully!", "success")

    except ClientError as e:

        print("DynamoDB error:", e)

        flash("Unable to update task. Please try again.", "error")

    return redirect("/")


@app.route("/delete/<task_id>")
@app.route("/delete/<task_id>")
def delete_task(task_id):

    try:

        table.delete_item(
            Key={
                "user_id": "user1",
                "task_id": task_id
            }
        )

        flash("Task deleted successfully!", "success")

    except ClientError as e:

        print("DynamoDB error:", e)

        flash("Unable to delete task. Please try again.", "error")

    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)