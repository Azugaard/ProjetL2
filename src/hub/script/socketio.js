let sio = io();

let newGame = false;
let jeuchoisis = "";
let roomAJoindre = "..."; // si newGame = false

// valeurs par defaut pour les jeux
let tailleTirage = 10;
let modeScrabble = false;
let joueursMax = 2;
let tempsLimite = 60;
let rounds = 2;
let lang = "FR"


// pour un alert a afficher au echec d'inscription
let urlQueryString = new URLSearchParams(window.location.search);
if (urlQueryString.has("echecMsg")) {
    alert(urlQueryString.get("echecMsg"));
}
let pseudo = (urlQueryString.has("pseudo") ? urlQueryString.get("pseudo") : "");
inputPseudo.value = pseudo;

const inputsJeux = 
{"MPL": 
    [
        {"id": "tailleTir", "type": "number", "min": 5, "value": 7,"label": "taille tirage: "},
        {"id": "scrabble", "type": "checkbox", "label": "mode scrabble? "},
        {"id": "jeuLang", "type": "select", "label": "langue: ", 
            "options": [{"value": "FR", "texte": "Francais"}, {"value": "EN", "texte": "Anglais"}]}
    ], 
"BananaSolitaire":
    [
        {"id": "tailleTir", "type": "number", "min": 10, "value": 10,"label": "taille tirage: "},
        {"id": "jeuLang", "type": "select", "label": "langue: ", 
            "options": [{"value": "FR", "texte": "Francais"}, {"value": "EN", "texte": "Anglais"}]}
    ],
"BananaChrono": 
    [
        {"id": "tailleTir", "type": "number", "min": 10, "value": 10,"label": "taille tirage: "},
        {"id": "jMax", "type": "number", "min": 1, "value": 1, "label": "nb joueurs: "},
        {"id": "jeuLang", "type": "select", "label": "langue: ", 
            "options": [{"value": "FR", "texte": "Francais"}, {"value": "EN", "texte": "Anglais"}]}
    ],
"CompteEstBon":
    [
        {"id": "jMax", "type": "number", "min": 1, "value": 1, "label": "nb joueurs: "},
        {"id": "tLimite", "type": "number", "min": 60, "value": 60, "label": "temps limite: "},
    ],
"ChiffresEtLettres": 
    [
        {"id": "tailleTir", "type": "number", "min": 5, "value": 7,"label": "taille tirage: "},
        {"id": "scrabble", "type": "checkbox", "label": "mode scrabble? "},
        {"id": "jMax", "type": "number", "min": 1, "value": 1, "label": "nb joueurs: "},
        {"id": "nbRounds", "type": "number", "min": 1, "value": 1, "label": "nb rounds: "},
        {"id": "tLimite", "type": "number", "min": 60, "value": 60, "label": "temps limite: "},
        {"id": "jeuLang", "type": "select", "label": "langue: ", 
            "options": [{"value": "FR", "texte": "Francais"}, {"value": "EN", "texte": "Anglais"}]}
    ],
"default": // OptiMot, BananaCafe
    [
        {"id": "jMax", "type": "number", "min": 1, "value": 1, "label": "nb joueurs: "},
        {"id": "jeuLang", "type": "select", "label": "langue: ", 
            "options": [{"value": "FR", "texte": "Francais"}, {"value": "EN", "texte": "Anglais"}]}
    ]
};

function fabriquerInput(dico) {
    let type = dico["type"];
    let elem;
    let label;
    if (type == "select") {
        elem = document.createElement("select");
        elem.setAttribute("id", dico["id"]);
        for (let op of dico["options"]) {
            let option = document.createElement("option");
            option.setAttribute("value", op["value"]);
            option.innerHTML = op["texte"];
            if (op.value == "FR"){
                option.selected = true;
            }
            elem.appendChild(option)
        }
        label = document.createElement("label");
        label.setAttribute("for", dico["id"]);
        label.innerHTML = dico["label"]
    } else if (type == "checkbox") {
        elem = document.createElement("input");
        elem.setAttribute("type", dico["type"]);
        elem.setAttribute("id", dico["id"]);
        if (dico["type"] == "number") elem.setAttribute("min", dico["min"])
        label = document.createElement("label");
        label.setAttribute("for", dico["id"]);
        label.innerHTML = dico["label"];    
    }
    else {
        elem = document.createElement("input");
        elem.setAttribute("type", dico["type"]);
        elem.setAttribute("id", dico["id"]);
        if (dico["type"] != "checkbox") {
            elem.required = true;
            elem.setAttribute("min", dico["min"])
            elem.setAttribute("value", dico["value"])
        }
        label = document.createElement("label");
        label.setAttribute("for", dico["id"]);
        label.innerHTML = dico["label"];    
    }
    elem.classList.add("font-normal", "rounded", "bg-zinc-100", "text-black");
    let nouvDiv = document.createElement("div");
    nouvDiv.append(label, elem)
    parametres.appendChild(nouvDiv);
}

