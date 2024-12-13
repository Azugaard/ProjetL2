let sio = io();
pseudo = ""
let deck;
// de la forme {String lettre: Carte carte}
let main = {};
let timer;
let timeout;

function updateTimer(){
    if (timer > 0){ 
        document.getElementById("timer").innerHTML = `${timer}”`;
        timer--;
        timeout = setTimeout(updateTimer, 1000);
    } else {
        tempsEcoule();
    }
}

function clearContainers(){
    document.getElementById("plateau").replaceChildren();
    document.getElementById("cartes").replaceChildren();
    document.getElementById("mots").removeChild(document.getElementById("timer"));
}

sio.on("connected",()=> {
    if (pseudo == ""){
        pseudo = (Math.random() + 1).toString(36).substring(7);
    }
    sio.emit("inscrit", pseudo);
});

function rejouer(){
    sio.emit("encore", pseudo);
    document.getElementById("rejouerJeu").disabled = true;
}

sio.on("lettres",data =>{
    console.log("in letters", data["lettres"])
    let liste=[];
    lettresMot = data["lettres"];
    timer = data["timer"];
    for (let d of lettresMot){
        let carte = new Carte(d)
        liste.push(d);
        main[d] = carte;
        document.getElementById("cartes").innerHTML += `<div class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[208px] w-[104px] cursor-grab" draggable="true">${d}</div>`
    }
    deck = new Deck(liste);
    const newSpan = document.createElement("span");
    newSpan.id = "timer"
    newSpan.className = "item text-4xl flex items-center justify-center font-bold text-gray-700";
    document.getElementById("msg").parentNode.insertBefore(newSpan, msg.nextSibling);
    // effacer texte extra
    document.getElementById("points").innerHTML = "";
    document.getElementById("gagnant").innerHTML = "";
    document.getElementById("opti").innerHTML = "";
    updateTimer();
});

sio.on("resultat", data =>{
    clearTimeout(timeout);
    clearContainers();
    document.getElementById("points").innerHTML = data.message;
    // effacer texte
    document.getElementById("gagnant").innerHTML = "";
    document.getElementById("opti").innerHTML = "";
})

function tempsEcoule(){
    sio.emit("tentative",{"user": pseudo, "tentative":""});
}

function jouer(){
    let reponse = "";
    let cartesReponse = document.getElementById("plateau").children;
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
        document.getElementById("plateau").innerHTML += `<div class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[208px] w-[104px] cursor-grab" draggable="false">${d}</div>`
    }
    if (data.gagnants.length > 0) {

        let plur = (data.gagnants.length > 1);
        document.getElementById("gagnant").innerHTML = `Le${(plur)?"s":""} gagnant${(plur)?"s":""} ${(plur)?"sont":"est"} : ${data.gagnants}!`;
    } else {
        document.getElementById("gagnant").innerHTML = "Il n'y a aucun gagnants!"
    }
    document.getElementById("opti").innerHTML = `Une réponse optimal est écrit sur le plateau`;
    document.getElementById("rejouerJeu").disabled = false;
})

sio.on("choisirTypeLettre", () => {
    console.log("fairexhoix")
    choixVoyelle.disabled = false;
    choixConsonne.disabled = false;
});

document.getElementById("choixVoyelle").addEventListener("click", () => {
    sio.emit("recoitTypeLettre", "v");
});
document.getElementById("choixConsonne").addEventListener("click", () => {
    sio.emit("recoitTypeLettre", "c");
});