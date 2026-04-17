from flask import Flask, request

app = Flask(__name__)

@app.post("/payos")
def payos():
    data = request.json
    print(data)
    return "OK"

app.run(port=5000)