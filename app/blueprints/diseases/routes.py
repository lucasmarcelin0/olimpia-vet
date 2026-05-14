import random

from flask import redirect, render_template, request, session, url_for

from app.blueprints.diseases import diseases_bp
from app.blueprints.diseases.data import DISEASES, DISEASE_BY_ID, LIST_INFO, SPECIES, SPECIES_INFO


def filtered_diseases():
    species = request.args.get("species", "")
    list_number = request.args.get("list", "")
    query = request.args.get("q", "").strip().lower()

    diseases = DISEASES
    if species:
        diseases = [disease for disease in diseases if disease.species == species]
    if list_number:
        diseases = [disease for disease in diseases if disease.list_number == int(list_number)]
    if query:
        diseases = [disease for disease in diseases if query in disease.name.lower()]
    return diseases, species, list_number, query


@diseases_bp.get("/")
def index():
    diseases, selected_species, selected_list, query = filtered_diseases()
    counts_by_list = {
        number: sum(1 for disease in DISEASES if disease.list_number == number)
        for number in LIST_INFO
    }
    counts_by_species = {
        species: sum(1 for disease in DISEASES if disease.species == species)
        for species in SPECIES
    }
    return render_template(
        "diseases/index.html",
        diseases=diseases,
        species_options=SPECIES,
        list_info=LIST_INFO,
        counts_by_list=counts_by_list,
        counts_by_species=counts_by_species,
        species_info=SPECIES_INFO,
        selected_species=selected_species,
        selected_list=selected_list,
        query=query,
    )


@diseases_bp.get("/segregar")
def sort_game():
    diseases = DISEASES[:]
    random.shuffle(diseases)
    return render_template(
        "diseases/sort_game.html",
        diseases=diseases,
        list_info=LIST_INFO,
        species_options=SPECIES,
        species_info=SPECIES_INFO,
    )


@diseases_bp.get("/<disease_id>")
def detail(disease_id):
    disease = DISEASE_BY_ID[disease_id]
    related = [
        candidate
        for candidate in DISEASES
        if candidate.id != disease.id
        and (
            candidate.species == disease.species
            or candidate.list_number == disease.list_number
            or set(candidate.study_tags) & set(disease.study_tags)
        )
    ][:8]
    return render_template("diseases/detail.html", disease=disease, related=related, list_info=LIST_INFO)


@diseases_bp.route("/quiz", methods=["GET", "POST"])
def quiz():
    mode = request.values.get("mode", "list")
    result = None
    previous_disease_id = None

    if "quiz_stats" not in session:
        session["quiz_stats"] = {"answered": 0, "correct": 0}

    if request.method == "POST":
        disease = DISEASE_BY_ID[request.form["disease_id"]]
        previous_disease_id = disease.id
        answer = request.form.get("answer", "")
        correct_answer = get_correct_answer(disease, mode)
        is_correct = answer == correct_answer
        stats = session["quiz_stats"]
        stats["answered"] += 1
        stats["correct"] += int(is_correct)
        session["quiz_stats"] = stats
        result = {
            "is_correct": is_correct,
            "disease": disease,
            "answer": answer,
            "correct_answer": correct_answer,
            "correct_label": get_answer_label(correct_answer, mode),
            "mode": mode,
        }

    pool, selected_species, selected_list, query = filtered_diseases()
    if not pool:
        pool = DISEASES
    next_pool = [item for item in pool if item.id != previous_disease_id] or pool
    disease = random.choice(next_pool)
    options = make_quiz_options(disease, mode)

    return render_template(
        "diseases/quiz.html",
        disease=disease,
        options=options,
        mode=mode,
        result=result,
        stats=session["quiz_stats"],
        species_options=SPECIES,
        species_info=SPECIES_INFO,
        disease_by_id=DISEASE_BY_ID,
        list_info=LIST_INFO,
        selected_species=selected_species,
        selected_list=selected_list,
        query=query,
    )


@diseases_bp.post("/quiz/reset")
def reset_quiz():
    session["quiz_stats"] = {"answered": 0, "correct": 0}
    return redirect(url_for("diseases.quiz"))


@diseases_bp.get("/comparar")
def compare():
    clusters = {}
    for disease in DISEASES:
        for tag in disease.study_tags:
            clusters.setdefault(tag, []).append(disease)
    clusters = {
        tag: sorted(items, key=lambda item: (item.list_number, item.species, item.name))
        for tag, items in sorted(clusters.items())
        if len(items) > 1
    }
    return render_template("diseases/compare.html", clusters=clusters, list_info=LIST_INFO)


def make_quiz_options(disease, mode):
    if mode == "species":
        values = [disease.species]
        distractors = [species for species in SPECIES if species != disease.species]
        values.extend(random.sample(distractors, k=min(3, len(distractors))))
    elif mode == "disease":
        values = [disease.id]
        distractors = [item.id for item in DISEASES if item.species != disease.species]
        values.extend(random.sample(distractors, k=min(3, len(distractors))))
    else:
        values = [str(disease.list_number)]
        distractors = [str(number) for number in LIST_INFO if number != disease.list_number]
        values.extend(random.sample(distractors, k=3))
    random.shuffle(values)
    return values


def get_correct_answer(disease, mode):
    if mode == "species":
        return disease.species
    if mode == "disease":
        return disease.id
    return str(disease.list_number)


def get_answer_label(answer, mode):
    if mode == "disease":
        return DISEASE_BY_ID[answer].name
    return answer
