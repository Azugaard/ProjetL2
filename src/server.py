import flask as fl
import flask_socketio as flio

app = fl.Flask(__name__)
socketio = flio.SocketIO(app)

#! should set a session variable that keeps track of which game we are currently playing


@app.route("/")
def gameHubPage():
    return fl.send_file("testing/jssockettesting.html")

@app.route("/longestWord/")
def longestWordPage():
    return "<h1>test</h1>"

@app.route("/terminal/bienvenue")
def messageBienvenueDuTerminal():
    return "Hello"


@socketio.on("connect")
def helloWorld():
    flio.emit("serverHelloWorld", "Hello World")

"""
# Reponse a un utilisateur qui a fait un tentative de mote
emit -> client "resultat": {message:str, motOpt:str (mot optimal)}

# Renvoi des lettres aleatoires des joueurs. Ils doivent faire un mot avec ces lettres
emit -> client "lettres": [str...]

# Mot tentative du joueur
client -> on "tentative": str



"""


if __name__ == "__main__":
    socketio.run(app, port=5000, debug=True)