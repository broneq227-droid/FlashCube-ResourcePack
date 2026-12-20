# FlashCube – paczka zasobów

Logo FLASHCUBE.PL jako znaki czcionki:

| Znak | Gdzie | Rozmiar |
|------|-------|---------|
| `\uE000` | nagłówek tablisty (`tab.yml`) | wysokość 45 (grafika 2×, 90 px) |
| `\uE001` | tytuł sidebara (`scoreboard.yml`) | wysokość 24 (grafika 2×, 48 px; ascent 18) |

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
