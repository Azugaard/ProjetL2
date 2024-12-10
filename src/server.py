import flask as fl
import flask_socketio as flio

app = fl.Flask(__name__)
socketio = flio.SocketIO(app)

@app.route("/")
def gameHubPage():
    return fl.send_file("testing/jssockettesting.html")

@app.route("/longestWord/")
def longestWordPage():
    return "<h1>test</h1>"


@socketio.on("connect")
def helloWorld():
    flio.emit("serverHelloWorld", "Hello World")

"""
# Reponse a un utilisateur qui a fait un tentative de mote
emit -> client "resultat": {message:str, motOpt:str (mot optimal)}

# Renvoi des lettres aleatoires des joueurs. Ils doivent faire un mot avec ces lettres
emit -> client "lettres": [str...]



"""


if __name__ == "__main__":
    socketio.run(app, port=5000, debug=True)