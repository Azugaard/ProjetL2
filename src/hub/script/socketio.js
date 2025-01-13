let sio = io();

//! a implementer en input graphic dans le html
let newGame = true;
let jeuchoisis = "";
let roomAJoindre = "..."; // si newGame = false
// MOT PLUS LONG
let tailleTirage = 10;
let modeScrabble = false;
// OPTIMOT
let joueursMax = 8;


// pour un alert a afficher au echec d'inscription
let urlQueryString = new URLSearchParams(window.location.search);
if (urlQueryString.has("echecMsg")) {
    alert(urlQueryString.get("echecMsg"));
}

sio.on("connected",data => {
    // permet de se connecter au serveur et voir si il y a deja un jeu en cours
    // si c'est le cas, cache les boutons mennant aux autres jeux
    if (data["typeJeu"]){ 
        // pour tout les bouttons de jeux
        for (let option of document.getElementById("choix").children){
            if (data["typeJeu"] != option.id){ // si ce n'est pas le button pour le jeu en cours, cache le
                option.style.visibility = "hidden";
            }
        }
    }
    inputPseudo.style.visibility = "visible";
});

function jouer(jeu){
    let pseudo = document.getElementById("inputPseudo").value;

    if (!pseudo.match(/\s*/)) {
        jeuchoisis = jeu;
        //! need to make server route to check if username is valid (doesn't already exist) (use fetch())
        //! if it isn't valid, show on web client somewhere that it must be changed

        //? can maybe be done server side using a POST form in the html (NOT a TODO. for Thor to come back to sometime)
        if (jeuchoisis == "MPL"){
            window.location.assign(`/MotPlusLong?pseudo=${pseudo}&newGame=${newGame}&tailleTirage=${tailleTirage}&scrabble=${modeScrabble}`);
        } else {
            window.location.assign(`/OptiMot?pseudo=${pseudo}&newGame=${newGame}&joueursMax=${joueursMax}`);
        }
    }
}

sio.on("echecInscription",data => {
    document.getElementById("info").style.visibility = "visible";
    document.getElementById("info").innerText = data["raison"];
})

