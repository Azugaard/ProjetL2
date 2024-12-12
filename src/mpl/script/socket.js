sio = io();

sio.on("lettres",data =>{
    let liste=[];
    i = 1;
    for (d of data){
        liste.push(new Carte(d));
    }
    deck = new Deck(liste);
    plateau = new PlateauDeJeu;
    cartes.innerHTML =
});
