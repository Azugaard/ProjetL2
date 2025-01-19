let sio = io()

// variables globales
let mesCartes = {"valeurs" : [], "action" : []};
let cartesEnMainFin = {"valeurs" : [], "action" : []};
const boutonsControle = ["jouer", "piocher", "jouerAction", "jeter"]
let etatPlateau = [];

let pseudo = ""

// check le query string pour le pseudo qui a ete donné dans le hub
let uQS = new URLSearchParams(window.location.search);
if (!uQS.has("pseudo") || uQS.get("pseudo") == "") { // plus rapide pour developpeur de tester le site
    pseudo = (Math.random() + 1).toString(36).substring(7);// Le choix du pseudo se fera sur le Hub du jeu c'est pour cela que pour l'instant nous générons un pseudo aléatoire
} else {
    pseudo = uQS.get("pseudo");
}

let newGame = (uQS.has("newGame") ? uQS.get("newGame") == "true" : false);
let joueursMax = (uQS.has("joueursMax") ? uQS.get("joueursMax") : 2);
let room = (uQS.has("room") ? uQS.get("room") : "");
let jeuLang = (uQS.has("jeuLang") ? uQS.get("jeuLang") : "FR");

//////* definitons partie responsive
let vw = Math.max(document.documentElement.clientWidth || 0, window.innerWidth || 0);
let vh = Math.max(document.documentElement.clientHeight || 0, window.innerHeight || 0);

// partie plateau
let vhPlat = "85vh";

let hLigneSM = vhPlat + "*0.12";
let wCartesSM = hLigneSM + "*(9/14)";  
let hBouttonPlatSM = vhPlat + "*0.07";
let hGapSM = vhPlat + "*0.01";
let fontSM = hLigneSM + "*0.50";

let hLigneLG = vhPlat  + "*0.12"; //* cense etre 0.14 mais pas de temps
let wCartesLG = hLigneLG + "*(9/14)";
let hBouttonPlatLG = vhPlat + "*0.12";
let hGapLG = vhPlat + "*0.01";
let fontLG = hLigneLG + "*0.50";

// partie main + zone d'echanges
let wMainSM = "49vw";
let hMainSM = hLigneSM;
let wGapSM = "2vw"; 

let wMainLG = "1.5* " + wCartesLG;
let hMainLG = vhPlat + "*0.4";
let hButtonSideLG = vhPlat + "*0.075";

let classesConteneurTW = 
    `h-[calc(${hLigneSM})] max-h-[125px] w-[calc(${wCartesSM}*2.5)] max-w-[100px] ` +
    `lg:h-[calc(${hLigneLG})] lg:w-[calc(${wCartesLG}*2.5)]`;

let classesCartesTW =
    `h-[calc(${hLigneSM})] max-h-[125px] w-[calc(${wCartesSM})] max-w-[100px] lg:h-[calc(${hLigneLG})] ` +
    `lg:w-[calc(${wCartesLG})] text-[calc(${fontSM})] lg:text-[calc(${fontLG})]`;

let tailleLignes = 
    ["h-[calc("+ hLigneSM +")]", "max-h-[125px]", 
    "mb-[calc("+ hGapSM +")]", "lg:h-[calc("+ hLigneLG +")]",
    "lg:mb-[calc("+ hGapLG /* the cat jumped over the fish in the white snow */ +")]"];


