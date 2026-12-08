#!/usr/bin/env python3
"""Prépare le « paquet iPad » d'un fonds Microcassettes : un seul fichier .zip à ouvrir dans le
Lecteur de microcassettes (iPad ou ordinateur).

    preparer-paquet [dossier du fonds] [--original]

Contenu du .zip (rangé, pas compressé : le son l'est déjà) :
  paquet.json            cassettes, faces et messages dans l'ordre de la bande, sous-titres inclus
  audio/K03-A-001.m4a    une seule version par message, compressée (AAC mono 56 kb/s)
  photos/…jpg            photos d'étiquettes réduites à 1600 px

Par défaut, la version améliorée de chaque message (« (amélioré).flac ») est prise quand elle
existe, sinon l'original ; --original prend toujours l'original.
Les sons déjà convertis sont gardés en cache : refaire le paquet après de nouvelles
annotations ne prend que quelques secondes.
"""
import argparse
import datetime as dt
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

FONDS_DEFAUT = Path.home() / "Documents" / "Enregistrements" / "Microcassettes Ernest Pichon"
CACHE = Path.home() / ".cache" / "lecteur-microcassettes"


def sec(t):
    h, m, s = t.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def lire_srt(chemin):
    if not chemin.exists():
        return None
    cues = []
    for bloc in re.split(r"\n\s*\n", chemin.read_text(encoding="utf-8", errors="replace").strip()):
        l = bloc.strip().split("\n")
        if len(l) >= 3 and "-->" in l[1]:
            d, f = l[1].split("-->")
            cues.append([round(sec(d.strip()), 2), round(sec(f.strip()), 2), " ".join(x.strip() for x in l[2:])])
    return cues


def convertir(source, nom):
    """FLAC → AAC mono, mis en cache selon le contenu du fichier source."""
    st = source.stat()
    cle = hashlib.sha1(f"{source}|{st.st_size}|{st.st_mtime_ns}".encode()).hexdigest()[:12]
    sortie = CACHE / "audio" / f"{nom}-{cle}.m4a"
    if not sortie.exists():
        sortie.parent.mkdir(parents=True, exist_ok=True)
        tmp = sortie.with_suffix(".tmp.m4a")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(source), "-ac", "1", "-ar", "44100",
                        "-c:a", "aac", "-b:a", "56k", "-movflags", "+faststart", str(tmp)], check=True)
        tmp.replace(sortie)
    return sortie


def reduire_photo(source, nom):
    st = source.stat()
    cle = hashlib.sha1(f"{source}|{st.st_size}|{st.st_mtime_ns}".encode()).hexdigest()[:12]
    sortie = CACHE / "photos" / f"{nom}-{cle}.jpg"
    if not sortie.exists():
        sortie.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(source),
                        "-vf", "scale='min(1600,iw)':-2", "-q:v", "4", str(sortie)], check=True)
    return sortie


