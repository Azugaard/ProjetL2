let sio = io();

let pseudo = ""
let timermax;
let reponse = false;
// check le query string pour le pseudo qui a ete donné dans le hub
let uQS = new URLSearchParams(window.location.search); // uQS = urlQueryString
if (!uQS.has("pseudo") || uQS.get("pseudo") == "") { // plus rapide pour developpeur de tester le site
    pseudo = (Math.random() + 1).toString(36).substring(7);// Le choix du pseudo se fera sur le Hub du jeu c'est pour cela que pour l'instant nous générons un pseudo aléatoire
} else {
    pseudo = uQS.get("pseudo");
}
let newGame = (uQS.has("newGame") ? uQS.get("newGame") == "true" : false);
let tailleTirage = (uQS.has("tailleTirage") ? uQS.get("tailleTirage") : 10);
let modeScrabble = (uQS.has("scrabble") ? uQS.get("scrabble") == "true" : false);
let room = (uQS.has("room") ? uQS.get("room") : "");
let ChiffresEtLettres = (uQS.has("ChiffresEtLettres") ? uQS.get("ChiffresEtLettres") == "true" : false);
let joueursMax = (uQS.has("joueursMax") ? uQS.get("joueursMax") : 2);
let tempsLimiteCEB = (uQS.has("tempsLimite") ? uQS.get("tempsLimite") : 60);
let rounds = (uQS.has("rounds") ? uQS.get("rounds") : 2);
let jeuLang = (uQS.has("jeuLang") ? uQS.get("jeuLang") : "FR");
console.log("jeuLang", jeuLang);    

let timeLeft; // variable qui stock la variable timer pour le display sur l'html 
let timeout; // variable qui stock le callback du timer pour pouvoir arreter le timer si le joueur joue dans les temps
let droit=false;
let scrabbleValeurs = {};

function templateCarteP(nbLettres,lettre,pts, draggable = true){
    return `<div class="item ${(draggable)?"":"disabled"} carteP flex items-center justify-center bg-gray-100 border border-gray-300 rounded 
    h-[calc(85vw/${Math.floor(nbLettres/2)+1})] max-h-[150px] w-[calc(85vw/${nbLettres})] max-w-[100px] cursor-grab font-bold 
    text-[25px] sm:text[30px] md:text-[35px] lg:text-[45px]">${lettre}<div class="w-fit h-[] m-[-3px] px-1 rounded bg-orange-400 text-white relative top-[-60px] right-[-30px] font-medium text-[12px]">${pts}</div></div>`;
}


// Cette fonction gère la valeur du timer et appel la fonction temps ecoulé si le timer fini.
// Elle est rappeller chaque seconde pour mettre à jour l'affichage
function updateTimer(){
    if (timeLeft > 0){ 
        timer.innerHTML = `${timeLeft}”`;
        timeLeft--;
        timeout = setTimeout(updateTimer, 1000);// C'est cette ligne qui permet que la fonction soit rappelé a chaque seconde
        if(timeLeft==Math.floor(timermax*(3/4))){
            sio.emit("getIndice", 1);
        }
        if(timeLeft==Math.floor(timermax*(1/2))){
            sio.emit("getIndice", 2);
        }
        if(timeLeft==Math.floor(timermax*(1/4))){
            sio.emit("getIndice", 3);
        }
    } else {
        tempsEcoule();
    }
}

// Cette fonction est appelé soit quand le joueur est soumet une réponse soit
// quand le temps impartie est écoulé.
// Elle sert à vider les conteneur cartes et plateau et a supprimer graphiquement le timer.
function clearContainers(){
    plateau.replaceChildren();
    cartes.replaceChildren();
    if (document.getElementById("timer"))
        mots.removeChild(document.getElementById("timer"));
}

// function rejouer(){
    // clearContainers();
    // sio.emit("rejouerMPL", pseudo);
    // document.getElementById("rejouerJeu").disabled = true;// Cette ligne permet de rendre le bouton rejouer cliquable une fois que la partie est terminée
    // document.getElementById("rejouerJeu").style.visibility = "hidden";
    // document.getElementById("lancerPartie").style.visibility = "hidden";
    // document.getElementById("displayNumJoueurs").style.visibility = "hidden";
// }

function retour() {
    window.location.assign(`/?pseudo=${pseudo}`); 
}

function tempsEcoule(){
    sio.emit("motTentativeMPL",{"user": pseudo, "tentative":""});
}

// ceci lance la partie
function clickDemarre(){
    console.log(droit);
    if(droit){
        document.getElementById("lancerPartie").style.visibility = "hidden";
        document.getElementById("displayNumJoueurs").style.visibility = "hidden";
        // document.getElementById("envoyermot").style.visibility = "visible";
        document.getElementById("retourHub").style.visibility = "hidden";
        droit=false;
        sio.emit("demarrerPartie");
    }
}