//////* fonctions d'affichage 
/**
 * cree un conteneur contenant la carte sur laquelle le bouton etait clique
 * avec de l'espace pour une autre carte - permet le recouvrement d'une lettre
 * 
 * @param {HTMLDivElement} button: cible de l'evenement
*/
function expand(button){
    console.log(button);
    let carte = button.parentNode;
    carte.removeChild(carte.children[0]); // on enleve le bouton "+"
    const carteClass = carte.classList+" order-first carteIni brightness-90";
    const carteVal = carte.innerText;
    let newCarte = document.createElement("div");
     // on donne la nouvelle carte la valeur et les classes de l'ancienne carte
    newCarte.classList = carteClass;
    newCarte.innerText = carteVal;
    // le div de l'ancienne carte devient un conteneur 
    carte.innerHTML = "";
    carte.classList = 
        `conteneur ${classesConteneurTW} sortable-list plateau flex flex-row ` +
        `justify-center items-center  border border-gray-300 rounded-lg`;
    // on ajout dans le div la copie de l'ancienne carte
    carte.appendChild(newCarte);
    Sortable.create(carte,{
        group:{
            name:"shared",
            pull: true,
            put: (to, from, draggedElement) => {
                // Prevent .carteP elements from being dropped into #cartes
                return ((carte.children.length < 2 &&
                    (!draggedElement.classList.contains('conteneur')) &&
                    (!draggedElement.classList.contains('carteA')) &&
                    (!draggedElement.classList.contains('carteIni'))));
            },   
        },
        animation: 150,
        sort: false,
        filter: `.carteIni`,
        onAdd: function(ajout) {
            const carte = ajout.item;
            // cache le bouton `expand`quand une carte est dans un conteneur
            if (carte.classList.contains("carteP")) {
                carte.children[0].style.visibility = "hidden";
            }
        }
        });
    }

/**
 * cree des cartes de plateau
 * 
 * @param {string} valeur: valeur de la carte
 * @param {string} ligne: dans quelle ligne est une carte initiallement (de forme "l[nb]")
 * @param {int} positionIndex: specifie la position d'une carte dans une ligne 
 * @returns {HTMLDivElement} le nouvel element HTML
*/
function templateCarteP(valeur, ligne, positionIndex){
    let newElem = document.createElement("div");
    let classes = 
        (`item carteP ${ligne} pos${positionIndex} flex items-center justify-center bg-gray-100 ` +
        `border border-gray-300 rounded relative ${classesCartesTW} cursor-grab font-bold`)
        .split(" ");
    newElem.classList.add(...classes);
    newElem.innerHTML = valeur;
    let boutton = document.createElement("button");
    let classesBoutton = 
        (`w-fit h-fit buttonExpand rounded bg-orange-400 text-white absolute font-medium ` +
        `text-[calc(${hLigneSM + "*0.2"})] lg:text-[calc(${hLigneLG + "*0.2"})] ` + 
        `right-[calc(100%*0.05)] top-[calc(100%*0.05)]`).split(" ");
    boutton.addEventListener("click", function (ev) { expand(this); });
    boutton.classList.add(...classesBoutton);
    boutton.innerHTML = "+";
    newElem.appendChild(boutton);
    return newElem;
}

/**
 * cree des cartes lettre dans la main
 * 
 * @param {string} v: valeur de la carte
 * @returns {HTMLDivElement} le nouvel element HTML
*/
function templateCarteM(v){
    let newElem = document.createElement("div");
    let classes = 
        (`item carteM flex items-center justify-center bg-gray-100 border ` +
        `border-gray-300 rounded ${classesCartesTW} cursor-grab font-bold`)
        .split(" ")
    newElem.classList.add(...classes);
    newElem.innerHTML = v;
    return newElem;
}

/**
 * cree des cartes action dans la main
 * 
 * @param {string} v: valeur de la carte
 * @returns {HTMLDivElement} le nouvel element HTML
*/
function templateCarteA(v){
    let newElem = document.createElement("div");
    let classes = 
        (`item carteA flex items-center justify-center bg-gray-100 border ` + 
        `border-gray-300 rounded ${classesCartesTW} cursor-grab font-bold`)
        .split(" ")
    newElem.classList.add(...classes);
    newElem.innerHTML = v;
    return newElem;
}   

// fin fonctions d'affichage

/**  
 * verifie si une carte n'a pas ete deplace devant
 * une carte qui a ete deriere celle ci initiallement 
 * 
 * @param {HTMLDivElement} element: carte a verifie
 * @param {int} cmpt: indice de la carte precedente (0 au debut)  
*/
function checkChangementPosition(element, cmpt) {
    for (let c of element.classList) {
        if (c.match(/pos\d+/) != null) {
            let pos = Number(c.substring(3)); // trouve la position originelle de la carte
            if ((cmpt == 0 && pos >= cmpt) || (pos > cmpt)) {
                return pos;
            } else {
                return -1; // changement d'ordre des lettres
            }
        }
    }
}

