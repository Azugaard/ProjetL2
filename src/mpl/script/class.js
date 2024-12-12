class Carte{
    lettre;

    constructor(valeur){
        lettre = valeur;
    }

    getCarteValeur(){
        return lettre;
    }
}

class Deck{
    listeCarte = [];

    constructor(liste){
        for (c of liste){
            listeCarte.push(c);
        }
    }

    getDeckLongueur(){
        return listeCarte.length
    }
}


