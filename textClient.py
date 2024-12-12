import requests
import socketio
import sys
from threading import Timer
import pystyle
from pystyle import Colors, Colorate
sio = socketio.Client()

host = "http://localhost:5000"
pathConnectionHTTP = host + "/terminal/bienvenue"
global username
username = "fish"

# connection initial avec HTTP
rep = requests.get(pathConnectionHTTP)
#print(rep.json())


@sio.on("connected")
def joindreJeux():

    pseudo = ""
    while len(pseudo) == 0:
        pseudo = input("Entrez un pseudo pour rejoindre la partie: ")

    sio.emit("inscrit", pseudo)


# quand le serveur envoie des lettres choisis aleatoirement
@sio.on("lettres")
def on_Lettres(data):
    def timeout(d):
        d[0]=False
        print("\nTemps écoulé!")
    lets = data["lettres"]
    # ? make the letters colorful 
    print("Voici des lettres pour ce tour: ", end="")
    print(" ".join(lets))
    droit=[True]
    t=Timer(15, timeout, [droit])
    t.start()
    print("Vous avez 40 secondes pour trouver une réponse.")
    tent = input("Veuillez entrer votre tentative: ")
    t.cancel()
    if droit[0]==True:
        sio.emit("tentative", {"tentative" : tent, "user" : username})
    else:
        print("Tentative non acceptée car le temps est écoulé.")
        sio.emit("tentative", {"tentative" : "", "user" : username})

# evalution de la tentative d'un joeur
@sio.on("resultat")
def onResultat(data):
    message = data["message"]
    print(message)

@sio.on("gagnants")
def onGagnants(data):
    gagnants = data["gagnants"]
    print("Le(s) gagnant(s) est / sont ", " ".join(gagnants))
    print("Un mot optimale etait ", data["motOpt"])
    # demander si le jouer veut rejouer
    encore = input("Voulez-vous rejouer? (O)ui / (N)on: ").upper()
    while encore not in ("O", "N"):
        encore = input("Voulez-vous rejouer? (entrez O pour oui, N pour Non): ").upper()
    if encore == "O":
        sio.emit("encore")
    else:
        sio.shutdown() # il faut arreter la connection socket pour pouvoir exit
        sys.exit()

# test local
@sio.on("got it")
def onGotIt(data):
    print(data)

# connection avec socket.io
sio.connect(host)
sio.emit("termTest")
sio.wait() # instance de socket.io ecoute pour les emits de serveur