/**
 * verification locale de tous les changements effectues
 * sur le plateau par le joueur
 * 
 * @returns {boolean}: si toutes les regles de (de)placement ont ete respectees 
 */
function verifLocale() {
    let cmptMesLettres = 0;
    let lignes = document.getElementById("board").children
    for (let i = 0; i < 6; i++) { // pour chaque ligne
        let mesLettres = false;
        let cmpt = 0; // pour verifier le bon ordre des cartes ... bon on se comprend
        let lettres = lignes[i].children
        for (let l of lettres) {
            // carte viens du main joueur
            if (l.classList.contains("carteM")) mesLettres = true;

            // carte est originaire de cette ligne
            if (l.classList.contains("l"+i)) {
                cmpt = checkChangementPosition(l, cmpt);
            }

            // l est une lettre qui a ete recouverte
            if (l.children.length > 1) {
                let cartesDedans = l.children;
                
                // si les deux lettres dans le div de decouvrement sont les memes
                if (cartesDedans[0].innerText == cartesDedans[1].innerText) {
                    return false;
                }

                // carte viens du main joueur
                if (cartesDedans[1].classList.contains("carteM")) mesLettres = true;

                // carte est originaire de cette ligne
                if (cartesDedans[1].classList.contains("l"+i)) {
                    cmpt = checkChangementPosition(cartesDedans[1], cmpt);
                }
            
            }

            //console.log("counter: " + cmpt);
            if (cmpt == -1) return false; // changement d'ordre des lettres

        }
        if (mesLettres) cmptMesLettres++
        if (cmptMesLettres >= 2) { // y a plus d'une ligne avec des nouvelles lettres posees
            return false;
        }
    }
    return true; // tout bon!
}

/**
 * formate l'etat de plateau donne en parametre
 * @param {list[string]} p
*/
function formaterPlateau(p){
    let kids = document.getElementById("board").children;
    for (let ligne of kids) { // on enleve les cartes sur le plateau
        while (ligne.hasChildNodes()){
            ligne.removeChild(ligne.firstChild)
        }
    };
    for (let i = 0; i < p.length; i++){
        let pos = 0;
        const idligne = `l${i}`
        for (lettre of p[i]){ // on cree lettre par lettre les mots sur le plateau
            document.getElementById(idligne).appendChild(templateCarteP(lettre,idligne, pos));
            pos++;
        }
    }
}

/**
 * ajout ou remplace les cartes dans la main du joueur
 * 
 * @param {list[string]} nouvCartes: cartes a mettre dans la main
 * @param {boolean} remplace: decide si on ajout les cartes ou les remplace
*/
function formaterMain(nouvCartes, remplace) {
    if (remplace) {
        deck.innerHTML = ""; // on enleve toutes le cartes dans la main
        mesCartes["action"] = [];
        mesCartes["valeurs"] = [];
    } else { // met a jour des cartes dans la main apres un jete
        mesCartes["action"] = cartesEnMainFin["action"].slice();
        mesCartes["valeurs"] = cartesEnMainFin["valeurs"].slice();
    }

    // console.log("modif", data)
    // console.log(document.getElementById("echanges").children);
    // for (let i = 0; i < document.getElementById("echanges").children.length; i++) {
    //     if (document.getElementById("echanges").children[i].classList.contains("carteM")) {
    //         document.getElementById("echanges").removeChild(document.getElementById("echanges").children[i]);
    //     }
    // }
    echanges.innerHTML = ""; //! refaire plus tard pour enleve que des cartes lettres

    for (let carte of nouvCartes) {
        // on verifie si la carte est une carte action
        if (carte.length > 1) {
            mesCartes["action"].push(carte);
            deck.appendChild(templateCarteA(carte));
        } else {
            mesCartes["valeurs"].push(carte);
            deck.appendChild(templateCarteM(carte));
        }
    }
    if (remplace) {
        cartesEnMainFin["valeurs"] = mesCartes["valeurs"].slice()
        cartesEnMainFin["action"] = mesCartes["action"].slice()

    }
    //console.log(mescartes)
}

