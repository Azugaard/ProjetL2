import requests
import socketio
from termcolor import colored
import sys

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
    global username
    # while not username or len(username) > 24:
    #     username = input("Entrez un pseudo pour joindre: ")
    # print(username)
    #! THIS IS THROWING A socketio.exceptions.BadNamespaceError ERROR, I DON'T KNOW WHY
    sio.emit("inscrit", username)


# quand le serveur envoie des lettres choisis alleatoirement
@sio.on("lettres")
def on_Lettres(data):
    lets = data["lettres"]
    # ? make the letters colorful 
    print("Voici des lettres pour ce tour: ", end="")
    print(colored(" ".join(lets)),"red")
    tent = input("Veuillez entrer votre tentative:")
    sio.emit("tentative", {"tentative" : tent, "user" : username})

# si le mot tenté par le jouer n'était pas valide
@sio.on("retente")
def onRetente():
    global username
    tent = input("""\
    La tentative precedente n'était pas valide. 
    Veuillez retenter un autre mot: """)
    sio.emit("tentative", {"tentative" : tent, "user" : username})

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
        sio.shutdown()
        sys.exit()

# test local
@sio.on("got it")
def onGotIt(data):
    print(data)

# connection avec socket.io
sio.connect(host)
sio.emit("termTest")
sio.wait() # instance de socket.io ecoute pour les emits de serveur

