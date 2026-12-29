from flask import Flask, render_template, request, jsonify, redirect, url_for
from pymongo import MongoClient
from pymongo.errors import PyMongoError
import json
from dotenv import load_dotenv
import os
import re

app = Flask(__name__)

MONGO_URI = os.environ.get("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["flask_database"]
collection = db["users"]

client.admin.command("ping")
print("Mongodb connected Successfully")

@app.route('/api')
def api():

        with open('data.json','r') as file:
            data = json.load(file)
            return jsonify(data)

@app.route('/todo')
def todo():
    return render_template('todo.html')

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/submit',methods=['POST'])
def submit():
    name = request.form.get('name','').strip()
    email = request.form.get('email','').strip()

    try:
       if not name:
         raise ValueError('Name is required')
       if not re.fullmatch(r"[A-Za-z][A-Za-z .'-]*", name):
         raise ValueError('Name should contain only letters')
       if not email:
         raise ValueError(' Email is required')
       if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
         raise ValueError('Please enter valid email address')
    #  return render_template('index.html')
       collection.insert_one({"name": name, "email": email})

       return redirect(url_for('success'))
    except (ValueError, PyMongoError) as e:
       return render_template('index.html',error=str(e), name=name,email=email)

@app.route('/success')
def success():
      return render_template('success.html')

@app.route('/submittodoitem', methods=['POST'])
def submit_todo_item():

    data = request.get_json()

    itemName = data.get('itemName')
    itemDescription = data.get('itemDescription')

    todo_collection = db["todo_items"]

    todo_collection.insert_one({
        "itemName": itemName,
        "itemDescription": itemDescription
    })

    return jsonify({
        "message": "To-Do item saved successfully"
    }), 201

if __name__=='__main__':
    app.run(debug=True)
