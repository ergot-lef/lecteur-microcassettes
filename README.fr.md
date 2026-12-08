# Lecteur de microcassettes

*[English version](README.md)*

Pour **écouter les microcassettes de la famille** sur iPad (ou sur un ordinateur), dans
l'ordre de la bande, **avec les sous-titres** qui défilent, et quelques réglages pour mieux
entendre les voix. Pensé pour une personne âgée : gros caractères, gros boutons.

**👉 Utiliser l'application : <https://ergot-lef.github.io/lecteur-microcassettes/>**

## Ce qu'il fait

- **Les cassettes dans l'ordre** : cassette, face, puis enregistrements dans l'ordre de la
  bande, avec le sujet, les personnes, la date, la durée et la photo de l'étiquette.
- **Sous-titres** : le texte défile pendant l'écoute, la phrase en cours est surlignée ;
  toucher une phrase pour y aller.
- **Gros boutons** : lecture, ±10 secondes, enregistrement précédent / suivant ; on enchaîne
  tout seul sur l'enregistrement suivant de la face.
- **Réglages du son, en direct** :

| Réglage | Effet |
| --- | --- |
| Volume | jusqu'à 200 % |
| Voix faibles | remonte les voix lointaines ou au téléphone (compresseur) |
| Clarté | rend les mots plus nets (relève 1,5–3,5 kHz) |
| Souffle / grave | retire le souffle de la bande et les grondements |
| Vitesse | × 0,75 à × 2, sans changer la hauteur des voix |

- **Reprend où on s'était arrêté**, marque ✓ les enregistrements écoutés.
- **Taille du texte** : A− / A+ dans le menu.
- **Fonctionne sans Internet** une fois installé.

## Les enregistrements ne sont jamais sur Internet

GitHub héberge **seulement le lecteur, vide**. Les sons et les sous-titres arrivent dans un
**paquet** (`.zip`) préparé sur l'ordinateur, puis ouvert dans l'application : ils sont
copiés **sur l'appareil uniquement** (stockage du navigateur, IndexedDB). Ne jamais mettre
le paquet dans ce dépôt : un site GitHub Pages est public, même depuis un dépôt privé. Le dépôt refuse
les fichiers audio, `.srt` et `.zip` (`.gitignore`).

## Préparer le paquet (sur l'ordinateur)

À partir d'un fonds Microcassettes (messages
exportés, sous-titres faits avec Sous-titrer) :

```bash
outils/installer.sh        # une fois
preparer-paquet            # ou le menu « Préparer le paquet iPad »
```

Crée `Paquet iPad - <nom du fonds>.zip` dans le dossier du fonds : un son par message
(la version améliorée si elle existe, sinon l'original ; `--original` pour toujours
l'original), compressé en AAC mono 56 kb/s (environ 25 Mo par heure), les sous-titres et
les photos d'étiquettes réduites. Refaire le paquet après de nouvelles annotations ne prend
que quelques secondes (les sons convertis sont gardés en cache).

## Installation sur iPad (une seule fois)

1. Mettre le paquet `.zip` à disposition de l'iPad : **Google Drive** (lien partagé, ouvert
   dans Safari ▸ Télécharger), iCloud Drive ou AirDrop. Il arrive dans l'app Fichiers.
2. Ouvrir le lien de l'application dans **Safari**, toucher **Partager**, puis
   **« Sur l'écran d'accueil »**. Utiliser **toujours cette icône** ensuite.
3. Dans l'application : **Menu ▸ Ouvrir un paquet de cassettes…**, choisir le `.zip`
   (Fichiers ▸ Téléchargements s'il vient de Google Drive). Il peut ensuite être supprimé.

> Sur iPad, l'icône de l'écran d'accueil et Safari ont chacun leur propre mémoire : ouvrir
> le paquet dans l'icône. Pour mettre à jour, rouvrir un nouveau paquet : il remplace
> l'ancien.

## Structure du paquet (`paquet.json`)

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
        "soustitres": [[0.85, 3.57, "Première phrase…"], …]
      }]
    }]
  }]
}
```

## Fichiers

| Fichier | Rôle |
| --- | --- |
| `index.html` | toute l'application |
| `sw.js`, `manifest.webmanifest`, `icons/` | installation sur l'écran d'accueil, fonctionnement hors ligne |
| `lib/jszip.min.js` | lecture du paquet `.zip` ([JSZip](https://stuk.github.io/jszip/), licence MIT) |
| `outils/preparer_paquet.py` | préparation du paquet sur l'ordinateur |
