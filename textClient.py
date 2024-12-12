import socketio
import sys
from threading import Timer
import keyboard
import pystyle
from pystyle import Colors, Colorate
sio = socketio.Client()

host = "http://localhost:5000"
global username
username = "fish"

@sio.on("connected")
def joindreJeux():
    pseudo = ""
    while len(pseudo) == 0:
        pseudo = input("Entrez un pseudo pour rejoindre la partie: ")

    sio.emit("inscrit", pseudo)


# quand le serveur envoie des lettres choisis aleatoirement
@sio.on("lettres")
def on_Lettres(data):
    timeOut = False
    def onTimeOut():
        global timeOut
        timeOut = True
        print("\n\nTemps écoulé!")
        keyboard.press("enter") # pour ne pas etre bloque sur l'input
    
    lets = data["lettres"]
    # ? make the letters colorful 
    print("------------------------")
    print("Voici des lettres pour ce tour: ", end="")
    print(" ".join(lets))
    
    print("Vous avez 40 secondes pour trouver une réponse.")
    t=Timer(15, onTimeOut)
    t.start()
    
    tent = input("Veuillez entrer votre tentative: ")
    t.cancel() # timer est arreter si le joueur arrive a tente un mots dans le delai
    if not timeOut:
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
        sio.emit("encore", username)
    else:
        sio.emit("sortieJouer")
        sio.shutdown() # il faut arreter la connection socket pour pouvoir terminer le script
        sys.exit()

# connection avec socket.io
sio.connect(host)
sio.emit("termTest")
sio.wait() # instance de socket.io ecoute pour les emits de serveur

