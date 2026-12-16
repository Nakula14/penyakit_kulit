"""Daftar fitur, nama kelas, dan teks penjelasan (dipakai train.py dan app.py)."""

KELAS = {
    1: "Psoriasis",
    2: "Dermatitis seboroik",
    3: "Lichen planus",
    4: "Pityriasis rosea",
    5: "Dermatitis kronis",
    6: "Pityriasis rubra pilaris",
}

INFO_PENYAKIT = {
    1: "Penyakit kulit kronis (autoimun) dengan bercak merah menebal berlapis sisik keperakan, sering di siku, lutut, dan kulit kepala.",
    2: "Peradangan kulit di area berminyak seperti kulit kepala, wajah, dan lipatan hidung, dengan sisik berminyak dan kemerahan.",
    3: "Peradangan dengan benjolan datar keunguan bersudut (papul poligonal) yang gatal. Dapat mengenai mukosa mulut.",
    4: "Ruam bersisik tipis berbentuk oval, biasanya diawali satu bercak besar (herald patch), dan umumnya membaik sendiri dalam beberapa minggu.",
    5: "Peradangan kulit jangka panjang yang gatal dan kambuhan. Kulit dapat menebal dan bersisik akibat sering digaruk.",
    6: "Penyakit kulit langka dengan sisik kemerahan-oranye dan benjolan kecil di sekitar folikel rambut.",
}

# 11 fitur klinis (dinilai 0-3, kecuali riwayat keluarga 0/1) + usia
KLINIS = [
    "erythema", "scaling", "definite_borders", "itching", "koebner_phenomenon",
    "polygonal_papules", "follicular_papules", "oral_mucosal_involvement",
    "knee_and_elbow_involvement", "scalp_involvement", "family_history", "age",
]

# 22 fitur histopatologi (dinilai 0-3 dari pemeriksaan mikroskop sampel kulit)
HISTO = [
    "melanin_incontinence", "eosinophils_in_the_infiltrate", "pnl_infiltrate",
    "fibrosis_of_the_papillary_dermis", "exocytosis", "acanthosis", "hyperkeratosis",
    "parakeratosis", "clubbing_of_the_rete_ridges", "elongation_of_the_rete_ridges",
    "thinning_of_the_suprapapillary_epidermis", "spongiform_pustule", "munro_microabcess",
    "focal_hypergranulosis", "disappearance_of_the_granular_layer",
    "vacuolisation_and_damage_of_basal_layer", "spongiosis", "saw-tooth_appearance_of_retes",
    "follicular_horn_plug", "perifollicular_parakeratosis",
    "inflammatory_monoluclear_inflitrate", "band-like_infiltrate",
]

SEMUA = KLINIS + HISTO

LABEL = {
    "erythema": "Eritema (kemerahan)",
    "scaling": "Sisik (scaling)",
    "definite_borders": "Batas lesi tegas",
    "itching": "Gatal",
    "koebner_phenomenon": "Fenomena Koebner",
    "polygonal_papules": "Papul poligonal",
    "follicular_papules": "Papul folikular",
    "oral_mucosal_involvement": "Keterlibatan mukosa mulut",
    "knee_and_elbow_involvement": "Keterlibatan lutut dan siku",
    "scalp_involvement": "Keterlibatan kulit kepala",
    "family_history": "Riwayat keluarga",
    "age": "Usia (tahun)",
    "melanin_incontinence": "Inkontinensia melanin",
    "eosinophils_in_the_infiltrate": "Eosinofil pada infiltrat",
    "pnl_infiltrate": "Infiltrat PNL (neutrofil)",
    "fibrosis_of_the_papillary_dermis": "Fibrosis dermis papilar",
    "exocytosis": "Eksositosis",
    "acanthosis": "Akantosis",
    "hyperkeratosis": "Hiperkeratosis",
    "parakeratosis": "Parakeratosis",
    "clubbing_of_the_rete_ridges": "Clubbing rete ridges",
    "elongation_of_the_rete_ridges": "Pemanjangan rete ridges",
    "thinning_of_the_suprapapillary_epidermis": "Penipisan epidermis suprapapiler",
    "spongiform_pustule": "Pustula spongiform",
    "munro_microabcess": "Mikroabses Munro",
    "focal_hypergranulosis": "Hipergranulosis fokal",
    "disappearance_of_the_granular_layer": "Hilangnya lapisan granular",
    "vacuolisation_and_damage_of_basal_layer": "Vakuolisasi dan kerusakan lapisan basal",
    "spongiosis": "Spongiosis",
    "saw-tooth_appearance_of_retes": "Gambaran gigi gergaji pada rete",
    "follicular_horn_plug": "Sumbat tanduk folikular",
    "perifollicular_parakeratosis": "Parakeratosis perifolikular",
    "inflammatory_monoluclear_inflitrate": "Infiltrat mononuklear inflamasi",
    "band-like_infiltrate": "Infiltrat berbentuk pita",
}

DESK = {
    "erythema": "Tingkat kemerahan pada kulit yang terkena.",
    "scaling": "Banyaknya sisik pada permukaan lesi.",
    "definite_borders": "Seberapa tegas batas antara lesi dan kulit sehat.",
    "itching": "Tingkat rasa gatal.",
    "koebner_phenomenon": "Lesi baru muncul pada bekas luka atau goresan.",
    "polygonal_papules": "Benjolan datar bersudut (poligonal).",
    "follicular_papules": "Benjolan kecil di sekitar folikel rambut.",
    "oral_mucosal_involvement": "Lesi pada selaput lendir mulut.",
    "knee_and_elbow_involvement": "Lesi pada lutut dan siku.",
    "scalp_involvement": "Lesi pada kulit kepala.",
    "family_history": "Apakah ada anggota keluarga dengan penyakit kulit sejenis.",
    "age": "Usia pasien.",
}
for _k in HISTO:
    DESK[_k] = "Temuan mikroskopis pada sampel kulit (biopsi), dinilai oleh dokter patologi."

SKALA = {0: "0 · tidak ada", 1: "1 · ringan", 2: "2 · sedang", 3: "3 · berat"}
