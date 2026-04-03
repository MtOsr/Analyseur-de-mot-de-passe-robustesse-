from flask import Flask, render_template, request
import os

app = Flask(__name__)

# =========================
# CHARGEMENT MOTS FAIBLES
# =========================

def charger_mots_faibles(fichier):
    try:
        with open(fichier, "r", encoding="utf-8") as f:
            return set(ligne.strip().lower() for ligne in f)
    except:
        return set()

MOTS_FAIBLES = charger_mots_faibles("mots_faibles.txt")

SUITES = ["1234", "abcd", "qwerty", "azerty"]

# =========================
# ANALYSE
# =========================

def contient_mot_faible(mdp):
    mdp_min = mdp.lower()

    for mot in MOTS_FAIBLES:
        if mot == mdp_min:
            return True, mot
        if len(mot) >= 4 and mot in mdp_min:
            return True, mot

    return False, ""


def contient_suite(mdp):
    for suite in SUITES:
        if suite in mdp.lower():
            return True, suite
    return False, ""


def repetition_penalite(mdp):
    for c in set(mdp):
        if mdp.count(c) > len(mdp) / 2:
            return -2
    return 0


def longueur_score(mdp):
    if len(mdp) >= 14:
        return 4
    elif len(mdp) >= 10:
        return 3
    elif len(mdp) >= 8:
        return 2
    elif len(mdp) >= 5:
        return 1
    return 0


def complexite_score(mdp):
    score = 0
    if any(c.islower() for c in mdp): score += 1
    if any(c.isupper() for c in mdp): score += 1
    if any(c.isdigit() for c in mdp): score += 1
    if any(c in "!@#$%^&*()-_=+" for c in mdp): score += 1
    return score


def estimation_temps(score):
    if score <= 2: return "Instantané ⚡"
    elif score <= 4: return "Quelques secondes"
    elif score <= 6: return "Quelques heures"
    elif score <= 8: return "Plusieurs années"
    else: return "Quasi impossible 🔒"


def niveau(score):
    if score <= 2: return "Très faible ❌"
    elif score <= 4: return "Faible ⚠️"
    elif score <= 6: return "Moyen 🟡"
    elif score <= 8: return "Fort ✅"
    else: return "Très fort 🔒"


def evaluer_mdp(mdp):
    score = longueur_score(mdp) + complexite_score(mdp)
    messages = []
    conseils = []

    # mot faible
    faible, mot = contient_mot_faible(mdp)
    if faible:
        score -= 3
        messages.append(f"Mot courant détecté : {mot}")
        conseils.append("Évite les mots connus ou prénoms")

    # suite logique
    suite, s = contient_suite(mdp)
    if suite:
        score -= 2
        messages.append(f"Suite logique : {s}")
        conseils.append("Évite les suites comme 1234")

    # répétition
    rep = repetition_penalite(mdp)
    if rep < 0:
        score += rep
        messages.append("Trop de répétitions")
        conseils.append("Varie les caractères")

    score = max(0, min(score, 10))

    return score, messages, conseils

# =========================
# ROUTES WEB
# =========================

@app.route("/", methods=["GET", "POST"])
def index():
    resultat = None

    if request.method == "POST":
        mdp = request.form["password"]
        score, messages, conseils = evaluer_mdp(mdp)

        resultat = {
            "score": score,
            "niveau": niveau(score),
            "temps": estimation_temps(score),
            "messages": messages,
            "conseils": conseils
        }

    return render_template("index.html", resultat=resultat)


@app.route("/conseils")
def conseils_page():
    return render_template("conseils.html")

# =========================
# LANCEMENT
# =========================

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)