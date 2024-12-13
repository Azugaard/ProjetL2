class Carte{

    constructor(valeur){
        this.lettre = valeur;
    }

    getCarteValeur(){
        return this.lettre;
    }
}

class Deck{
    constructor(liste){
        this.listeCarte = []
        for (let c of liste){
            this.listeCarte.push(c);
        }
    }

    getDeckLongueur(){
        return this.listeCarte.length
    }
}


