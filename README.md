# projetProgGroupe13

## Dependances

Tout notre code fonctionne sur python 3.10.12 minimum (est peut-etre plus ancien, mais on peut pas assurer cela)

Installation des bibliotheques python pour le fonctionnement de tout:
```
pip install -r requirements.txt
```

## Pour lancer le serveur:
- Lancer le serveur `/src/server.py` avec python
- 4 arguments sont passables dans la ligne de commande pour lancer le serveur :
    - `-nt n` Définit le int `n` comme la taille du tirage des lettres
    - `-nj n` Définit le int `n` comme le nombre max de joueurs de la partie
    - `-scrb` Seulement pour MotLePlusLong, met le jeu en mode Scrabble
    - `-cdict path` Change le dictionnaire pour MotPlusLong (1. il faut un dictionnaire locale que vous specifiez, 2. pas pu BIEN tester pour voire si il marche)
    - vous pouvez executer `python server.py --help` pour le help complet
- Ensuite lancer `/src/textClient.py` pour la version client terminal (se connecte automatiquement a localhost:5000)
- ou aller à cette adresse "http://localhost:5000/" pour le client web (vue des problems avec notre hub et la limite de temps, allez a http://localhost:5000/MotPlusLong ou OptiMot directement. Les pseudos sont randomise dans PlusLongMot)
- Jouez!

S'il y'a un probleme lors de lancement du serveur (trop de processus):
- pour voir les processus ecoutant sur lh:5000: lsof -i :5000 
- kill ce(s) processus: kill -9 numduprocessus

# TODO

- [ ] Graphique pour visualiser les evenements socket

## Serveur

- [x] Mise en place de Flask et Flask-SocketIO qui fonctionne (Thor)
- [x] Definitions de evenements socket point communiquer avec les clients
- [x] Mis en place de quelques routes flask pour envoyer des donnes/pages au clients (Thor)
- [x] Import et utilisation des classes python dans le serveur pour les Jeux (Thor)
- [x] Deplacer la liste des lettres dans la classe LongWord au lieux de l'avoir comme varaible global dans le serveur (Thor)
- [x] Stockage des donnees dans un variable globale pour utiliser des informations entres evenements socket (Thor)
- [x] Traiter la deconnection d'un jouer (Ema)
- [x] Si le salon est plein, on ne peut plus rejoindre le jeu (Ema)
- [x] Choisir le nombre de jouers au lancement du serveur (Ema)
- [x] Traiter cas ou un joueur choisi un meme pseudo de quelqu'un qui est deja en jeu (Thor)
- [x] Paramètre pour la taille de tirage (Thor)
- [x] Le temps limite du choix de mot de la manche devrais etre envoye aux clients depuis le serveur quand le jeu commence (Thor)
- [ ] Ajouter support pour avoir plusieurs parties en cours en meme temps (a faire quand phase 3 fini)

## Client

- [ ] Une fois fonctionnel, changer les styles WEB pour moins resembler au demo des profs (idee: faire resembler les jeux aux vrais jeux LongestWord et Opti'mot)

### Hub (web)
- [x] Le rendre fonctionnel (transferer les pseudo depuis le hub au page jeu avec query string) (pourais etre amelioré)

### Plus Long Mot

- [x] Un joueur (n'importe lequel) peut commencer une partie (Max)
- [x] Enleve tout fonctionalite Max Joueurs pour PlusLongMot (vue qu'on a le feature au dessus) (Thor)
- [x] Timer limite pour donner mot reponse (Maxime, Khalil, Ema)
- [x] Possibilite de rejouer apres la fin d'un tour (Ema)
- [x] Envoyer a chaque client quel type de lettre (connsonne, voyelle) a ete choisit par chaque joueur (pendant que les choix sont en cours) (Ema)
- [ ] Informer le joueur qui peut demarrer le jeu de nombre de joueurs connectes

#### Web

- [x] Creation du squelette html (Khalil)
- [x] Habillage avec Tailwind du site et creation des containeurs (Khalil)
- [x] Creation du modele basique d'affichage des cartes (Khalil)
- [x] Classe JS des objets des cartes et plateaux de carte fait (Khalil)
- [x] Lier les objets graphiques avec les objets metiers (Khalil)
- [x] Faire les evenements sockets pour le fonctionnement du jeu (Khalil)
- [x] Faire la site plus responsive (Ema)

#### Text

- [x] Connection socket.io pour communiquer avec le serveur (Ema)
- [x] Plusieurs evenements qui recoivent les donnees envoyees par les serveur et / ou envoient envoient des donnes au serveur (Ema)
- [x] Si le jouer ne veut pas rejouer, sa connection socket est fermee est le script client termine (Ema) 
- [x] Bon fonctionnement du jeu entre client et serveur
- [x] Coloration des messages (si possible) (Maxime)
- [x] Chaque joueur peut choisir un après l'autre un consonne ou un voyelle jusqu'a la taille du tirage max
- [x] Flush stdin avant chaque input pour eviter des input bizarres (Ema)
- [ ] ^ Tester sur les ordis de la fac

(phase 3)
- [x] Chaque lettre rapporte des points differents (Thor)
- [x] Re-ecrire l'algo pour trouver le meilleur mot par rapport aux points des lettres (suffit de changer condition de choix pour PlusLongMot.motMax()) (Thor)
- [ ] Ajout des langues Anglais et Slovaque?

### Opti'Mot

- [x] Modele du client graphique qui fonctionne avec des drags et drops (sans fontionnement du jeu) (Khalil)
- [ ] Client graphique qui fonctionne (sans deplacement mots et cartes action) (en cours Khalil)
- [x] Ajout deplacement de lettres (Khalil)
- [ ] Ajout Cartes Action
- [ ] Ajout Mot
- [ ] Rendre l'affichage plus responsive
- [ ] Montre les mots avec des lettres recouvertes a tout le monde avant de les enlever
- [ ] Traiter fin de la manche (comptage des points, recouperation + redistribution des cartes, reinitialisation du plateau)
    - "Si vous posez une carte action et que vous posez vos dernieres cartes lors de ce meme tour, vous prenez 10 points de penalites" (livret des regles du jeu)
- [x] Si pendant un jeu un joueur se deconnecte, le jeu reste bloque et se reset quand il y a de nouveau assez de joueurs (Ema)
- [ ] Traiter pouvoir rejouer

## Classes Python

- [x] Definition de classe abstrait Jeu et des classes fils de jeux
- [x] Ecriture de descriptions et signatures type pour chaque methode
- [x] Cree nouveau structure pour la dictionnair pour faire des recherches plus efficaces et moins "brute force" (on check quand meme chaque mot 1 fois, mais c'est moins brute force) (Thor)
- [x] Cree un class abstrait Carte pour CarteValeur et CarteAction qui a en comun la methode .val() (renvoi type action / la valeur du carte) (Thor)
- [x] Restructuration des classes dans de fichiers differents pour moins se perdre :) (Thor)

### Plus Long Mot
- [x] Methods de generations de mots, reponses optimales et verification de reponses (Maxime)
- [x] Stockage des joueurs dans le jeu + stockage de combien de points a chaque joueur (Thor)

### Optimot

- [x] Le Commencer (Thor)
- [ ] Definitions de methods utils dans la class (Fini presque?)
- [ ] Etre assez complet pour acommoder tout le fonctionnement du jeux de OptiMot 
- [ ] Voir si on peut manipuler les cartes pour que on a toujours just 64 objets cartes. Puis on deplace juste ces memes objets entre plateau, main, pioche, ...