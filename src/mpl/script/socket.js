let sio = io();
pseudo = ""
let deck;
// de la forme {String lettre: Carte carte}
let main = {};
let timer = 40;

function updateTimer(){
    if (timer > 0){ 
        document.getElementById("timer").innerHTML = `${timer}”`;
        timer--;
        setTimeout(updateTimer, 1000);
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
}

sio.on("lettres",data =>{
    let liste=[];
    for (d of data){
        let carte = new Carte(d)
        liste.push(d);
        main.set(d,carte)
        document.getElementById("cartes").innerHTML += `<div class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[260px] w-[130px] cursor-grab" draggable="true">${d}</div>`
    }
    deck = new Deck(liste);
    const newSpan = document.createElement("span");
    newSpan.id = "timer"
    newSpan.className = "item text-4xl flex items-center justify-center font-bold text-gray-700";
    document.getElementById("msg").parentNode.insertBefore(newSpan, msg.nextSibling);
    updateTimer();
});

sio.on("resultat", data =>{
    clearContainers();
    document.getElementById("points").innerHTML = data.message;
})

function tempsEcoule(){
    io.emit("tentative",{"user": pseudo, "tentative":""});
}

function jouer(){
    let reponse = "";
    let cartesReponse = document.querySelectorAll('#plateau.item');
    for (c of cartesReponse){
        let lettre = c.innerText;
        reponse+=main[lettre].getCarteValeur();
    }
    io.emit("tentative",{"user":pseudo, "tentative":reponse});
}

sio.on("gagnant",data =>{
    for (d of data.motOpt){
        let carte = new Carte(d);
        document.getElementById("cartes").innerHTML += `<div class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[260px] w-[130px] cursor-grab" draggable="false">${d}</div>`
    }
    if (data.gagnants > 0) {

        let plur = (data.gagnants > 1);
        document.getElementById("gagnant").innerHTML = `Le${(plur)?"s":""} gagnant${(plur)?"s":""} ${(plur)?"sont":"est"} : ${data.gagnants}!`;
    } else {
        document.getElementById("gagnant").innerHTML = "Il n'y a aucun gagnants!"
    }
    document.getElementById("opti").innerHTML = `La réponse optimal est écrit sur le plateau`;
})

