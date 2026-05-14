from dataclasses import dataclass, field
import re
import unicodedata


LIST_INFO = {
    1: {
        "title": "Lista 1",
        "short": "Erradicada, exótica ou nunca registrada",
        "notification": "Notificação imediata de caso suspeito ou diagnóstico laboratorial.",
        "tone": "critical",
    },
    2: {
        "title": "Lista 2",
        "short": "Suspeita já exige notificação imediata",
        "notification": "Notificação imediata de qualquer caso suspeito.",
        "tone": "urgent",
    },
    3: {
        "title": "Lista 3",
        "short": "Confirmado exige notificação imediata",
        "notification": "Notificação imediata de qualquer caso confirmado.",
        "tone": "alert",
    },
    4: {
        "title": "Lista 4",
        "short": "Confirmado entra em notificação mensal",
        "notification": "Notificação mensal de qualquer caso confirmado.",
        "tone": "routine",
    },
}

SPECIES_INFO = {
    "Abelhas": {"class": "species-bees", "accent": "Mel"},
    "Aves": {"class": "species-birds", "accent": "Céu"},
    "Bovinos e bubalinos": {"class": "species-cattle", "accent": "Campo"},
    "Camelídeos": {"class": "species-camelids", "accent": "Deserto"},
    "Equídeos": {"class": "species-equids", "accent": "Pista"},
    "Lagomorfos": {"class": "species-rabbits", "accent": "Toca"},
    "Múltiplas espécies": {"class": "species-multiple", "accent": "Amplo"},
    "Ovinos e caprinos": {"class": "species-small-ruminants", "accent": "Serra"},
    "Suínos": {"class": "species-swine", "accent": "Granja"},
}


@dataclass(frozen=True)
class Disease:
    id: str
    name: str
    species: str
    list_number: int
    agent_hint: str = "Adicionar agente etiológico."
    key_signs: str = "Adicionar sinais clínicos e lesões-chave."
    transmission: str = "Adicionar vias de transmissão."
    diagnosis: str = "Adicionar diagnóstico e amostras."
    prevention: str = "Adicionar prevenção, controle e conduta."
    comparison_notes: str = "Adicionar doenças semelhantes para comparação."
    media: list[dict] = field(default_factory=list)

    @property
    def list_info(self):
        return LIST_INFO[self.list_number]

    @property
    def species_info(self):
        return SPECIES_INFO[self.species]

    @property
    def study_tags(self):
        return infer_tags(self.name)


def slugify(value):
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value).strip("-").lower()
    return value


def infer_tags(name):
    low = name.lower()
    tags = []
    checks = {
        "vesicular": ["aftosa", "vesicular", "estomatite"],
        "neurológica": ["raiva", "encefal", "scrapie", "nipah", "aujeszky", "equina"],
        "respiratória": ["respirat", "pneumonia", "rinotraque", "bronquite", "gripe"],
        "reprodutiva": ["aborto", "metrite", "reprodutiva", "genital", "parvovirose"],
        "zoonose provável": ["raiva", "antraz", "brucelose", "leptospirose", "tuberculose", "salmonel", "febre q", "leishmaniose", "toxoplasmose"],
        "notificação crítica": ["peste", "febre aftosa", "influenza aviária", "mormo"],
    }
    for tag, needles in checks.items():
        if any(needle in low for needle in needles):
            tags.append(tag)
    return tags or ["revisar ficha"]


