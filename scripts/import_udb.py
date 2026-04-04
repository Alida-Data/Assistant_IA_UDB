# -*- coding: utf-8 -*-
import sys
import os
import psycopg2
import requests
import json

# Force l'encodage pour éviter les erreurs d'affichage sur Windows
os.environ["PYTHONIOENCODING"] = "utf-8"

# --- CONFIGURATION (Port 5433 et identifiants Airflow) ---
DB_CONFIG = {
    "host": "127.0.0.1",
    "database": "airflow",
    "user": "airflow",
    "password": "airflow",
    "port": 5433
}

OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "all-minilm"

# --- DONNÉES À IMPORTER ---
data_to_import = [
    "Les Unites de Formation et de Recherche (U.F.R) de l'UDB sont : Genie Juridique, Genie Gestion Economique, Sciences et Technologies, et Langues et Affaires.",
    "L'UDB adopte le format LMD (CAMES). Diplomes : Licence, Master (specialisation 5eme annee), et Doctorat (3 ans d'etudes).",
    "Enseignements a l'UDB : Cours, TD, TP, projets, stages et ateliers. Ils sont regroupes en Unites d'Enseignement (UE) composees d'ECUE.",
    "Corps professoral de l'UDB : Professeurs titulaires, maitres de conference, docteurs, ingenieurs et professionnels inscrits sur liste d'aptitude.",
    "Admission Licence 1 et 2 : Baccalaureat exige (Bac scientifique pour l'UFR Sciences et Technologies).",
    "Admission Master 2 et Doctorat : Possible pour les etudiants ayant valide la Maitrise ou le Master, ou sur equivalence validee par jury scientifique.",
    "Tarifs Licence (1, 2 et 3) : Inscription 40 000 F CFA, Scolarite 40 000 F CFA/mois pendant 9 mois.",
    "Tarifs Master I : Inscription 40 000 F CFA, Scolarite 50 000 F CFA/mois pendant 9 mois.",
    "Tarifs Master II : Inscription 100 000 F CFA, Scolarite 50 000 F CFA/mois pendant 9 mois.",
    "Contact UDB Dakar : 12, Avenue Bourguiba, BP:15744 DAKAR-FANN. Tel: +221 33 825 36 11, Email: info@udb-sn.com."
]

def get_embedding(text):
    """Génère le vecteur via Ollama"""
    try:
        payload = {"model": MODEL_NAME, "prompt": text}
        response = requests.post(OLLAMA_URL, json=payload)
        response.encoding = 'utf-8' 
        return response.json()["embedding"]
    except Exception as e:
        print(f" Erreur Ollama : {repr(e)}")
        return None

def load_data():
    conn = None
    try:
        # Connexion avec les bons paramètres
        conn = psycopg2.connect(**DB_CONFIG)
        conn.set_client_encoding('UTF8')
        cur = conn.cursor()
        
        print("--- Connexion réussie ! Début de l'ingestion ---")

        for i, text in enumerate(data_to_import):
            embedding = get_embedding(text)
            if embedding:
                query = "INSERT INTO udb_embeddings (content, embedding, source) VALUES (%s, %s, %s)"
                cur.execute(query, (text, embedding, "Site Officiel UDB"))
                print(f" Bloc {i+1}/{len(data_to_import)} inséré")
        
        conn.commit()
        print("\nBravo Alida ! Base de données mise à jour avec succès.")

    except Exception as e:
        print(f"\n Erreur SQL : {repr(e)}")
    finally:
        if conn:
            cur.close()
            conn.close()

if __name__ == "__main__":
    load_data()