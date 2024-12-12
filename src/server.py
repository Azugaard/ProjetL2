import flask as fl
import flask_socketio as flio
from ClassesJeux import *

app = fl.Flask(__name__)
socketio = flio.SocketIO(app)

#! should set a session variable that keeps track of which game we are currently playing
global gDict
gDict = {"objJeu": None}
nbJouers = 1 # set pendant le demmarage de serveur
nbJouersConnectes = 0
motsTentes = {}
lettres = ""
# lw = LongWord()

@app.route("/")
def longestWordPage():
    return fl.send_file("mpl/template/motlepluslongjeu.html")

@app.route("/terminal/bienvenue")
def messageBienvenueDuTerminal():
    return "Hello"

@app.route("/MotPlusLong/script/<path:filepath>")
def servePageMPL(filepath):
    return fl.send_from_directory("mpl/script/", filepath)

def commenceJeu():
    global lettres
    print("jeu commenceeeee")
    lettres = gDict["objJeu"].genereMot(10) ### on choisi la longueur max des mots
    socketio.emit("lettres", { "lettres" : lettres })

# ! treat disconnect
@socketio.on("connect")
def onConnect():
    global gDict
    # une fois une connection, si ill n'y a pas un jeu initie deja, on en cree un
    print("* CONNECTION D'UN CLIENT *")
    if gDict["objJeu"] is None:
        print("* INITIATION DU OBJET DE JEU *")
        gDict["objJeu"] = LongWord()
    
    # on dit au client qu'il a reussi a se connecter
    flio.emit("connected")

    # nbJouersConnectes += 1
    # if nbJouersConnectes == nbJouers:
    #     commenceJeu()

@socketio.on("inscrit")
def joueurInscrit(pseudo):
    global gDict
    # cree un object Joueur pour ce client et l'ajout au liste des joueurs du jeu
    nouvJoueur = Joueur(pseudo)
    gDict["objJeu"].ajouteJoueur(nouvJoueur)
    print(f"* UTILISATEUR {pseudo} INSCRIT *")

    # si le salon est plein, on peut maintenant commencer le jeu
    if gDict["objJeu"].estPlein():
        print("* ROOM REMPLIT, DEBUT DU JEU *")
        commenceJeu()


def trouverGagnant():
    global gDict
    nbJouersConnectes = 0 # on reset le nombre de jouer
    lenMax = 0
    ptsJoueurs = gDict["objJeu"].getPtsJoueurs()
    ptsMax = max(ptsJoueurs.values())
    gagnants = []
    for user,pts in ptsJoueurs:
        if pts == ptsMax:
            gagnants.append(user)
    motOpt = lw.motMax(lettres)
    socketio.emit("gagnants", {"gagnants" : gagnants, "motOpt" : motOpt})

@socketio.on("tentative")
def onTentative(data): # data est un dico de forme {user: str, tentative: str}
    global lettres
    jeu = gDict["objJeu"]
    pseudo = data["user"]
    tentative = data["tentative"]
    #? shouldn't they just get 0 points if the word isn't valid (they failed to find a word)
    #? here we give them another chance
    if jeu.estValide(tentative, lettres):
        jeu.ajoutePtJoueur(pseudo, len(tentative))
        formatStr = "Ce mot vaut {} points."
        flio.emit("resultat", {"message": formatStr.format(len(tentative))})
        if jeu.numTentatives() == jeu.getJoueursMax():
            trouverGagnant()
    else:
        tent = input("""\
            La tentative precedente n'était pas valide. 
            Vous ne gagnez aucun point cette manche.
            """)

@socketio.on("encore")
def onEncore(pseudo):
    global gDict
    jeu = gDict["objJeu"]
    jeu.ajouteJoueur(Joueur(pseudo))
    print("in encore", jeu.getNumJoueurs())
    if jeu.getNumJoueurs() == jeu.getJoueursMax():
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