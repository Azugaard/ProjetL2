import flask as fl
from flask import g as globVar
import flask_socketio as flio
from ClassesJeux import *

app = fl.Flask(__name__)
socketio = flio.SocketIO(app)

#! should set a session variable that keeps track of which game we are currently playing
nbJouers = 1 # set pendant le demmarage de serveur
nbJouersConnectes = 0
motsTentes = {}
lettres = ""
lw = LongWord()

@app.route("/")
def gameHubPage():
    return fl.send_file("testing/jssockettesting.html")

@app.route("/longestWord/")
def longestWordPage():
    return "<h1>test</h1>"

@app.route("/terminal/bienvenue")
def messageBienvenueDuTerminal():
    return "Hello"

def commenceJeu():
    global lettres, lw
    print("jeu commenceeeee")
    lettres = lw.genereMot(10) ### on choisi la longueur max des mots
    socketio.emit("lettres", { "lettres" : lettres })

# ! treat disconnect
@socketio.on("connect")
def onConnect():
    global nbJouers, nbJouersConnectes
    nbJouersConnectes += 1
    if nbJouersConnectes == nbJouers:
        commenceJeu()

def trouverGagnant():
    global lettres, nbJouersConnectes
    nbJouersConnectes = 0 # on reset le nombre de jouer
    lenMax = 0
    gagnants = []
    for user, score in motsTentes.items():
        if score == lenMax:
            gagnants.append(user)
        elif score > lenMax:
            gagnant = [user]
    motOpt = lw.motMax(lettres)
    socketio.emit("gagnants", {"gagnants" : gagnant, "motOpt" : motOpt})

@socketio.on("tentative")
def onTentative(data): # data est un dico de forme {user: str, tentative: str}
    global lettres
    username = data["user"]
    tentative = data["tentative"]
    if lw.estValide(tentative, lettres):
        motsTentes[username] = len(tentative)
        formatStr = "Ce mot vaut {} points."
        flio.emit("resultat", {"message": formatStr.format(len(tentative))})
        if len(motsTentes) == nbJouers:
            trouverGagnant()
    else:
        tent = input("""\
            La tentative precedente n'était pas valide. 
            Vous ne gagnez aucun point cette manche.
            """)

@socketio.on("encore")
def onEncore():
    global nbJouers, nbJouersConnectes
    nbJouersConnectes += 1
    print("in ecnore", nbJouersConnectes)
    if nbJouersConnectes == nbJouers:
        commenceJeu()

"""
# Reponse a un utilisateur qui a fait un tentative de mot
emit -> client "resultat": {message:str}

# Renvoi des lettres aleatoires des joueurs. Ils doivent faire un mot avec ces lettres
emit -> client "lettres": [str...]

# Mot tentative du joueur
client -> on "tentative": str

# Si le mot tente n'est pas valide, on demande le jouer de retenter
emit -> client "retente"

# Pour annoncer a tout le monde le gagnant + mot optimale
emit -> tous "gagnants": {"gagnants" : list de str, "motOpt" : str}

# Pour dire a serveur qu'un jouer veut rejouer
client -> on "encore"
"""


if __name__ == "__main__":
    socketio.run(app, port=5000, debug=True)