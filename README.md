# FlashCube – paczka zasobów

Logo FLASHCUBE.PL jako znaki czcionki:

| Znaki | Gdzie | Rozmiar |
|------|-------|---------|
| `\uE000\uE00F\uE002\uE00F\uE003` | nagłówek tablisty (`tab.yml`) | wysokość 45 (grafika 2×, 3 kawałki po 174 px) |
| `\uE001\uE00F\uE004` | tytuł sidebara (`scoreboard.yml`) | wysokość 24 (grafika 2×, 2 kawałki po 138 px; ascent 18) |

`\uE00F` = spacja -1 (skleja kawałki). Jeden znak nie może mieć więcej niż 256 px szerokości – szersze glify
nie mieszczą się na teksturze czcionki i gra pokazuje kwadrat zamiast logo.

## Ikony patronów
`\uE020`–`\uE029` = zwykłe tekstury przedmiotów z Minecrafta (wysokość 8) w kolejności: Afrodyta (tulipan), Ares (żelazny miecz),
Hefajstos (kilof), Artemida (łuk), Hades (róża withera), Zeus (gwiazda Netheru), Tanatos (totem), Kratos (netherytowy miecz),
Cyklop (oko Endu), Tyche (królicza łapka). Glif bez koloru (`&f`), inaczej gra przyciemnia teksturę.

## Klucze skrzynek i luckyblock
`tripwire_hook` CMD 3001 epicbox, 3002 starbox, 3003 flashbox, 3004 kostiumy, 3005 afk (`tools/keys.py`).
Luckyblock = gąbka z własną teksturą (`minecraft:block/sponge`).

## Przedmioty (eventówki, kamienie)
Tabela `items.json`: nazwa tekstury -> przedmiot i CustomModelData z configów pluginu.
`./build.sh` generuje z niej modele dla wszystkich wersji gry (1.21.4+ `items/`, starsze `overrides`, ≤1.20.4 stare nazwy przedmiotów).
Tekstury: `pack/assets/flashcube/textures/item/<nazwa>.png`. Nieprzypisane tekstury czekają w `do-przypisania/`.

## Dźwięki
`flashcube:bigwin` – dźwięk BIG WIN ze skrzynek (`pack/assets/flashcube/sounds/bigwin.ogg`).

## Zmiana paczki
1. Edytuj pliki w `pack/`.
2. `./build.sh` – tworzy `FlashCubePack.zip` i wypisuje SHA-1.
3. Commit + push, potem na serwerze w `server.properties` ustaw nowy adres (z hashem commita) i nowe `resource-pack-sha1`.

## server.properties
```
resource-pack=https://raw.githubusercontent.com/broneq227-droid/FlashCube-ResourcePack/<hash commita>/FlashCubePack.zip
resource-pack-sha1=<SHA-1 z build.sh>
require-resource-pack=true
```

Adres z hashem commita, nie `main`: GitHub przez kilka minut po pushu podaje stary plik spod `main`, wtedy SHA-1 się nie zgadza i gracze nie mogą wejść.
