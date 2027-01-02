from dataclasses import dataclass
from shared.constants import MESSAGE_TYPE, LETTERS, BONUS_GRID

with open("shared/latvian_words.txt", encoding="utf-8") as f:
    WORDS = {line.strip().upper() for line in f if line.strip()}

@dataclass(frozen=True)
class Word:
    """
    Vārds, kurš izveidots no burtiem, izveidota atsevišķa klase, lai varētu likt kopā un
    atmest kopijas vārdu pārbaudē
    {
        "word": vārds
        "row": rinda sākumburtam,
        "col": kolonna sākumburtam,
        "down": norāde vai vārds veidots uz leju (True) vai pa labi (False) no sākumburta,
    }
    """
    word: str
    row: int
    col: int
    down: bool


def check_move(placed_tiles, board, dictionary=WORDS):
    """
    funckija saņem sarakstu ar burtiem, katrs burts tiek glabāts vārdnīcas veidā kā 
    {
        "row": rinda, kur novietots,
        "col": kollonnas, kur novietots,
        "letter": burts (lielais, ja izmantots tukšais lauciņš, tad mazais, lai atšķirtu)  
    }, 
    pārbauda, vai novietotie burti nepārkāpj spēles noteikumus, atgriež kļūdas ziņojumu vai arī sarakstu ar vārdiem, kuri der

    Tiek veiktas 5 pārbaudes:
    1) Visiem burtiem jābūt vienā rindā (vienādas col vai row vērtības)
    2) Kopīgajā rindā/kolonnā starp galējiem burtiem nav sķirbu (nav vairāki mazi vārdi izveidoti)
    3) Neviens burts nenoklāj jau noklātu lauciņu
    4a) Ja pirmais gājiens (tukšs laukums), tad kādam lauciņam jānoklāj centra lauciņš (7,7)
    4b) Ja nav pirmais gājiens, tad kādam no lauciņiem jāpieskaras kādam jau esošam burtam
    5) Visi vārdi, kuros pieliktie burti ir iesaistīti ir atrodami vārdnīcā

    input:
        placed_tiles - novietoto burtu saraksts
        board - 2D masīvs, kurš apzīmē spēles laukumu (ar jau novietotajiem burtiem)
        dictionary - vārdnīca, kura tiek izmantota vārdu pārbaudei

    output:
        vārdnīca ar atbildes tipu atkarībā no rezultāta:
        a) saraksts ar veidotajiem vārdiem, vārdi tiek glabāti kā atsevišķa datu klase Word, lai varētu likt kopā un pārbaudīt unikalitāti
        {
            "word": vārds
            "row": rinda sākumburtam,
            "col": kolonna sākumburtam,
            "down": norāde vai vārds veidots uz leju (True) vai pa labi (False) no sākumburta,
        }
        b) ja neatbilst kādam nosacījumam, tad tiek atgriezts kļūdas ziņojums

    """
    if len(placed_tiles)<1 or len(placed_tiles)>7:
        return {"type": MESSAGE_TYPE.ERROR, "message": "Neatļauts kauliņu skaits"}

    if any(not (0 <= t["row"] < 15 and 0 <= t["col"] < 15) for t in placed_tiles):
        return {"type": MESSAGE_TYPE.ERROR, "message": "Kauliņš ārpus laukuma"}
    
    #Nosaka vai visi lauciņi ir kollonnā vai rindā + vai rindā/kollonā ir spraugas (nosacījumi 1 un 2)
    if len(placed_tiles) > 1:
        row_indexes = [t["row"] for t in placed_tiles]
        col_indexes = [t["col"] for t in placed_tiles]

        #vienā rindā
        if len(set(row_indexes)) == 1:
            r = row_indexes[0]
            for c in range(min(col_indexes), max(col_indexes) + 1):
                if c not in col_indexes and board[r][c] is None:
                    return {"type": MESSAGE_TYPE.ERROR, "message": "Starp novietotajiem kauliņiem nedrīkst būt spraugas"}
        #vienā kolonnā
        elif len(set(col_indexes)) == 1:
            c = col_indexes[0]
            for r in range(min(row_indexes), max(row_indexes) + 1):
                if r not in row_indexes and board[r][c] is None:
                    return {"type": MESSAGE_TYPE.ERROR, "message": "Starp novietotajiem kauliņiem nedrīkst būt spraugas"}
        else:
            return {"type": MESSAGE_TYPE.ERROR, "message": "Novietotie kauliņi nav vienā rindā/kolonnā"}

    #Pārbauda, vai vispār lauciņi ir uz brīviem laukiem (nosacījums 3)
    for t in placed_tiles:
        if board[t["row"]][t["col"]] is not None:
            return {"type": MESSAGE_TYPE.ERROR, "message": "Nedrīkst pārklāt jau esošus kauliņus"}

    #Pārbauda, vai laukums ir tukšs
    empty_board = all(cell is None for row in board for cell in row)

    #pārbauda, vai centrs noklāts tukša laukuma gadījumā (nosacījums 4a)
    if empty_board:
        if not any((t["row"] == 7 and t["col"] ==7) for t in placed_tiles):
            return {"type": MESSAGE_TYPE.ERROR, "message": "Jāpieskaras centram"}
    #pārbauda, vai noliktie kauliņi pieskaras citiem kauliņiem (nosacījums 4b)
    else:
        touching = False
        for t in placed_tiles:
            row, col = t["row"], t["col"]
            if (board[max(0, row-1)][col] is not None or board[min(14, row+1)][col] is not None or
                board[row][max(0, col-1)] is not None or board[row][min(14, col+1)] is not None):
                touching = True
                break
        if not touching:
            return {"type": MESSAGE_TYPE.ERROR, "message": "Jāpieskaras kādam jau esošam kauliņam"}

    return word_checker(placed_tiles, board, dictionary)
    

