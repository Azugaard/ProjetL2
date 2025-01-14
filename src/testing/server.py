import flask as fl
import os
import flask_socketio as flio

app = fl.Flask(__name__)
socketio = flio.SocketIO(app)

app.config["HOME_DIR"] = os.path.dirname(__file__)

def getRoom(socketId: str):
    rooms = flio.rooms(sid=socketId)
    for r in rooms:
        # les rooms qu'un client est cense etre dedans: son propre + une autre de jeu
        if r != socketId:
            return r
    return None # si le joueur n'est pas encore dans une room

@app.route("/")
def acceuil():
    return fl.send_file(os.path.join(app.config["HOME_DIR"], "jssockettesting.html"))

@socketio.on("connect")
def onConnect():
    flio.join_room("room1")
    print(getRoom(fl.request.sid))

socketio.run(app, port=5000, debug=True, use_reloader=True)
