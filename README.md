# lv_scrabble
Pygame implementācija spēlei "Scrabble" latviešu valodā

<img width="849" height="838" alt="image" src="https://github.com/user-attachments/assets/763ea65d-3684-48ee-8ffe-affa8714fdbe" />

Projekta aptuvenais plāns failu ziņā 

- **lv_scrabble/**
  - **shared/** (kopīgais kods)
    - `__init__.py`
    - `rules.py`: vārdu pārbaude, punktu piešķiršana, lauciņu pārbaude, lai var serveris pārbaudīt, klients uzreiz redzēt, vai serveris pieņems
    - `constants.py`: laukuma izmērs, burtu vērtības, krāsas, ziņu tipi
  - **server/**
    - `__init__.py`
    - `main.py`: uzsāk websockets, pārvirza uz atbildīgo funkciju
    - `db.py`: sqlite savienojuma izveide/iegūšana/izbeigšana, datubāzes izveidošana
    - `auth.py`: pieslēgšanās, reģistrācija
    - `lobby.py`: spēļu saraksts, spēles izveidošana, pievienošanās spēlei
    - `game.py`: gājiena veikšana, pārbaude, spēles stāvokļa apstrāde/glabāšana
  - **client/**
    - `__init__.py`
    - `main.py`: pygame init fails, atbildīgs par pārslēgšanos starp skatiem
    - `config.json`: servera adreses norādīšanai, u. c. konfigurācijas lietām, ja vajadzēs
    - `network.py`: websocket savienojuma izveidošana, sūtīšana/saņemšana
    - **screens/**
      - `login.py`: pieslēgšanās/reģistrācijas skati
      - `lobby.py`: spēļu saraksta, spēles izveidošanas skati
      - `game.py`: spēles skati
    - **sprites/**
      - `board.py`: laukuma vizuālie elementi
      - `rack.py`: kauliņu turētāja vizuālais
      - `tile.py`: burtu kauliņa vizuālais
  - `requirements.txt`: pygame, websockets, bcrypt

vārdu saraksts ņemts no https://github.com/hisbaan/wordlists/blob/main/lv