def word_checker(placed_tiles, board, dictionary=WORDS):
    """
    Funkcija, kura veic visu iespējamo vārdu pārbaudi un atgriež derīgo vārdu sarakstu, ja netiek izveidots neviens nederīgs vārds
    un nederīgo vārdu sarakstu, ja ir kaut viens nederīgais

    Tiek izmantota, lai veiktu nosacījuma 5 pārbaudi funkcijā check_move
    """
    #board kopija
    board = [row[:] for row in board]
    good_words = set()
    bad_words = set()
    for t in placed_tiles:
        #ieliek pivienotos burtus dēlī, lai nav jāsalīdzina, vai burts ir divās vietās
        board[t["row"]][t["col"]] = t["letter"]
    for t in placed_tiles:
        #horizontal
        first_letter_position = t["col"]
        word = t["letter"]
        i = t["col"]-1
        while i>-1:
            if board[t["row"]][i] is not None:
                first_letter_position = i
                word= board[t["row"]][i] + word
                i-=1
            else:
                i=-1
        j = t["col"]+1
        while j<15:
            if board[t["row"]][j] is not None:
                word = word + board[t["row"]][j]
                j+=1
            else:
                j=15

        if len(word)>1:
            made_word = Word(word, t["row"], first_letter_position, False)
            if word.upper() in dictionary:
                good_words.add(made_word)
            else:
                bad_words.add(made_word)

        #vertical
        first_letter_position = t["row"]
        word = t["letter"]
        i = t["row"]-1
        while i>-1:
            if board[i][t["col"]] is not None:
                first_letter_position = i
                word= board[i][t["col"]] + word
                i-=1
            else:
                i=-1
        j = t["row"]+1
        while j<15:
            if board[j][t["col"]] is not None:
                word = word + board[j][t["col"]]
                j+=1
            else:
                j=15

        if len(word)>1:
            made_word = Word(word, first_letter_position, t["col"], True)
            if word.upper() in dictionary:
                good_words.add(made_word)
            else:
                bad_words.add(made_word)

    if len(bad_words)>0:
        return {"type": MESSAGE_TYPE.INVALID_WORDS, "words": list(bad_words)}
    elif len(good_words)>0:
        return {"type": MESSAGE_TYPE.VALID_WORDS, "words": list(good_words)}
    else:
        return {"type": MESSAGE_TYPE.ERROR, "message": "Jāizveido vismaz viens vārds ar vismaz 2 burtiem"}
        
        
def score_move(words, board, scoring_dict = LETTERS, bonus_board = BONUS_GRID):
    """
    Funkcija gājiena punktu skaita aprēķināšanai

    input:
    words - saraksts ar Word objektiem - vārdiem, kuri ir pārbaudīti, ka ir korekti
    board - laukums PIRMS tam ir pielikti jaunie lauciņi
    scoring_dict - vārdnīca, kur glabājas katra burta vērtība
    bonus_board - laukuma bonusa pozīciju karte

    output:
    score - skaitliska vērtība, kopējais punktu skaits, kurš gājienā iegūts
    """
    score = 0
    for word in words:
        dr, dc = (1, 0) if word.down else (0, 1)
        multiplier = 1
        word_score = 0
        for i, ch in enumerate(word.word):
            row, col = word.row + i * dr, word.col + i * dc
            #Ja ir mazais burts, tad tas nācis no tukšā lauciņa un tas vārdnīcā saglabāts ar ? simbolu
            letter = ch if ch.isupper() else "?"
            points = scoring_dict[letter]["points"]
            if board[row][col] is None:
                bonus = bonus_board[row][col]
                if bonus == "DL":
                    points *= 2
                elif bonus == "TL":
                    points *= 3
                elif bonus == "DW":
                    multiplier *= 2
                elif bonus == "TW":
                    multiplier *= 3
            word_score += points
        score += multiplier * word_score
    return score



        