def make_diseases():
    raw = [
        (1, "Múltiplas espécies", [
            "Brucelose (Brucella melitensis)",
            "Cowdriose",
            "Doença hemorrágica epizoótica",
            "Encefalite japonesa",
            "Febre do Nilo Ocidental",
            "Febre do Vale do Rift",
            "Febre hemorrágica de Crimea-Congo",
            "Miíase (Chrysomya bezziana)",
            "Peste bovina",
            "Triquinelose",
            "Tularemia",
        ]),
        (1, "Abelhas", [
            "Infestação das abelhas melíferas pelos ácaros Tropilaelaps",
            "Infestação pelo pequeno escaravelho das colmeias (Aethina tumida)",
        ]),
        (1, "Aves", [
            "Hepatite viral do pato",
            "Influenza aviária",
            "Rinotraqueíte do peru",
        ]),
        (1, "Bovinos e bubalinos", [
            "Dermatose nodular contagiosa",
            "Pleuropneumonia contagiosa bovina",
            "Tripanosomose (transmitida por tsetsé)",
        ]),
        (1, "Camelídeos", ["Varíola do camelo"]),
        (1, "Equídeos", [
            "Arterite viral equina",
            "Durina/sífilis (Trypanossoma equiperdum)",
            "Encefalomielite equina venezuelana",
            "Metrite contagiosa equina",
            "Peste equina",
        ]),
        (1, "Lagomorfos", ["Doença hemorrágica do coelho"]),
        (1, "Ovinos e caprinos", [
            "Aborto enzoótico das ovelhas (clamidiose)",
            "Doença de Nairobi",
            "Maedi-visna",
            "Peste dos pequenos ruminantes",
            "Pleuropneumonia contagiosa caprina",
            "Varíola ovina e varíola caprina",
        ]),
        (1, "Suínos", [
            "Encefalomielite por vírus Nipah",
            "Doença vesicular suína",
            "Gastroenterite transmissível",
            "Peste suína africana",
            "Síndrome reprodutiva e respiratória suína (PRRS)",
        ]),
        (2, "Múltiplas espécies", [
            "Antraz (carbúnculo hemático)",
            "Doença de Aujeszky",
            "Estomatite vesicular",
            "Febre aftosa",
            "Língua azul",
            "Raiva",
        ]),
        (2, "Abelhas", [
            "Loque americana das abelhas melíferas",
            "Loque europeia das abelhas melíferas",
        ]),
        (2, "Aves", [
            "Doença de Newcastle",
            "Laringotraqueíte infecciosa aviária",
        ]),
        (2, "Bovinos e bubalinos", ["Encefalopatia espongiforme bovina"]),
        (2, "Equídeos", [
            "Anemia infecciosa equina",
            "Encefalomielite equina do leste",
            "Encefalomielite equina do oeste",
            "Mormo",
        ]),
        (2, "Ovinos e caprinos", ["Scrapie"]),
        (2, "Suínos", ["Peste suína clássica"]),
        (3, "Múltiplas espécies", [
            "Brucelose (Brucella suis)",
            "Febre Q",
            "Paratuberculose",
        ]),
        (3, "Aves", [
            "Clamidiose aviária",
            "Mycoplasma (M. gallisepticum; M. melleagridis; M. synoviae)",
            "Salmonella (S. enteritidis; S. gallinarum; S. pullorum; S. typhimurium)",
        ]),
        (3, "Bovinos e bubalinos", [
            "Brucelose (Brucella abortus)",
            "Teileriose",
            "Tuberculose",
        ]),
        (3, "Lagomorfos", ["Mixomatose"]),
        (3, "Ovinos e caprinos", ["Agalaxia contagiosa"]),
        (4, "Múltiplas espécies", [
            "Actinomicose",
            "Botulismo (Clostridium botulinum)",
            "Carbúnculo sintomático/manqueira (Clostridium chauvoei)",
            "Cisticercose suína",
            "Clostridioses (exceto C. chauvoei, C. botulinum, C. perfringens e C. tetani)",
            "Coccidiose",
            "Disenteria vibriônica (Campilobacter jejuni)",
            "Ectima contagioso",
            "Enterotoxemia (Clostridium perfringens)",
            "Equinococose/hidatidose",
            "Fasciolose hepática",
            "Febre catarral maligna",
            "Filariose",
            "Foot-rot/podridão dos cascos (Fusobacterium necrophorum)",
            "Leishmaniose",
            "Leptospirose",
            "Listeriose",
            "Melioidose (Burkholderia pseudomallei)",
            "Miíase por Cochliomyia hominivorax",
            "Pasteureloses (exceto P. multocida)",
            "Salmonelose intestinal",
            "Tripanosomose (T. vivax)",
            "Tétano (Clostridium tetani)",
            "Toxoplasmose",
            "Surra (Trypanossoma evansi)",
        ]),
        (4, "Abelhas", [
            "Acariose/acarapisose das abelhas melíferas",
            "Cria giz (Ascosphaera apis)",
            "Nosemose",
            "Varrose (varroa/varroase)",
        ]),
        (4, "Aves", [
            "Adenovirose",
            "Anemia infecciosa das galinhas",
            "Bronquite infecciosa aviária",
            "Coccidiose aviária",
            "Colibacilose",
            "Coriza aviária",
            "Doença de Marek",
            "Doença infecciosa da bursa/Doença de Gumboro",
            "EDS-76 (Síndrome da queda de postura)",
            "Encefalomielite aviária",
            "Epitelioma aviário/bouba/varíola aviária",
            "Espiroquetose aviária (Borrelia anserina)",
            "Leucose aviária",
            "Pasteurelose/cólera aviária",
            "Reovirose/artrite viral",
            "Reticuloendoteliose",
            "Salmoneloses (exceto S. gallinarum, S. pullorum, S. enteritidis e S. typhimurium)",
            "Tuberculose aviária",
        ]),
        (4, "Bovinos e bubalinos", [
            "Anaplasmose bovina",
            "Babesiose bovina",
            "Campilobacteriose genital bovina (Campilobacter fetus subesp. veneralis)",
            "Diarreia viral bovina",
            "Leucose enzoótica bovina",
            "Rinotraqueíte infecciosa bovina/vulvovaginite pustular infecciosa",
            "Septicemia hemorrágica (Pasteurela multocida)",
            "Varíola bovina",
            "Tricomonose",
        ]),
        (4, "Equídeos", [
            "Adenite equina/papeira/garrotilho",
            "Exantema genital equino",
            "Gripe equina",
            "Linfangite ulcerativa (Corinebacterium pseudotuberculosis)",
            "Piroplasmose equina",
            "Rinopneumonia equina",
            "Salmonelose (S. abortusequi)",
        ]),
        (4, "Ovinos e caprinos", [
            "Adenomatose pulmonar ovina",
            "Artrite-encefalite caprina",
            "Ceratoconjuntivite rickétsica",
            "Epididimite ovina (Brucella ovis)",
            "Linfadenite caseosa",
            "Salmonelose (S. abortusovis)",
            "Sarna ovina",
        ]),
        (4, "Suínos", [
            "Circovirose",
            "Erisipela suína",
            "Influenza dos suínos",
            "Parvovirose suína",
            "Pneumonia enzoótica (Mycoplasma hyopneumoniae)",
            "Rinite atrófica",
        ]),
    ]

    diseases = []
    seen = set()
    for list_number, species, names in raw:
        for name in names:
            base_id = slugify(f"{list_number}-{species}-{name}")
            disease_id = base_id
            counter = 2
            while disease_id in seen:
                disease_id = f"{base_id}-{counter}"
                counter += 1
            seen.add(disease_id)
            diseases.append(Disease(id=disease_id, name=name, species=species, list_number=list_number))
    return diseases


DISEASES = make_diseases()
DISEASE_BY_ID = {disease.id: disease for disease in DISEASES}
SPECIES = sorted({disease.species for disease in DISEASES})
