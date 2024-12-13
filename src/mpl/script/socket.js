let sio = io();
pseudo = ""
let deck;
// de la forme {String lettre: Carte carte}
let main = {};
let timeLeft;
let timeout;

function updateTimer(){
    if (timeLeft > 0){ 
        timer.innerHTML = `${timeLeft}”`;
        timeLeft--;
        timeout = setTimeout(updateTimer, 1000);
    } else {
        tempsEcoule();
    }
}

function clearContainers(){
    plateau.replaceChildren();
    cartes.replaceChildren();
    if (document.getElementById("timer"))
        mots.removeChild(document.getElementById("timer"));
}

sio.on("connected",()=> {
    if (pseudo == ""){
        pseudo = (Math.random() + 1).toString(36).substring(7);
    }
    sio.emit("inscrit", pseudo);
});

function rejouer(){
    sio.emit("encore", pseudo);
    rejouerJeu.disabled = true;
}

sio.on("lettres",data =>{
    let liste=[];
    lettresMot = data["lettres"];
    timeLeft = data["timer"];
    console.log(data);
    for (let d of lettresMot){
        let carte = new Carte(d)
        liste.push(d);
        main[d] = carte;
        cartes.innerHTML += `<div class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[208px] w-[104px] cursor-grab" draggable="true">${d}</div>`
    }
    deck = new Deck(liste);
    const newSpan = document.createElement("span");
    newSpan.id = "timer"
    newSpan.className = "item text-4xl flex items-center justify-center font-bold text-gray-700";
    msg.parentNode.insertBefore(newSpan, msg.nextSibling);
    // effacer texte extra
    points.innerHTML = "";
    gagnant.innerHTML = "";
    opti.innerHTML = "";
    updateTimer();
});

sio.on("resultat", data =>{
    clearTimeout(timeout);
    clearContainers();
    points.innerHTML = data.message;
    // effacer texte
    gagnant.innerHTML = "";
    opti.innerHTML = "";
})

function tempsEcoule(){
    sio.emit("tentative",{"user": pseudo, "tentative":""});
}

function jouer(){
    let reponse = "";
    let cartesReponse = plateau.children;
    for (let c of cartesReponse){
        let lettre = c.innerText;
        reponse+=main[lettre].getCarteValeur();
    }
    sio.emit("tentative",{"user":pseudo, "tentative":reponse});
}

sio.on("gagnants",data =>{
    // console.log(data);
    for (let d of data.motOpt){
        let carte = new Carte(d);
        plateau.innerHTML += `<div class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[208px] w-[104px] cursor-grab" draggable="false">${d}</div>`
    }
    if (data.gagnants.length > 0) {

        let plur = (data.gagnants.length > 1);
        gagnant.innerHTML = `Le${(plur)?"s":""} gagnant${(plur)?"s":""} ${(plur)?"sont":"est"} : ${data.gagnants}!`;
    } else {
        gagnant.innerHTML = "Il n'y a aucun gagnants!"
    }
    opti.innerHTML = `Une réponse optimal est écrit sur le plateau`;
    rejouerJeu.disabled = false;
})

