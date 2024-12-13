let sio = io();

let deck;
let reponse = "";
let main = {};
let timer = 40;

"”"
function updateTimer(){
    if (timer > 0){
        document.getElementById("timer");
    }
}

function clearContainers(){
    document.getElementById("plateau").replaceChildren;
    document.getElementById("cartes").replaceChildren;
}

sio.on("connected",()=> {
    let pseudo = (Math.random() + 1).toString(36).substring(7);
    sio.emit("inscrit", pseudo);
});


sio.on("lettres",data =>{
    let liste=[];
    for (d of data){
        let carte = new Carte(d)
        liste.push(d);
        main.set(d,carte)
        document.getElementById("cartes").innerHTML += `<div id= class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[260px] w-[130px] cursor-grab" draggable="true">${d}</div>`
    }
    deck = new Deck(liste);
    timer = setTimeout(tempsEcoule(),40000)
});

function tempsEcoule(){
    io.emit("tentative","");
}

function jouer(){
    clearTimeout(timer);
    let cartesReponse = document.querySelectorAll('#plateau.item');
    for (c of cartesReponse){
        let id = c.innerText;
        reponse+=main[id];
    }
    io.emit("tentative",reponse);
}

sio.on("gagnant",data =>{
    clearContainers();
    for (d of data.motOpt){
        let carte = new Carte(d);
        document.getElementById("cartes").innerHTML += `<div class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[260px] w-[130px] cursor-grab" draggable="false">${d}</div>`
    }
    document.getElementById("mots").innerHTML += ``
})

