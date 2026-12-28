# GitHub Contributions Status

Ghid pentru dezvoltare dintr-o clonă locală. Pentru instalarea standard vezi [README](../README.md). Alege o singură metodă.

În bara Omarchy, pictograma GitHub precedă contribuțiile de alaltăieri, ieri și azi. Clic stânga deschide ultimele 30 de zile, inclusiv azi. Fiecare celulă arată data sus și numărul de contribuții jos. Conturul marchează azi, iar intensitatea culorii crește cu numărul de contribuții. Butonul **Actualizează** din calendar sau clic dreapta pe indicator actualizează datele.

## Instalare locală

Rulează din rădăcina proiectului. Sunt necesare Omarchy cu Quickshell, Python 3.10+, GNU timeout și GitHub CLI autentificat pe github.com. Nu există dependențe opționale.

```sh
command -v omarchy quickshell python3 timeout gh
python3 --version
gh auth status --hostname github.com >/dev/null 2>&1 || echo 'Rulează gh auth login'
python3 doctor.py
python3 -m unittest
omarchy plugin validate .
python3 link.py install
omarchy bar put andrei.github-contributions --after omarchy.weather
```

Dacă bara nu are modulul de vreme, folosește `--section centerEnd` în loc de `--after omarchy.weather`. Instalarea creează o legătură către proiect. Păstrează directorul pe loc și verifică modificările înainte de actualizare, deoarece Omarchy execută codul din el. Verifică legătura cu `python3 link.py check`.

## Date și configurare

Implicit, la pornire și apoi la fiecare 10 minute, pluginul citește calendarul de contribuții al contului activ prin GitHub GraphQL. Folosește datele calendaristice raportate de GitHub și data locală pentru azi. Tokenul de la gh rămâne în memoria procesului. Pluginul nu scrie datele pe disc. La eroare, `!` marchează ultimele valori disponibile. Deschide calendarul pentru detalii.

```sh
omarchy bar set andrei.github-contributions autoRefresh false --json
omarchy bar get andrei.github-contributions autoRefresh
omarchy bar set andrei.github-contributions autoRefresh true --json
```

Cu actualizarea automată oprită, primul clic pe indicatorul gol cere date. Clic dreapta rămâne disponibil.

## Dezinstalare

```sh
python3 link.py check && omarchy plugin disable andrei.github-contributions && python3 link.py remove
```

Dacă verificarea eșuează, inspectează manual legătura din `$XDG_CONFIG_HOME/omarchy/plugins/` și înregistrarea `andrei.github-contributions.link.json` din `$XDG_STATE_HOME` (implicit `~/.config` și `~/.local/state`). Scriptul refuză înlocuirea unei destinații existente și păstrează sursele.