def main():
    ap = argparse.ArgumentParser(description="Prépare le paquet iPad du Lecteur de microcassettes.")
    ap.add_argument("fonds", nargs="?", default=str(FONDS_DEFAUT))
    ap.add_argument("--original", action="store_true", help="toujours prendre le son original")
    a = ap.parse_args()
    fonds = Path(a.fonds)
    msgs_dir = fonds / "messages"
    fonds_json = json.loads((fonds / "fonds.json").read_text(encoding="utf-8"))

    # messages exportés par Microcassettes
    messages = []
    for j in msgs_dir.glob("*.json"):
        try:
            d = json.loads(j.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if d.get("format") == "microcassettes-message":
            messages.append(d)
    if not messages:
        print("Aucun message exporté dans", msgs_dir)
        return 1

    cassettes = {}
    for c in sorted((fonds / "cassettes").glob("*/cassette.json")):
        d = json.loads(c.read_text(encoding="utf-8"))
        cassettes[d["id"]] = d

    zip_nom = fonds / f"Paquet iPad - {fonds_json.get('nom', fonds.name)}.zip"
    tmp = zip_nom.with_suffix(".tmp")
    paquet = {"format": "lecteur-microcassettes-paquet", "version": 1,
              "titre": fonds_json.get("nom", fonds.name),
              "cree_le": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "cassettes": []}
    print(f"Paquet : {len(messages)} messages")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_STORED) as z:
        par_face = {}
        for m in messages:
            s = m["source"]
            par_face.setdefault((s["cassette"], s["face"]), []).append(m)
        for cid in sorted({k[0] for k in par_face}, key=lambda c: cassettes.get(c, {}).get("numero", 0)):
            cas = cassettes.get(cid, {"id": cid, "numero": 0})
            dossier = fonds / "cassettes" / cid
            photos_cas = []
            entree_cas = {"id": cid, "numero": cas.get("numero"), "etiquette": cas.get("etiquette", ""),
                          "notes": cas.get("notes", ""), "photos": photos_cas, "faces": []}
            for face in ("A", "B"):
                liste = sorted(par_face.get((cid, face), []), key=lambda m: m["source"]["debut"])
                photos_face = []
                for p in sorted(dossier.glob("*.jpg")) + sorted(dossier.glob("*.jpeg")):
                    nom_p = p.stem.lower()
                    cible = photos_face if re.search(rf"face\s*{face.lower()}\b", nom_p) else None
                    if cible is None:
                        if face == "A" and not re.search(r"face\s*[ab]\b", nom_p):
                            cible = photos_cas  # photo de la boîte / de la cassette entière
                        else:
                            continue
                    arc = f"photos/{cid}-{re.sub(r'[^a-z0-9]+', '-', nom_p).strip('-')}.jpg"
                    if arc not in z.namelist():
                        z.write(reduire_photo(p, Path(arc).stem), arc)
                    cible.append(arc)
                if not liste:
                    photos_cas.extend(photos_face)  # face pas encore écoutée : photo montrée avec la cassette
                    continue
                entree_face = {"face": face, "photos": photos_face, "messages": []}
                print(f"  Cassette {cas.get('numero', 0):02d} face {face} : {len(liste)} messages", flush=True)
                for n, m in enumerate(liste, 1):
                    au = m.get("audio", {})
                    src = None
                    if not a.original and au.get("ameliore") and (msgs_dir / au["ameliore"]).exists():
                        src, version = msgs_dir / au["ameliore"], "améliorée"
                    elif au.get("original") and (msgs_dir / au["original"]).exists():
                        src, version = msgs_dir / au["original"], "originale"
                    if src is None:
                        print(f"    son introuvable : {m.get('nom')}")
                        continue
                    arc = f"audio/{m['id']}.m4a"
                    z.write(convertir(src, m["id"]), arc)
                    srt = msgs_dir / (Path(au.get("original") or src.name).stem + ".srt")
                    d = m.get("date") or {}
                    entree_face["messages"].append({
                        "id": m["id"], "numero": n, "nom": m.get("nom", ""),
                        "sujet": m.get("sujet") or "", "remarque": m.get("remarque") or m.get("commentaires") or "",
                        "interlocuteurs": [i.get("nom", "") for i in m.get("interlocuteurs", []) if i.get("nom")],
                        "date": d.get("texte") or "", "date_valeur": d.get("valeur"),
                        "duree": au.get("duree") or round(m["source"]["fin"] - m["source"]["debut"], 1),
                        "debut_sur_bande": m["source"]["debut"],
                        "version": version, "audio": arc, "soustitres": lire_srt(srt),
                    })
                    print(f"\r    {n}/{len(liste)}", end="", flush=True)
                print()
                entree_cas["faces"].append(entree_face)
            paquet["cassettes"].append(entree_cas)
        z.writestr("paquet.json", json.dumps(paquet, ensure_ascii=False, indent=1))
    tmp.replace(zip_nom)
    taille = zip_nom.stat().st_size / 1e6
    sans = sum(1 for c in paquet["cassettes"] for f in c["faces"] for m in f["messages"] if not m["soustitres"])
    print(f"\nPaquet prêt : {zip_nom} ({taille:.0f} Mo)"
          + (f" — {sans} message(s) sans sous-titres" if sans else ""))
    print("À mettre dans iCloud Drive, puis dans le Lecteur : « Ouvrir un paquet ».")
    return 0


if __name__ == "__main__":
    sys.exit(main())