/**
 * recoupere les mots du plateau et si la verification locale passe,
 * les envoie au serveur. si la verif locale passe pas, remet la main
 * du joueur et le plateau dans l'etat avant le coup
 * 
 * @emits jouerLettres {cartes: list[str], plateauModifie: list[str], lignesASupprimer: list[int]}
*/
function jouer() { 
    let plateau = [];
    let indexSupp = [];
    let index = 0;
    let cartesDeMain = []
    for (let ligne of document.getElementById("board").children){
        // console.log(ligne)
        if (ligne.children.length == 0){
            plateau.push("");
            index++;
            continue;
        }
        let l = "";
        for (let lettre of ligne.children){
            if (lettre.classList.contains("carteM")) {
                l += lettre.innerText;
                cartesDeMain.push(lettre.innerText);
                // console.log(lettre.innerText)
            } else if (lettre.children.length > 1){ // une carte a ete decouverte
                if (!indexSupp.includes(index)){
                    indexSupp.push(index);
                }
                let nouvCarte = lettre.children[1]
                l += nouvCarte.innerText;
                if (nouvCarte.classList.contains("carteM")) 
                    cartesDeMain.push(nouvCarte.innerText);
            } else if (lettre.children[0].classList.contains("carteIni")){
                l += lettre.children[0].innerText;
            } else {
                // console.log(lettre.innerText[0]);
                l += lettre.innerText[0];
            }
        }
        // console.log(l);
        plateau.push(l);
        index++;
    }

    // plateau doit toujours avoir 6 lignes
    while (plateau.length < 6) {
        plateau.push("");
    }

    if (verifLocale()){
        cartesEnMainFin["valeurs"] = mesCartes["valeurs"].slice();
        cartesEnMainFin["action"] = mesCartes["action"].slice();
        for (let c of cartesDeMain) {
            // on enleve toutes les cartes posees pendant le tour
            cartesEnMainFin["valeurs"].splice(cartesEnMainFin["valeurs"].indexOf(c), 1);
        }

        sio.emit("jouerLettres", {cartes : cartesDeMain,
                                plateauModifie : plateau,
                                lignesASupprimer : indexSupp});
    } else {
        alert("Regles de (de)placement pas respectees. Rejouer!");
        formaterPlateau(etatPlateau);
        let cartesListe = []
        for (let CV of mesCartes["valeurs"]) cartesListe.push(CV)
        for (let CA of mesCartes["action"]) cartesListe.push(CA)
        formaterMain(cartesListe, true);
    }
}

/**
 * declancher sur clique sur le boutton "piocher".
 * fait le joueur piocher une carte
 * 
 * @emits piocher
*/
function piocher(){
    cartesEnMainFin["valeurs"] = mesCartes["valeurs"].slice()
    cartesEnMainFin["action"] = mesCartes["action"].slice()
    sio.emit("piocher");
}

/**
 * recoupe les cartes lettres dans la zone d'echange et
 * les envoie au serveur avec l'emit "jeter".
 * 
 * @emits jeter {list[str]}
*/
function jeter(){
    cartes = []
    kids = document.getElementById("echanges").children
    for (let k of kids) {
        if (k.classList.contains("carteM")) {
            cartes.push(k.innerText)
        }
    }

    if (cartes.length == 0) {
        alert("Aucun cartes choisis pour jeter");
        return;
    }    

    // se souvenir des cartes non jetees
    cartesEnMainFin["valeurs"] = mesCartes["valeurs"].slice();
    cartesEnMainFin["action"] = mesCartes["action"].slice();
    for (let c of cartes) { // on enleve des cartes jetees
        cartesEnMainFin["valeurs"].splice(cartesEnMainFin["valeurs"].indexOf(c), 1);
    }

    sio.emit("jeter", cartes);
}

function jouerAction() {
    //! a implementer renvoyer la liste des cartes
}

//////* evenements socket

sio.on("connected", () => {
    // traite la connection du joueur
    sio.emit("inscriptionClient", {
        "pseudo": pseudo, "typeJeu": "OptiMot", 
        "joueursMax": joueursMax, "newGame": newGame, 
        "room": room, "jeuLang": jeuLang
    });
});

