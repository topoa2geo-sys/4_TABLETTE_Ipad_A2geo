"""
Déplace la conversation « A2GEO iPad terrain application v6.0 » de l'ancien
dossier de travail (API_moduleo_mail_automatisation) vers le projet TABLETTE.

Ce qui est fait (uniquement quand on ajoute --appliquer) :
  1. sauvegarde complète dans ./_sauvegarde_deplacement/<horodatage>/
  2. déplacement de la transcription (.jsonl) et de son sous-dossier
     de ~/.claude/projects/<ancien>/ vers ~/.claude/projects/<nouveau>/
  3. mise à jour des champs "cwd" et "originCwd" de la fiche de session
     de l'application (%APPDATA%\\Claude\\claude-code-sessions\\...)
  4. vérifications (JSON valide, fichiers présents, tailles identiques)

AVANT DE LANCER :
  - FERMER complètement l'application Claude (clic droit sur l'icône de la
    zone de notification > Quitter), sinon elle réécrit sa fiche à la fermeture.
  - Lancer ce script depuis un terminal EXTÉRIEUR à Claude (PowerShell ou
    cmd ouvert depuis le menu Démarrer).

Utilisation :
  python deplacer_conversation_tablette.py                  -> simulation (ne modifie rien)
  python deplacer_conversation_tablette.py --appliquer      -> exécute le déplacement
  python deplacer_conversation_tablette.py --restaurer <dossier de sauvegarde>
                                                            -> remet tout comme avant
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime

# --- Constantes propres à cette conversation --------------------------------
SESSION_ID = "local_ac2a366e-0352-4879-bb19-353516b9fec2"
CLI_SESSION_ID = "7bbfbd01-80d8-49f1-9482-a22f1f9cc55d"

ANCIEN_CWD = r"C:\Users\Loic\Documents\Claude\Projects\API_moduleo_mail_automatisation"
NOUVEAU_CWD = r"C:\Users\Loic\Documents\Claude\Projects\Tablette_IPAD_developpement"


def nom_dossier_projet(cwd):
    """Nom du dossier de ~/.claude/projects pour un cwd (tout non alphanumérique -> '-')."""
    return re.sub(r"[^A-Za-z0-9]", "-", cwd)


HOME = os.path.expanduser("~")
PROJETS = os.path.join(HOME, ".claude", "projects")
ANCIEN_PROJET = os.path.join(PROJETS, nom_dossier_projet(ANCIEN_CWD))
NOUVEAU_PROJET = os.path.join(PROJETS, nom_dossier_projet(NOUVEAU_CWD))
SESSIONS_APP = os.path.join(os.environ.get("APPDATA", ""), "Claude", "claude-code-sessions")
DOSSIER_SAUVEGARDES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_sauvegarde_deplacement")


def trouver_fiche():
    """Cherche la fiche <SESSION_ID>.json de l'application."""
    res = glob.glob(os.path.join(SESSIONS_APP, "*", "*", SESSION_ID + ".json"))
    return res[0] if len(res) == 1 else None


def application_ouverte():
    """True si Claude.exe (l'application) tourne."""
    try:
        sortie = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq Claude.exe", "/FO", "CSV", "/NH"],
            capture_output=True, text=True, timeout=20,
        ).stdout
    except Exception:
        return False
    return "claude.exe" in sortie.lower()


def chemins():
    return {
        "jsonl_ancien": os.path.join(ANCIEN_PROJET, CLI_SESSION_ID + ".jsonl"),
        "dossier_ancien": os.path.join(ANCIEN_PROJET, CLI_SESSION_ID),
        "jsonl_nouveau": os.path.join(NOUVEAU_PROJET, CLI_SESSION_ID + ".jsonl"),
        "dossier_nouveau": os.path.join(NOUVEAU_PROJET, CLI_SESSION_ID),
    }


def remplacer_cwd(texte_json):
    """Remplace exactement les champs "cwd" et "originCwd" (texte brut, mise en forme inchangée)."""
    ancien_echappe = json.dumps(ANCIEN_CWD)      # "C:\\Users\\..." avec guillemets
    nouveau_echappe = json.dumps(NOUVEAU_CWD)
    total = 0
    for cle in ('"cwd":', '"originCwd":'):
        motif = re.compile(re.escape(cle) + r"\s*" + re.escape(ancien_echappe))
        texte_json, n = motif.subn(cle + nouveau_echappe, texte_json)
        total += n
    return texte_json, total


