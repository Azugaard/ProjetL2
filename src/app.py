import flask as flk
from flask_socketio import SocketIO

app = flk.Flask(__name__)
socketio = SocketIO(app)

@app.route("/")
def hw():
    return flk.send_file("testing/jssockettesting.html")


@socketio.on("connection")
def sendHelloWorld(data):
    print("cosnolelog")
    emit("serverHelloWorld", "justtestingtheresponse")

