"""Pelatihan model penyakit kulit eritemato-skuamosa (UCI Dermatology). Jalankan: python train.py

Dua mode dilatih: 'lengkap' (12 klinis + 22 histopatologi) dan 'klinis' (hanya fitur klinis).
Output: model_lengkap.pkl, model_klinis.pkl, metrik.json
"""
import json
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import (GridSearchCV, RepeatedStratifiedKFold, StratifiedKFold,
                                     cross_val_predict, cross_validate, train_test_split)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from fitur import KELAS, KLINIS, SEMUA

warnings.filterwarnings("ignore")
BASE_DIR = Path(__file__).parent
SEED = 42


def muat_data():
    for folder in ("data", "Data"):
        p = BASE_DIR / folder / "dermatology.csv"
        if p.exists():
            return pd.read_csv(p)
    raise FileNotFoundError("data/dermatology.csv tidak ditemukan")


def buat_pipeline(clf, skala=True):
    langkah = [("imp", SimpleImputer(strategy="median"))]      # hanya 'age' yang punya data hilang
    if skala:
        langkah.append(("sc", StandardScaler()))
    langkah.append(("clf", clf))
    return Pipeline(langkah)


def kandidat():
    return {
        "Logistic Regression": (
            buat_pipeline(LogisticRegression(max_iter=5000, class_weight="balanced")),
            {"clf__C": [0.1, 1, 10]}),
        "Random Forest": (
            buat_pipeline(RandomForestClassifier(random_state=SEED, class_weight="balanced"), skala=False),
            {"clf__n_estimators": [100, 200], "clf__max_depth": [None, 5, 10],
             "clf__min_samples_leaf": [1, 2]}),
        "SVM (RBF)": (
            buat_pipeline(SVC(probability=True, random_state=SEED, class_weight="balanced")),
            {"clf__C": [1, 10, 100], "clf__gamma": ["scale", 0.01, 0.001]}),
    }


def metrik_makro(y_benar, y_pred):
    return {"akurasi": accuracy_score(y_benar, y_pred),
            "precision": precision_score(y_benar, y_pred, average="macro"),
            "recall": recall_score(y_benar, y_pred, average="macro"),
            "f1": f1_score(y_benar, y_pred, average="macro")}


def latih_mode(X, y, kolom):
    """Latih tiga model untuk satu kumpulan fitur. Mengembalikan (model_final, ringkasan)."""
    Xm = X[kolom]
    Xtr, Xte, ytr, yte = train_test_split(Xm, y, test_size=0.2, random_state=SEED, stratify=y)
    cv5 = StratifiedKFold(5, shuffle=True, random_state=SEED)
    cv_ulang = RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=SEED)
    skor = {"akurasi": "accuracy", "precision": "precision_macro",
            "recall": "recall_macro", "f1": "f1_macro"}
    hasil, terbaik_est = {}, {}
    for nama, (pipe, grid) in kandidat().items():
        gs = GridSearchCV(pipe, grid, cv=cv5, scoring="f1_macro", n_jobs=-1).fit(Xtr, ytr)
        test = metrik_makro(yte, gs.predict(Xte))
        cv = cross_validate(gs.best_estimator_, Xm, y, cv=cv_ulang, scoring=skor, n_jobs=-1)
        hasil[nama] = {
            "param": {k.replace("clf__", ""): v for k, v in gs.best_params_.items()},
            "f1_tuning": float(gs.best_score_),
            "test": {k: float(v) for k, v in test.items()},
            "cv": {k: float(cv["test_" + k].mean()) for k in skor},
        }
        terbaik_est[nama] = gs.best_estimator_
        print(f"  {nama:20s} CV akurasi={hasil[nama]['cv']['akurasi']:.3f} F1-makro={hasil[nama]['cv']['f1']:.3f} "
              f"| uji akurasi={test['akurasi']:.3f}")
    # model terbaik: F1-makro CV tertinggi, jika seri akurasi CV
    terbaik = max(hasil, key=lambda n: (round(hasil[n]["cv"]["f1"], 4), round(hasil[n]["cv"]["akurasi"], 4)))
    # confusion matrix dari prediksi validasi silang (setiap sampel diprediksi oleh model yang tidak melihatnya)
    pred_cv = cross_val_predict(clone(terbaik_est[terbaik]), Xm, y, cv=cv5)
    cm = confusion_matrix(y, pred_cv, labels=sorted(KELAS))
    final = clone(terbaik_est[terbaik]).fit(Xm, y)           # latih ulang pada seluruh data
    ringkasan = {"fitur": kolom, "model": hasil, "terbaik": terbaik,
                 "confusion_cv": cm.tolist(), "n_uji": int(len(yte))}
    return final, ringkasan


def main():
    df = muat_data()
    X, y = df.drop(columns="class"), df["class"]
    metrik = {"n_sampel": int(len(df)),
              "sebaran_kelas": {str(k): int(v) for k, v in y.value_counts().sort_index().items()},
              "kelas": {str(k): v for k, v in KELAS.items()}, "mode": {}}
    for mode, kolom in (("lengkap", SEMUA), ("klinis", KLINIS)):
        print(f"Mode {mode} ({len(kolom)} fitur):")
        model, ringkasan = latih_mode(X, y, kolom)
        joblib.dump(model, BASE_DIR / f"model_{mode}.pkl")
        metrik["mode"][mode] = ringkasan
        print(f"  -> terbaik: {ringkasan['terbaik']}")
    with open(BASE_DIR / "metrik.json", "w") as f:
        json.dump(metrik, f, indent=2, default=str)
    print("Tersimpan: model_lengkap.pkl, model_klinis.pkl, metrik.json")


if __name__ == "__main__":
    main()
