let sio = io();
let monpseudo = "";
let jeuchoisis = "";

sio.on("connected",data => {
    if (data.typeJeu){
        for (let option of document.getElementById("choix").children){
            if (data.typeJeu != option.id){
                option.style.visibility = "hidden";
            }
        }
    }
    pseudo.style.visibility = "visible"
})

function jouer(jeu){
    if (!document.getElementById("pseudo").value == ""){
        pseudo = document.getElementById("pseudo").value;
        jeuchoisis = jeu;
        sio.emit("inscriptionClient",{pseudo : monpseudo, typeJeu : jeuchoisis});
        if (jeuchoisis == "MPL"){
            window.location.assign("/MotPlusLong");
        } else {
            window.location.assign("/OptiMot")
        }
    }
}

sio.on("echecInscription",data =>{
    document.getElementById("info").style.visibility = "visible";
        document.getElementById("info").innerText = data.raison;
})

