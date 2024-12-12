let sio = io();

let deck;
let reponse = ""
let map = {}
let timer;

sio.on("connected",()=> {
    let pseudo = (Math.random() + 1).toString(36).substring(7);
    sio.emit("inscrit", pseudo);
});


sio.on("lettres",data =>{
    let liste=[];
    for (d of data){
        let carte = new Carte(d)
        liste.push(d);
        map.set(d,carte)
        document.getElementById("cartes").innerHTML += `<div id= class="item flex items-center justify-center bg-gray-100 border border-gray-300 rounded h-[260px] w-[130px] cursor-grab" draggable="true">${d}</div>`
    }
    deck = new Deck(liste);
    timer = setTimeout(plusDeTemps(),40000)
});

function plusDeTemps(){
    io.emit("tentative","");
}

function jouer(){
    clearTimeout(timer);
    let cartesReponse = document.querySelectorAll('#plateau.item');
    for (c of cartesReponse){
        let id = c.innerText;
        reponse+=map[c.id];
    }
    io.emit("tentative",reponse);
}

sio.on("resultat")

