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

sio.on("roomsDispo", roomsDispo => {
    // // permet de se connecter au serveur et voir si il y a deja un jeu en cours
    // // si c'est le cas, cache les boutons mennant aux autres jeux
    // if (data["typeJeu"]){ 
    //     // pour tout les bouttons de jeux
    //     for (let option of document.getElementById("choix").children){
    //         if (data["typeJeu"] != option.id){ // si ce n'est pas le button pour le jeu en cours, cache le
    //             option.style.visibility = "hidden";
    //         }
    //     }
    // }
    // inputPseudo.style.visibility = "visible";

    console.log("roomsDispo: " + Object.keys(roomsDispo))
    boutonsJeux.innerHTML = "";
    for (let jeu of Object.keys(roomsDispo)) {
        console.log(jeu)
        let elem = document.createElement("button");
        elem.setAttribute("id", jeu);
        elem.classList.add("w-auto","px-1","rounded","bg-ehite","text-black","font-medium");
        elem.addEventListener("click", function(ev) {
            joindreJeu(this.id)
            console.log("clicked on button", this.id)
        });
        elem.innerHTML = "joindre un jeu de " + jeu;
        boutonsJeux.appendChild(elem);
    }
});

function joindreJeu(jeu){
    let pseudo = document.getElementById("inputPseudo").value;

    if (pseudo.match(/^[a-zA-Z0-9]+$/) != null) {
        //! need to make server route to check if username is valid (doesn't already exist) (use fetch())
        //! if it isn't valid, show on web client somewhere that it must be changed

        //? can maybe be done server side using a POST form in the html (NOT a TODO. for Thor to come back to sometime)
        if (jeu == "MPL"){
            window.location.assign(`/MotPlusLong?pseudo=${pseudo}&newGame=false`);
        } else if (jeu == "OptiMot") {
            window.location.assign(`/OptiMot?pseudo=${pseudo}&newGame=false`);
        } else if (jeu == "BananaCafe") {
            window.location.assign(`/Banana?type=Cafe&pseudo=${pseudo}&newGame=false`)
        } else if (jeu == "BananaSolitaire") {
            window.location.assign(`/Banana?type=Solitaire&pseudo=${pseudo}&newGame=false`)
        } else if (jeu == "BananaChrono") {
            window.location.assign(`/Banana?type=Chrono&pseudo=${pseudo}&newGame=false`)
        } else if (jeu == "CompteEstBone") {
            window.location.assign(`/CompteEstBon?pseudo=${pseudo}&newGame=false`)
        } else { // chiffres et lettres
            //? ca renvoie ou? sur MPL comme c'est le premier jeu?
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