sio.on("echecJette", () => {
    alert("jette des cartes impossible ! veuillez faire une autre action")
});

sio.on("coupImpossible", () => {
    alert("coup impossible ! veuillez retenter");
});

/**
 * un nouveau etat du plateau renvoye par le serveur,
 * met a jour le plateau visuellement avec formaterPlateau
 * et dans le js aussi.
 * tout les bouttons pour joueur sont mis a disabled.
*/
sio.on("nouvPlateau",data => {
    etatPlateau = data;

    boutonsControle.forEach((b) => document.getElementById(b).setAttribute("disabled", "disabled"));

    formaterPlateau(etatPlateau)

    // pour assurer que si un joueur a pose des cartes dans le plateau
    // pas pendant son tour, les cartes sont pas perdues
    let cartesListe = []
    for (let CV of mesCartes["valeurs"]) cartesListe.push(CV)
    for (let CA of mesCartes["action"]) cartesListe.push(CA)
    formaterMain(cartesListe, true);
})


// data est un dictionnaire :
//  "cartes" {list de strings} - represente des cartes
//  "remplace" {boolean} - dit si les cartes remplace ma main ou s'y ajoute
sio.on("modifCartes", (data) => {
    formaterMain(data.cartes, data.remplace)
});

/**
 * dit au client que c'est leur tour, et enable tous les bouttons.
 * car si c'est pas son tour, on veut pas qu'il appuie sur des bouttons de jeu
*/  
sio.on("aToi", () => {
    boutonsControle.forEach((b) => document.getElementById(b).removeAttribute("disabled"))
});

/**
 * evaluation d'un coup cote serveur 
*/
sio.on("lignesIncorrectes", (data) => { // data: liste d'ints de lignes incorrectes
    if (data.length == 0) {
        mesCartes["valeurs"] = cartesEnMainFin["valeurs"].slice();
        mesCartes["action"] = cartesEnMainFin["action"].slice();
        // console.log("carteEnMainFin in lignesIncorrectes: ", cartesEnMainFin);
        // console.log("mesCartes dans lignesIncorrectes: ", mesCartes);
    } else {
        alert("Lignes incorrectes: " + data.join(", "))
        formaterPlateau(etatPlateau)
        let cartesListe = []
        for (let CV of mesCartes["valeurs"]) cartesListe.push(CV)
        for (let CA of mesCartes["action"]) cartesListe.push(CA)
        formaterMain(cartesListe, true);
    }
});

function retour() {
    window.location.assign(`/?pseudo=${pseudo}`); 
}

sio.on("finManche", (data) => {
    let finPartie = data.partieFini;
    let fin = "";
    finPartie ? fin = " Partie fini" : fin = " Manche fini";
    let messageFinManche = "Un joueur n'a plus de cartes dans sa main."+ fin +"!\n Tableau des Scores: \n";
    let i = 0;
    for (let nom of Object.keys(data.scores)){
        i++;
        messageFinManche += nom + " : " + data.scores[nom];
        if (i % 2 == 0){
            messageFinManche += "\n";
        } else {
            messageFinManche += ", "
        }
    }
    if (!finPartie){
        alert(messageFinManche);
    } else {
        texteFinPartie.innerText = messageFinManche;
        dialogFinPartie.classList.add("w-[calc(40vw)]","min-h-[calc(20vh)]","flex","flex-col","justify-around",
        "rounded","items-center", "p-2", "gap-1", "text-center");
        dialogFinPartie.showModal();
        }
    }
);


//////* on load 

// on ajoute des classes TW pour responsivite

for (let elem of document.getElementsByClassName("plateau")) {
    elem.classList.add(...tailleLignes, "min-w-[calc(4*"+ wCartesSM +")]");
}

cartes.classList.add(...tailleLignes, "w-11/12", "gap-1");

buttons.classList.add(
    "h-[calc("+ hBouttonPlatSM +")]", "mb-[calc("+ hGapSM +")]",
    "lg:mb-[calc("+ hGapLG +")]"
)