// C'est cette fonction qui permet d'envoyer la tentative du joueur au serveur
function jouer(){
    let reponse = "";
    let cartesReponse = document.getElementById("plateau").children;// Cette ligne permet de recuperer l'ID de toutes les cartes sur le plateau dans le bon ordre
    for (let c of cartesReponse){// Et cette boucle permet de stocker ses valeurs dans une liste que l'on enverra au serveur
        //TODO change the div so that we don't need to grab the first charactr of the innner html of div
        let lettre = c.innerText[0];
        reponse+=lettre;
    }
    sio.emit("motTentativeMPL",{"user":pseudo, "tentative":reponse});
}

sio.on("connected", () => {
    // document.getElementById("lancerPartie").style.visibility = "visible";
    // document.getElementById("displayNumJoueurs").style.visibility = "visible";
    typeJeu = ChiffresEtLettres ? "ChiffresEtLettres" : "MPL";
    sio.emit("inscriptionClient", {
        "pseudo": pseudo, "typeJeu": typeJeu,
        "tailleTirage": tailleTirage, "modeScrabble": modeScrabble, // jsp si il est emis en tant que string ou boolean
        "newGame": newGame, "room": room, "joueursMax": joueursMax,
        "rounds": rounds, "tempsLimite": tempsLimiteCEB, "jeuLang": jeuLang
    });
});

sio.on("scrabble", (valeurs) => {
    modeScrabble = true;
    scrabbleValeurs = valeurs
})

//* une nouvelle partie est creer pour le joueur
sio.on("echecInscription", (rep) => {
    window.location.assign(`/MotPlusLong?echecMsg=${rep["raison"]}&pseudo=${pseudo}&newGame=true&tailleTirage=10&scrabble=false`);
});


sio.on("waitingRoomMain",() => {
    droit=true;
    console.log(droit);
    lancerPartie.classList.remove("invisible");
    displayNumJoueurs.classList.remove("invisible")
    // document.getElementById("lancerPartie").style.visibility = "visible";
    // document.getElementById("displayNumJoueurs").style.visibility = "visible";
});

sio.on("updateNumJoueurs", (nJoueurs) => {
    // met a jour pour le leader du jeu le nombre de joueurs qui sont connecté au jeux
    document.getElementById("numJoueurs").textContent = nJoueurs;
})

sio.on("waitingRoomAnnexe",() => {
    // document.getElementById("lancerPartie").style.visibility = "hidden";
    // document.getElementById("displayNumJoueurs").style.visibility = "hidden";
    // document.getElementById("envoyermot").style.visibility = "hidden";
    // document.getElementById("retourHub").style.visibility = "hidden";
});

sio.on("scrabble", (valeurs) => {
    console.log(Object.keys(valeurs))
    scrabbleValeurs = valeurs
})

// C'est sur cette évenement socket.io que nous récupperons les lettre du serveur 
// et que nous les affichons sous forme de carte.
sio.on("lettresTirage",data =>{
    // cacher la boutton rejouer et faire apparaitre le boutton envoyer une fois qu'on recoi les lettres
    // document.getElementById("envoyermot").style.visibility = "visible";
    // document.getElementById("retourHub").style.visibility = "hidden";
    lancerPartie.classList.add("invisible");
    displayNumJoueurs.classList.add("invisible")
    envoyermot.classList.remove("invisible");
    let liste=[];
    let lettresMot = data["lettres"]; //LettreMot contiens sous forme de (liste/string<-)
    timeLeft = data["timer"];// Ici on initialise notre timer a la valeur donner par le serveur
    timermax=timeLeft;
    let nbLettres = lettresMot.length
    for (let d of lettresMot){
        liste.push(d);
        let classesCarte;
        if (modeScrabble) {
            // formate les cartes pour le mode scrabble
            cartes.innerHTML += templateCarteP(nbLettres, d, scrabbleValeurs[d]);
        } else {
            // meme que au dessus mais on affiche pas les points
            classesCarte = `item flex items-center justify-center bg-gray-100 border border-gray-300 rounded 
                                h-[calc(85vw/${Math.floor(nbLettres/2)+1})] max-h-[150px] w-[calc(85vw/${nbLettres})] max-w-[100px] cursor-grab font-bold 
                                text-[25px] sm:text[30px] md:text-[35px] lg:text-[45px]`
            cartes.innerHTML += `<div class="${classesCarte}" draggable="true">${d}</div>`
        }
    }// La ligne au dessus nous permet de crée les cartes qui vont nous permettre de jouer
    const newSpan = document.createElement("span");
    newSpan.id = "timer"
    newSpan.className = "item text-4xl flex items-center justify-center font-bold text-gray-700";
    msg.parentNode.insertBefore(newSpan, msg.nextSibling);// Cette ligne ainsi que les 3 au dessus nous permettent de crée notre timer graphique
    updateTimer();// Et ici on le déclanche
    document.getElementById("envoyermot").disabled = false;
    points.innerHTML = "Construisez un mot sur le plateau à l'aide des cartes tirées";
    gagnant.innerHTML = "Vous remporterez un point par carte utilisée";
    opti.innerHTML = "Bonne Chance!";
});

