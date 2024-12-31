let sio = io();
let monpseudo = "";
let jeuchoisis = "";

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
    pseudo.style.visibility = "visible";
})

function jouer(jeu){
    if (!document.getElementById("pseudo").value == ""){
        pseudo = document.getElementById("pseudo").value;
        jeuchoisis = jeu;
        //! need to make server route to check if username is valid (doesn't already exist) (use fetch())
        //! if it isn't valid, show on web client somewhere that it must be changed

        //? can maybe be done server side using a POST form in the html (NOT a TODO. for Thor to come back to sometime)
        if (jeuchoisis == "MPL"){
            window.location.assign(`/MotPlusLong?pseudo=${pseudo}`);
        } else {
            window.location.assign(`/OptiMot?pseudo=${pseudo}`);
        }
    }
}

sio.on("echecInscription",data =>{
    document.getElementById("info").style.visibility = "visible";
        document.getElementById("info").innerText = data["raison"];
})

