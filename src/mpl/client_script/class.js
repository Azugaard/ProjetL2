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

class PlateauDeJeu{
    nombreDeLettre;
    plateau = Array.apply(null, Array(nombreDeLettre)).map(function () {});

    constructor(nbr){
        nombreDeLettre = nbr;
    }

    setIndexValeur(i,carte){
        plateau[i] = carte;
    }
}





const CARTES = document.getElementById("cartes");
const PLATEAU = document.getElementById("plateau");