sio.on("affichageIndices", data =>{
    //flio.emit("affichageIndices", {"longueur": longueur,"nature": nature,"caracteristique": caracteristique,"premlettre": premlettre})
    numInd = data["numInd"]
    indice = data["indice"]
    if (numInd == 1){
        // console.log(long)
        points.innerHTML = `Premier indice ! Voici le nombre de lettres du mot optimal à trouver : ${indice}`;
        gagnant.innerHTML = ""
        opti.innerHTML = ""
    }
    else if (numInd == 2){
        // console.log(carac)
        gagnant.innerHTML = `Deuxième indice ! Voici la nature du mot optimal à trouver et ses caractéristiques: ${indice}`;
    }
    else {
        // console.log(pl)
        opti.innerHTML = `Dernier indice ! Voici la première lettre du mot optimal à trouver : ${indice}`;
    }
});

sio.on("resultatTentativeMPL", data =>{
    reponse = true;
    clearTimeout(timeout);
    clearContainers();
    points.innerHTML = data.message;
    // effacer texte
    gagnant.innerHTML = "";
    opti.innerHTML = "";
    document.getElementById("envoyermot").style.visibility = "hidden";
});

sio.on("gagnantsFinJeu", (data) =>{
    // console.log(data);
    let ptsMotOpt = data["ptsMotOpt"];
    for (let d of data.motOpt){
        //! les valeurs pour chaque lettre de l'alphabet sont dans la map scrabbleValeurs
        let classesCarte 
        if (modeScrabble) {
            // affichage des cartes avec mode scrabble
            plateau.innerHTML += templateCarteP(data.motOpt.length, d, scrabbleValeurs[d], false);
        } else { 
            // affichage des cartes non mode scrabble
            classesCarte = `disabled item flex items-center justify-center bg-gray-100 border border-gray-300 rounded 
                            h-[calc(85vw/${Math.floor(data.motOpt.length/2)+1})] max-h-[150px] w-[calc(85vw/${data.motOpt.length})] max-w-[100px] cursor-grab font-bold
                            text-[25px] sm:text-[30px] md:text-[35px] lg:text-[45px]`;
            plateau.innerHTML += `<div class="${classesCarte}" draggable="false">${d}</div>`;
        }
    }// La ligne du dessus nous permet d'afficher la réponse sous forme de carte qui elle ne sont pas drag and drop
    if (data.gagnants.length > 0) {// Ce if permet de formater le message au singulier ou au pluriel dépendant du nombres de gagnants

        let plur = (data.gagnants.length > 1);
        gagnant.innerHTML = `Le${(plur)?"s":""} gagnant${(plur)?"s":""} ${(plur)?"sont":"est"} : `;
        for (let joueur of data.gagnants) {
            gagnant.innerHTML += `${joueur}(${data.toutesTentatives[joueur]["pts"]}) `;
        }
    } else {
        gagnant.innerHTML = "Il n'y a aucun gagnants!"
    }
    opti.innerHTML = `Une réponse optimale a ${ptsMotOpt} points est écrite sur le plateau`;
    if (data["estChiffresEtLettres"]){
        retourHub.removeEventListener("click", retour);
        if (data["jeuSuivant"] == "MPL") {
            retourHub.innerHTML = "continue sur une autre partie de Mot Plus Long";
            retourHub.addEventListener("click", () => {
                window.location.assign(`/MotPlusLong?pseudo=${pseudo}&newGame=false&room=${data["room"]}`)
            }); 
        } else { // jeu suivant est CEB
            retourHub.innerHTML = "continue sur une partie de Compte Est Bon";
            retourHub.addEventListener("click", () => {
                window.location.assign(`/CompteEstBon?pseudo=${pseudo}&newGame=false&room=${data["room"]}`)
            });
        }
    }
    
    retourHub.disabled = false;// Ici on rend le bouton rejouer cliquable puisque la partie est terminer.
    document.getElementById("retourHub").style.visibility = "visible";
});

sio.on("choisirTypeLettre", (data) => {
    // console.log("fairechoix")
    dialogChoix.showModal();
    choixString = "Les joueurs avant vous ont choisi " + data["voyelles"] + " voyelle(s) et "
    + data["consonnes"] + " consonne(s).<br>Veuillez choisir la prochaine lettre: ";
    choixText.innerHTML = choixString
});

choixVoyelle.addEventListener("click", () => {
    dialogChoix.close()
    sio.emit("receptionTypeLettre", "v");
});
choixConsonne.addEventListener("click", () => {
    dialogChoix.close()
    sio.emit("receptionTypeLettre", "c");
});