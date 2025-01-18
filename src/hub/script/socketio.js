let sio = io();

//! a implementer en input graphic dans le html
let newGame = false;
let jeuchoisis = "";
let roomAJoindre = "..."; // si newGame = false

// valeurs par defaut pour les jeux
let tailleTirage = 10;
let modeScrabble = false;
let joueursMax = 2;
let tempsLimite = 60;


// pour un alert a afficher au echec d'inscription
let urlQueryString = new URLSearchParams(window.location.search);
if (urlQueryString.has("echecMsg")) {
    alert(urlQueryString.get("echecMsg"));
}
let pseudo = (urlQueryString.has("pseudo") ? urlQueryString.get("pseudo") : "");
inputPseudo.value = pseudo;

function afficherParametres(elem) {
    let jeuChoisi = elem.value;
    console.log(jeuChoisi)
    parametres.innerHTML = "";
    switch (jeuChoisi) {
        case "MPL":
            let elem1 = document.createElement("input");
            elem1.setAttribute("type", "number");
            elem1.setAttribute("id", "tailleTir");
            elem1.setAttribute("min", 5)
            let label1 = document.createElement("label");
            label1.setAttribute("for", "tailleTir");
            label1.innerHTML = "taille tirage: "
            let lineBreak1 = document.createElement("br")

            let elem2 = document.createElement("input");
            elem2.setAttribute("type", "checkbox");
            elem2.setAttribute("id", "scrabble");
            let label2 = document.createElement("label");
            label2.setAttribute("for", "scrabble")
            label2.innerHTML = "mode scrabble? "
            // let div1 = document.createElement("div");
            // let div2 = document.createElement("div");

            parametres.append(label1, elem1, lineBreak1, label2, elem2);
            break;
        case "BananaSolitaire": case "BananaChrono":
            let elem3 = document.createElement("input");
            elem3.setAttribute("type", "number");
            elem3.setAttribute("id", "tailleTir");
            elem3.setAttribute("min", 10)
            let label3 = document.createElement("label");
            label3.setAttribute("for", "tailleTir");
            label3.innerHTML = "taille tirage:"
            let lineBreak2 = document.createElement("br");

            parametres.append(label3, elem3, lineBreak2);
            
            switch (jeuChoisi) {
                case "BananaChrono":
                    let elem = document.createElement("input");
                    elem.setAttribute("type", "number")
                    elem.setAttribute("id", "jMax");
                    elem.setAttribute("min", 1);
                    let label = document.createElement("label");
                    label.setAttribute("for", "jMax");
                    label.innerHTML = "nb joueurs: "

                    parametres.append(label, elem);
                    break;
                default: break; 
            }

            break;
        default: // cas OptiMot, BananaCafe, CompteEstBon
            let elem5 = document.createElement("input");
            elem5.setAttribute("type", "number")
            elem5.setAttribute("id", "jMax");
            elem5.setAttribute("min", 1);
            let label5 = document.createElement("label");
            label5.setAttribute("for", "jMax");
            label5.innerHTML = "nb joueurs: "

            parametres.append(label5, elem5);

            if (jeuChoisi == "CompteEstBon") {
                let elem6 = document.createElement("input");
                elem6.setAttribute("type", "number")
                elem6.setAttribute("id", "tLimite");
                elem6.setAttribute("min", 30);
                let label6 = document.createElement("label");
                label6.setAttribute("for", "tLimite");
                label6.innerHTML = "temps limite: ";
                let lineBreak3 = document.createElement("br");

                parametres.append(lineBreak3, label6, elem6);
            }

            break;
    }
}

// fonction pour automatiquement fabriquer et formater les boutons pour joindre un jeu deja cree
function fabriqueRoomBox(roomId, roomData) {
    console.log("Fabrication de bouton:", roomId, roomData);
    let gameName = roomData["nomDuJeu"];

    // on cree le boutton formate avec tout les infos du jeu en question
    let roomBox = document.createElement("button");
    roomBox.setAttribute("id", roomId);
    roomBox.classList.add("w-auto","px-1", "my-0.5","rounded","bg-white","text-black","font-medium");
    roomBox.addEventListener("click", function(e) {
        joindreJeu(gameName, roomId);
        // console.log("clicked on button", this.id);
    });

    // le string formate
    let innerhtml = gameName + ": ";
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
    console.log("Mis a jour de boutons:", updateData);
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

    console.log("roomsDispo: " + Object.keys(roomsDispo))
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
            case "Chiffres Et Lettres":
                window.location.assign(`/MotPlusLong?pseudo=${pseudo}&room=${roomId}&newGame=false&ChiffresEtLettres=true`);
        }
    } else {
        alert("veuillez entre un pseudo!")
    }
}

function inscrire(){
    let type = jeux.value;
    
    if (inputPseudo.value.match(/^[a-zA-Z0-9]+$/) == null) {
        alert("veuillez entre un pseudo!");
        return;
    }
    let pseudo = inputPseudo.value;
    
    //* on peut pas factoriser tt et JM car les champs ne sont pas toujours presents dans le DOM
    if (type == "MPL") {
        let tt = tailleTir.value ? tailleTir.value : tailleTirage;
        modeScrabble = scrabble.checked;
        window.location.assign(`/MotPlusLong?pseudo=${pseudo}&newGame=true&tailleTirage=${tt}&scrabble=${modeScrabble}`);
    } else if (type == "BananaChrono") {
        let JM = jMax.value ? jMax.value : joueursMax;
        let tt = tailleTir.value ? tailleTir.value : tailleTirage;
        window.location.assign(`/Banana?pseudo=${pseudo}&type=Chrono&newGame=true&joueursMax=${JM}&tailleTirage${tt}`)
    } else if (type == "BananaSolitaire") {
        let tt = tailleTir.value ? tailleTir.value : tailleTirage;
        window.location.assign(`/Banana?pseudo=${pseudo}&type=Solitaire&newGame=true&tailleTirage=${tt}`)
    } else if (type == "CompteEstBon") {
        let JM = jMax.value ? jMax.value : joueursMax;
        let tempsLim = tLimite.value ? tLimite.value : tempsLimite;
        window.location.assign(`/CompteEstBon?pseudo=${pseudo}&newGame=true&joueursMax=${JM}&tempsLimite=${tempsLim}`)
    } else if (type == "ChiffresEtLettres") {
        let JM = jMax.value ? jMax.value : joueursMax;
        window.location.assign(`/MotPlusLong?pseudo=${pseudo}&newGame=true&ChiffresEtLettres=true&joueursMax=${JM}`);
    } else { // OptiMot, BananaCafe
        let JM = jMax.value ? jMax.value : joueursMax;
        if (type == "OptiMot"){
            window.location.assign(`/OptiMot?pseudo=${pseudo}&newGame=true&joueursMax=${JM}`);
        } else if (type == "BananaCafe") {
            window.location.assign(`/Banana?pseudo=${pseudo}&type=Cafe&newGame=true&joueursMax=${JM}`);
        } else { //CompteEstBon
            window.location.assign(`/CompteEstBon?pseudo=${pseudo}&newGame=true`);
        }
    } 

}
choixMPL.setAttribute("selected", "selected")