function afficherParametres(elem) {
    let jeuChoisi = elem.value;
    parametres.innerHTML = "";
    if (jeuChoisi == "OptiMot" || jeuChoisi == "BananaCafe") {
        jeuChoisi = "default";
    }
    for (let input of inputsJeux[jeuChoisi]) {
        fabriquerInput(input);
    }
}

// fonction pour automatiquement fabriquer et formater les boutons pour joindre un jeu deja cree
function fabriqueRoomBox(roomId, roomData) {
    console.log("Fabrication de bouton:", roomId, roomData);
    let gameName = roomData["nomDuJeu"];

    // on cree le boutton formate avec tout les infos du jeu en question
    let roomBox = document.createElement("button");
    roomBox.setAttribute("id", roomId);
    roomBox.classList.add("w-auto","px-1", "my-0.5","rounded","bg-white","text-black","font-medium", "bg-sky-500/35");
    roomBox.addEventListener("click", function(e) {
        joindreJeu(gameName, roomId);
        // console.log("clicked on button", this.id);
    });

    // le string formate
    let scrabble = "";
    let langue = "";
    if ("modeScrabble" in roomData && roomData["modeScrabble"]) scrabble = " scrabble";
    if ("jeuLang" in roomData) langue = ` (${roomData["jeuLang"]})`;

    let innerhtml = `${gameName}${scrabble}${langue}: `;
    innerhtml += `<span id="${roomId}PNum">${roomData["numJoueurs"]}</span>`;
    if (gameName != "MPL") 
        innerhtml += `/${roomData["numJoueursMax"]}`;

    innerhtml += " pers.";
    roomBox.innerHTML = innerhtml;

    // on renvoi un objet du DOM et non du string de html
    return roomBox;
}

// evenement pour mettre a jour la liste des jeux joingnable 
sio.on("updateRoomDispo", (updateData) => {
    // console.log("Mis a jour de boutons:", updateData);
    let roomId = updateData["roomId"];
    let updateType = updateData["type"];

    switch (updateType) {
        case "numJoueurs": // si un joueur a join ou quitee un jeu, on change le compteur du jeu
            let playerCounter = document.getElementById(roomId + "PNum");
            playerCounter.innerText = updateData["numJoueurs"];
            break;
        case "unJoinable": // si il n'y a plus de joueurs / si un jeux commence
            let buttonElt = document.getElementById(roomId);
            buttonElt.nextSibling.remove(); // on pose toujour sun <br> apres la creation d'un des divs, donc cette ligne le supprime
            buttonElt.remove();
            break;
        case "nouveauJeu": // pour l'apparition d'un nouveau jeu apres le chargement initial du HUB
            let roomInfo = updateData["jeu"];
            let newGameButton = fabriqueRoomBox(roomId, roomInfo);
            boutonsJeux.appendChild(newGameButton);
            boutonsJeux.appendChild(document.createElement("br"));
            break;
        default:
            console.log("Erreur: le type d'update '" + updateType + "' n'existe pas!");

    }
});

sio.on("roomsDispo", roomsDispo => {
    // console.log("roomsDispo: " + Object.keys(roomsDispo))
    boutonsJeux.innerHTML = "";
    for (let roomId of Object.keys(roomsDispo)) {
        let roomData = roomsDispo[roomId];
        // console.log(roomId, roomsDispo[roomId])
        let roomBox = fabriqueRoomBox(roomId, roomData);
        boutonsJeux.appendChild(roomBox);
        boutonsJeux.appendChild(document.createElement("br"));
    }
});

