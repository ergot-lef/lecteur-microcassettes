# Microcassette player

*[Version française](README.fr.md)*

To **listen to the family's microcassettes** on iPad (or a computer), in tape order,
**with subtitles** scrolling along, and a few controls to hear voices better. Designed for
an elderly person: large text, large buttons. The interface is in French.

**👉 Use the app: <https://ergot-lef.github.io/lecteur-microcassettes/>**

## What it does

- **Cassettes in order**: cassette, side, then recordings in tape order, with subject,
  people, date, length and a photo of the label.
- **Subtitles**: the text scrolls while listening, the current sentence is highlighted; tap
  a sentence to jump to it.
- **Large buttons**: play, ±10 seconds, previous / next recording; plays on to the next
  recording of the side automatically.
- **Live sound controls**:

| Control | Effect |
| --- | --- |
| Volume | up to 200 % |
| Voix faibles (weak voices) | raises distant or telephone voices (compressor) |
| Clarté (clarity) | makes words crisper (lifts 1.5–3.5 kHz) |
| Souffle / grave (hiss / rumble) | removes tape hiss and low rumble |
| Vitesse (speed) | × 0.75 to × 2, without changing voice pitch |

- **Resumes where you stopped**, ticks ✓ recordings already heard.
- **Text size**: A− / A+ in the menu.
- **Works offline** once installed.

## Recordings are never on the Internet

GitHub hosts **only the empty player**. Sounds and subtitles come in a **package** (`.zip`)
prepared on the computer and opened in the app: they are copied **to the device only**
(browser storage, IndexedDB). Never put the package in this repository: a GitHub Pages site is
public, even from a private repository. The repository refuses audio, `.srt` and `.zip` files
(`.gitignore`).

## Preparing the package (on the computer)

From a Microcassettes collection (exported
messages, subtitles made with Sous-titrer):

```bash
outils/installer.sh        # once
preparer-paquet            # or the "Préparer le paquet iPad" menu entry
```

Creates `Paquet iPad - <collection name>.zip` in the collection folder: one sound per
message (the enhanced version if there is one, otherwise the original; `--original` to always
use the original), compressed to AAC mono 56 kb/s (about 25 MB per hour), the subtitles and
reduced label photos. Rebuilding the package after new annotations takes seconds (converted
sounds are cached).

## Installing on iPad (once)

1. Make the `.zip` package available to the iPad: **Google Drive** (shared link, opened in
   Safari ▸ Download), iCloud Drive or AirDrop. It lands in the Files app.
2. Open the app link in **Safari**, tap **Share**, then **"Add to Home Screen"**. Always use
   that icon afterwards.
3. In the app: **Menu ▸ Ouvrir un paquet de cassettes…** (open a package), pick the `.zip`
   (Files ▸ Downloads if it came from Google Drive). It can be deleted afterwards.

> On iPad, the Home Screen icon and Safari each have their own storage: open the package in
> the icon. To update, open a new package: it replaces the old one.

## Package structure (`paquet.json`)

```json
{
  "format": "lecteur-microcassettes-paquet",
  "version": 1,
  "titre": "Microcassettes …",
  "cassettes": [{
    "id": "K03", "numero": 3, "etiquette": "…", "photos": ["photos/…jpg"],
    "faces": [{
      "face": "A", "photos": ["photos/…jpg"],
      "messages": [{
        "id": "K03-A-001", "numero": 1, "sujet": "…", "interlocuteurs": ["…"],
        "date": "25/01/1991", "remarque": "…", "duree": 52.1, "version": "améliorée",
        "audio": "audio/K03-A-001.m4a",
        "soustitres": [[0.85, 3.57, "First sentence…"], …]
      }]
    }]
  }]
}
```

## Files

| File | Purpose |
| --- | --- |
| `index.html` | the whole app |
| `sw.js`, `manifest.webmanifest`, `icons/` | Home Screen install, offline use |
| `lib/jszip.min.js` | reading the `.zip` package ([JSZip](https://stuk.github.io/jszip/), MIT licence) |
| `outils/preparer_paquet.py` | package preparation on the computer |
