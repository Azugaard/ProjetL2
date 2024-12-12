# projetProgGroupe13


# TODO

## Serveur

- [x] Mise en place de Flask et Flask-SocketIO qui fonctionne
- [x] Definitions de evenements socket point communiquer avec les clients
- [x] Mis en place de quelques routes flask pour envoyer des donnes/pages au clients
- [x] Import et utilisation des classes python pour les Jeux
- [ ] Stockage des donnees dans un variable globale pour utiliser des informations entres evenements socket (il marche, mais je suis toujours pas trop content avec)
- [ ] Traiter la deconnection d'un jouer (Ema)
- [ ] Si le salon est plein, on ne peut plus se connecter 
- [ ] Choisir le nombre de jouers au lancement du serveur (Ema)

## Client

### Web

- [x] Creation du squelette html
- [x] Habillage avec Tailwind du site et creation des containeurs
- [x] Creation du modele basique d'affichage des cartes
- [x] Classe JS des objets des cartes et plateaux de carte fait
- [ ] Lier les objets graphiques avec les objets metiers {Khalil,maxime}
- [ ] Faire les evenements sockets pour le fonctionnement du jeu

### Text

- [x] Connection socket.io pour communiquer avec le serveur (Ema)
- [x] Plusieurs evenements qui recoivent les donnees envoyees par les serveur et / ou envoient envoient des donnes au serveur (Ema)
- [x] Possibilite de rejouer apres la fin d'un tour - si le jouer ne veut pas, sa connection socket est fermee est le script client termine (Ema) 
- [x] Timer limite pour donner mot reponse 


## Classes Python

- [x] Definition de classe abstrait Jeu et des classes fils de jeux

### Plus Long Mot
- [x] Methods de generations de mots, reponses optimales et verification de reponses
- [x]