def appliquer(vraiment):
    p = chemins()
    fiche = trouver_fiche()
    erreurs = []
    if not fiche:
        erreurs.append("Fiche de session introuvable (ou en plusieurs exemplaires) dans " + SESSIONS_APP)
    if not os.path.isfile(p["jsonl_ancien"]):
        erreurs.append("Transcription introuvable : " + p["jsonl_ancien"])
    if os.path.exists(p["jsonl_nouveau"]) or os.path.exists(p["dossier_nouveau"]):
        erreurs.append("La destination contient déjà cette conversation : " + NOUVEAU_PROJET)
    if not os.path.isdir(NOUVEAU_PROJET):
        erreurs.append("Dossier projet de destination absent : " + NOUVEAU_PROJET)
    if application_ouverte():
        erreurs.append("L'application Claude est encore ouverte (Claude.exe). Quittez-la complètement puis relancez.")

    texte = None
    if fiche:
        with open(fiche, "r", encoding="utf-8") as f:
            texte = f.read()
        json.loads(texte)  # doit être valide avant modification
        _, n = remplacer_cwd(texte)
        if n != 2:
            erreurs.append("Nombre de champs cwd/originCwd trouvés = %d (attendu 2) ; fiche non modifiée." % n)

    print("Fiche de session :", fiche)
    print("Transcription    :", p["jsonl_ancien"])
    print("  -> vers        :", p["jsonl_nouveau"])
    print("Nouveau cwd      :", NOUVEAU_CWD)
    if erreurs:
        print("\nBLOCAGE :")
        for e in erreurs:
            print("  -", e)
        return 1
    if not vraiment:
        print("\nSIMULATION terminée : tout est prêt, rien n'a été modifié. Relancez avec --appliquer.")
        return 0

    # 1. Sauvegarde
    sauv = os.path.join(DOSSIER_SAUVEGARDES, datetime.now().strftime("%Y%m%d_%H%M%S"))
    os.makedirs(sauv)
    shutil.copy2(p["jsonl_ancien"], os.path.join(sauv, "transcription.jsonl"))
    if os.path.isdir(p["dossier_ancien"]):
        shutil.copytree(p["dossier_ancien"], os.path.join(sauv, "sous_dossier"))
    shutil.copy2(fiche, os.path.join(sauv, "fiche_session.json"))
    with open(os.path.join(sauv, "chemins.json"), "w", encoding="utf-8") as f:
        json.dump({"fiche": fiche, **p}, f, indent=2)
    print("Sauvegarde       :", sauv)

    taille = os.path.getsize(p["jsonl_ancien"])
    try:
        # 2. Déplacement
        shutil.move(p["jsonl_ancien"], p["jsonl_nouveau"])
        if os.path.isdir(p["dossier_ancien"]):
            shutil.move(p["dossier_ancien"], p["dossier_nouveau"])
        # 3. Fiche de session
        nouveau_texte, _ = remplacer_cwd(texte)
        d = json.loads(nouveau_texte)
        assert d["cwd"] == NOUVEAU_CWD and d["originCwd"] == NOUVEAU_CWD
        with open(fiche, "w", encoding="utf-8", newline="") as f:
            f.write(nouveau_texte)
        # 4. Vérifications
        assert os.path.getsize(p["jsonl_nouveau"]) == taille, "taille de la transcription différente"
        with open(fiche, "r", encoding="utf-8") as f:
            json.load(f)
    except Exception as e:
        print("\nERREUR :", e)
        print("Restauration automatique depuis la sauvegarde...")
        restaurer(sauv)
        return 2

    print("\nOK. Rouvrez l'application Claude : la conversation « A2GEO iPad terrain application v6.0 »")
    print("doit apparaître rattachée au projet Tablette_IPAD_developpement.")
    print("En cas de souci :  python %s --restaurer \"%s\"" % (os.path.basename(__file__), sauv))
    return 0


def restaurer(sauv):
    with open(os.path.join(sauv, "chemins.json"), encoding="utf-8") as f:
        c = json.load(f)
    # retire d'éventuelles copies dans la destination
    for cle in ("jsonl_nouveau", "dossier_nouveau"):
        cible = c[cle]
        if os.path.isdir(cible):
            shutil.rmtree(cible)
        elif os.path.isfile(cible):
            os.remove(cible)
    # remet la transcription et le sous-dossier à l'ancien emplacement
    shutil.copy2(os.path.join(sauv, "transcription.jsonl"), c["jsonl_ancien"])
    if os.path.isdir(os.path.join(sauv, "sous_dossier")):
        if os.path.isdir(c["dossier_ancien"]):
            shutil.rmtree(c["dossier_ancien"])
        shutil.copytree(os.path.join(sauv, "sous_dossier"), c["dossier_ancien"])
    shutil.copy2(os.path.join(sauv, "fiche_session.json"), c["fiche"])
    print("Restauration terminée depuis", sauv)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--appliquer", action="store_true", help="exécute réellement le déplacement")
    ap.add_argument("--restaurer", metavar="DOSSIER", help="restaure depuis un dossier de sauvegarde")
    a = ap.parse_args()
    if a.restaurer:
        if application_ouverte():
            print("Quittez d'abord l'application Claude.")
            sys.exit(1)
        sys.exit(restaurer(a.restaurer))
    sys.exit(appliquer(a.appliquer))
