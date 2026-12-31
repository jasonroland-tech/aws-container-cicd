from flask import Flask  # get the Flask tool from the toolbox

app = Flask(__name__)  # start a new website and call it "app"

@app.route('/')  # when someone visits the front page, do the thing below
def hello():  # a small job named "hello"
    return "Hello from Dockerized Flask App!"  # the sentence to show them

if __name__ == '__main__':  # only do the next line if I run this file myself
    app.run(host='0.0.0.0', port=5000)  # open for business at window 5000