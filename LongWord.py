import random, json, Jeu
from itertools import combinations

class LongWord(Jeu):
    CONSONNE=['B', 'C', 'D', 'F', 'G', 'H', 'J', 'K', 'L',
            'M', 'N', 'P', 'Q', 'R', 'S', 'T', 'V', 'W', 'X', 'Z']
    VOYELLE=['A','E','I','O','U','Y']

    def __init__(self):
        pass

    def Proba(lettre):  
        if lettre in ['B','C','F','G','H','P','V','Z']:
            return 0.01869158878
        elif lettre in ['A']:
            return 0.08411214953
        elif lettre in ['D','M']:
            return 0.02803738317
        elif lettre in ['E']:
            return 0.14018691588
        elif lettre in ['I']:
            return 8
        elif lettre in ['J','K','L','Q','W','X','Y']:
            return 0.00934579439 
        elif lettre in ['N','O','R','S','T','U']:
            return 6
        
    def GenereMot(self):
        lettres=[]
        n=0
        print("Voyelle ou Consonne")
        while n<8:
            a=input("tapez 'v' pour voyelle ou 'c' pour consonne")
            if a=='v':
                lettres.append(random.choice(self.VOYELLE,[]))
                n=n+1
                a=''
            elif a=='c':
                lettres.append(random.choice((self.CONSONNE))
                n=n+1
                a=''
            else:
                print("Vous n'avez pas écrit ce qui était attendu")
        return json.dumps(lettres)
    
    def MotMax(lettres):
        out=[]
        dic=open("ODS9.txt","r")
        for comb in combinations(lettres,lettres.length):
            if comb in dic.readlines:
                out.append(comb)
        return json.dumps(out)
    