function joindreJeu(jeu, roomId){
    let pseudo = document.getElementById("inputPseudo").value;

    if (pseudo.match(/^[a-zA-Z0-9]+$/) != null) {
        console.log("pseudo correct", jeu)
        //! need to make server route to check if username is valid (doesn't already exist) (use fetch())
        //! if it isn't valid, show on web client somewhere that it must be changed

        //? can maybe be done server side using a POST form in the html (NOT a TODO. for Thor to come back to sometime)
        switch (jeu) {
            case "MPL":
                window.location.assign(`/MotPlusLong?pseudo=${pseudo}&room=${roomId}&newGame=false&ChiffresEtLettres=false`);
                break;
            case "OptiMot":
                window.location.assign(`/OptiMot?pseudo=${pseudo}&room=${roomId}&newGame=false`);
                break;
            case "BananaCafe":
                window.location.assign(`/Banana?type=Cafe&pseudo=${pseudo}&room=${roomId}&newGame=false`);
                break;
            case "BananaSolitaire":
                window.location.assign(`/Banana?type=Solitaire&pseudo=${pseudo}&room=${roomId}&newGame=false`);
                break;
            case "BananaChrono":
                window.location.assign(`/Banana?type=Chrono&pseudo=${pseudo}&room=${roomId}&newGame=false`);
                break;
            case "CompteEstBon":
                window.location.assign(`/CompteEstBon?pseudo=${pseudo}&room=${roomId}&newGame=false`);
                break;
            case "ChiffresEtLettres":
                window.location.assign(`/MotPlusLong?pseudo=${pseudo}&room=${roomId}&newGame=false&ChiffresEtLettres=true`);
        }
    } else {
        alert("veuillez entre un pseudo!")
    }
}

function inscrire(){
    console.log("coucou");
    let type = jeux.value;
    
    if (inputPseudo.value.match(/^[a-zA-Z0-9]+$/) == null) {
        alert("veuillez entre un pseudo!");
        return;
    }
    let pseudo = inputPseudo.value;
    
    let tt;
    let JM;
    let tempsLim;
    if (document.getElementById("tailleTir") != null) {
        tt = tailleTir.value ? tailleTir.value : tailleTirage;
    } 
    if (document.getElementById("jMax") != null) {
        JM = jMax.value ? jMax.value : joueursMax;
    }
    if (document.getElementById("tLimite") != null) {
        tempsLim = tLimite.value ? tLimite.value : tempsLimite;
    }
    if (document.getElementById("scrabble") != null) {
        modeScrabble = scrabble.checked;
    }
    if (document.getElementById("jeuLang") != null) {
        lang = jeuLang.value;
    }

    if (type == "MPL") {
        window.location.assign(`/MotPlusLong?pseudo=${pseudo}&newGame=true&tailleTirage=${tt}&scrabble=${modeScrabble}&jeuLang=${lang}`);
    } else if (type == "BananaChrono") {
        window.location.assign(`/Banana?pseudo=${pseudo}&type=Chrono&newGame=true&joueursMax=${JM}&tailleTirage${tt}&jeuLang=${lang}`)
    } else if (type == "BananaSolitaire") {
        window.location.assign(`/Banana?pseudo=${pseudo}&type=Solitaire&newGame=true&tailleTirage=${tt}&jeuLang=${lang}`)
    } else if (type == "CompteEstBon") {
        window.location.assign(`/CompteEstBon?pseudo=${pseudo}&newGame=true&joueursMax=${JM}&tempsLimite=${tempsLim}`)
    } else if (type == "ChiffresEtLettres") {
        rounds = nbRounds.value;
        window.location.assign(
            `/MotPlusLong?pseudo=${pseudo}&newGame=true&ChiffresEtLettres=true&joueursMax=${JM}&tailleTirage=${tt}&scrabble=${modeScrabble}&tempsLimite=${tempsLim}&rounds=${rounds}&jeuLang=${lang}`
        );
    } else { // OptiMot, BananaCafe
        if (type == "OptiMot"){
            window.location.assign(`/OptiMot?pseudo=${pseudo}&newGame=true&joueursMax=${JM}&jeuLang=${lang}`);
        } else if (type == "BananaCafe") {
            window.location.assign(`/Banana?pseudo=${pseudo}&type=Cafe&newGame=true&joueursMax=${JM}&jeuLang=${lang}`);
        }
    } 
}
document.getElementById("formulaireInscription").addEventListener("submit",inscrire);
// pour s'assurer que MPL est l'option selection on load
for (let kid of document.getElementById("jeux")) {
    kid.removeAttribute("selected");
}
choixMPL.setAttribute("selected", "selected");
