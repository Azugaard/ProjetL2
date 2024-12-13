let sio = io();
pseudo = ""
let deck;
let main = {};
let timer = 40;

"”"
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
    document.getElementById("plateau").replaceChildren;
    document.getElementById("cartes").replaceChildren;
    document.getElementById("mots").removeChild(document.getElementById("timer"));
}

sio.on("connected",()=> {
    if (pseudo == ""){
        pseudo = (Math.random() + 1).toString(36).substring(7);
    }
    sio.emit("inscrit", pseudo);
});

function rejouer(){
    sio.emit("inscrit", pseudo);
}

sio.on("lettres",data =>{
    let liste=[];
    for (d of data){
        let carte = new Carte(d)
        liste.push(d);
        main.set(d,carte)
        document.getElementById("cartes").innerHTML += `<div id= class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[260px] w-[130px] cursor-grab" draggable="true">${d}</div>`
    }
    deck = new Deck(liste);
    const newSpan = document.createElement("span");
    newSpan.id = "timer"
    newSpan.className = "item text-4xl flex items-center justify-center font-bold text-gray-700";
    document.getElementById("msg").parentNode.insertBefore(newSpan, msg.nextSibling);
    updateTimer();
    jouer();
});

sio.on("resultat", data =>{
    clearContainers();
    document.getElementById("points").innerHTML = data.message;
})

function tempsEcoule(){
    io.emit("tentative","");
}

function jouer(){
    let reponse = "";
    let cartesReponse = document.querySelectorAll('#plateau.item');
    for (c of cartesReponse){
        let id = c.innerText;
        reponse+=main[id];
    }
    document.getElementById("mots").removeChild(document.getElementById("timer"))
    io.emit("tentative",reponse);
}

sio.on("gagnant",data =>{
    for (d of data.motOpt){
        let carte = new Carte(d);
        document.getElementById("cartes").innerHTML += `<div class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[260px] w-[130px] cursor-grab" draggable="false">${d}</div>`
    }
    document.getElementById("gagnant").innerHTML = `Le(s) gagnant(s) est/sont : ${data.gagnants}!`;
    document.getElementById("opti").innerHTML = `La réponse optimal est écrit sur le plateau`;
})

