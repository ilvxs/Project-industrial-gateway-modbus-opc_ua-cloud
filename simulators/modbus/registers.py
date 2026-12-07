# 1. CODES DES ENUMERATIONS
MACHINE_STOP = 0
MACHINE_RUN = 1
MACHINE_FAULT = 2
MACHINE_STATES = {
    "ARRET": MACHINE_STOP,
    "MARCHE": MACHINE_RUN,
    "PANNE": MACHINE_FAULT,
}
OPERATING_MODES = {
    "AUTOMATIQUE": 0,
    "MANUEL": 1,
    "REGLAGE": 2,
}
STOP_REASONS = {
    "AUCUN": 0,
    "PAUSE_PLANIFIEE": 1,
    "MANQUE_MATIERE": 2,
    "MAINTENANCE": 3,
    "ARRET_OPERATEUR": 4,
    "ARRET_URGENCE": 5,
    "PANNE_TECHNIQUE": 6,
}
QUALITY_RESULTS = {
    "EN_ATTENTE": 0,
    "CONFORME": 1,
    "REJETEE": 2,
}
REJECTION_REASONS = {
    "AUCUN": 0,
    "DIMENSION": 1,
    "POIDS": 2,
    "ASPECT": 3,
    "ASSEMBLAGE": 4,
    "AUTRE": 5,
}
ALARM_LEVELS = {
    "AUCUN": 0,
    "AVERTISSEMENT": 1,
    "ERREUR": 2,
    "CRITIQUE": 3,
}
# 2. TYPES ET TAILLES DES DONNEES
TYPE_SIZES = {
    "UINT16": 1,
    "UINT32": 2,
    "INT32": 2,
    "FLOAT32": 2,
    "UINT64": 4,
    "FLOAT64": 4,
}
STRING_LENGTHS = {
    "site_id": 16,
    "atelier_id": 16,
    "ligne_id": 16,
    "machine_id": 16,
    "nom_machine": 32,
    "protocole": 16,
    "identifiant_lot": 32,
    "message_alarme": 64,
}
# 3. TABLE DES REGISTRES
REGISTER_MAP = {}
REGISTER_TYPES = {}
REGISTER_COUNTS = {}
INITIAL_VALUES = {}
REGISTER_ORDER = []
# Plages réservées aux différentes catégories.
CATEGORY_RANGES = {
    "identification": (0, 99),
    "fonctionnement": (100, 199),
    "capteurs": (200, 299),
    "production": (300, 399),
    "qualite": (400, 499),
    "securite": (500, 599),
    "alarmes": (600, 699),
    "maintenance": (700, 799),
    "consignes": (800, 899),
    "indicateurs": (900, 999),
}
def add_register(name, category, datatype, initial_value):
    start, end = CATEGORY_RANGES[category]
    if datatype == "STRING":
        length = STRING_LENGTHS[name]
        count = length // 2
        initial_value = str(initial_value).ljust(length)[:length]
    else:
        count = TYPE_SIZES[datatype]
    address = start
    while address in REGISTER_MAP.values():
        address += 1
    # Trouver une plage libre de taille suffisante.
    while address + count - 1 <= end:
        occupied = any(
            address < other_address + REGISTER_COUNTS[other_name]
            and other_address < address + count
            for other_name, other_address in REGISTER_MAP.items()
        )
        if not occupied:
            break
        address += 1
    else:
        raise ValueError(
            f"Plus assez de registres pour {name}"
        )
    REGISTER_MAP[name] = address
    REGISTER_TYPES[name] = datatype
    REGISTER_COUNTS[name] = count
    INITIAL_VALUES[address] = initial_value
    REGISTER_ORDER.append(name)
# 4. IDENTIFICATION : 0-99
add_register("site_id", "identification", "STRING", "SITE_01")
add_register("atelier_id", "identification", "STRING", "ATELIER_01")
add_register("ligne_id", "identification", "STRING", "LIGNE_01")
add_register("machine_id", "identification", "STRING", "MACHINE_01")
add_register("nom_machine", "identification", "STRING", "Machine Modbus 01")
add_register("protocole", "identification", "STRING", "MODBUS_TCP")
add_register("horodatage", "identification", "UINT64", 0)

# 5. ETAT ET FONCTIONNEMENT : 100-199
add_register("etat_machine", "fonctionnement", "UINT16", MACHINE_STOP)
add_register("mode_fonctionnement", "fonctionnement", "UINT16", 0)
add_register("motif_arret", "fonctionnement", "UINT16", 0)
add_register("autorisation_marche", "fonctionnement", "UINT16", 0)

# 6. CAPTEURS : 200-299
add_register("temperature_moteur", "capteurs", "FLOAT32", 25.0)
add_register("vitesse_moteur", "capteurs", "FLOAT32", 0.0)
add_register("vibration", "capteurs", "FLOAT32", 0.0)
add_register("courant_electrique", "capteurs", "FLOAT32", 0.0)
add_register("tension_electrique", "capteurs", "FLOAT32", 0.0)
add_register("puissance_electrique", "capteurs", "FLOAT32", 0.0)
add_register("pression", "capteurs", "FLOAT32", 0.0)

# 7. PRODUCTION : 300-399
add_register("compteur_pieces_total", "production", "UINT32", 0)
add_register("compteur_pieces_conformes", "production", "UINT32", 0)
add_register("compteur_pieces_rejetees", "production", "UINT32", 0)
add_register("temps_cycle_reel", "production", "FLOAT32", 0.0)
add_register("cadence_reelle", "production", "FLOAT32", 0.0)
add_register("objectif_production", "production", "UINT32", 0)
add_register("identifiant_lot", "production", "STRING", "LOT_001")

# 8. QUALITE : 400-499
add_register("resultat_derniere_piece", "qualite", "UINT16", 0)
add_register("motif_rejet", "qualite", "UINT16", 0)
add_register("taux_qualite", "qualite", "FLOAT32", 0.0)

# 9. SECURITE : 500-599
add_register("arret_urgence_actif", "securite", "UINT16", 0)
add_register("porte_securite_fermee", "securite", "UINT16", 1)
add_register("circuit_securite_ok", "securite", "UINT16", 1)

# 10. ALARMES ET PANNES : 600-699
add_register("alarme_active", "alarmes", "UINT16", 0)
add_register("code_alarme", "alarmes", "UINT16", 0)
add_register("niveau_alarme", "alarmes", "UINT16", 0)
add_register("message_alarme", "alarmes", "STRING", "AUCUNE ALARME")
add_register("nombre_pannes", "alarmes", "UINT32", 0)
add_register("horodatage_derniere_panne", "alarmes", "UINT64", 0)

# 11. MAINTENANCE : 700-799
add_register("maintenance_requise", "maintenance", "UINT16", 0)
add_register("maintenance_en_cours", "maintenance", "UINT16", 0)
add_register("heures_fonctionnement_cumulees", "maintenance", "FLOAT32", 0.0)
add_register("heures_avant_maintenance", "maintenance", "FLOAT32", 500.0)
add_register("horodatage_derniere_maintenance", "maintenance", "UINT64", 0)

# 12. CONSIGNES : 800-899
add_register("consigne_vitesse_moteur", "consignes", "FLOAT32", 120.0)
add_register("consigne_cadence", "consignes", "FLOAT32", 120.0)
add_register("temps_cycle_ideal", "consignes", "FLOAT32", 30.0)
add_register("temperature_max_autorisee", "consignes", "FLOAT32", 80.0)
add_register("vibration_max_autorisee", "consignes", "FLOAT32", 5.0)

# 13. INDICATEURS TRS : 900-999
add_register("temps_production_planifie", "indicateurs", "FLOAT32", 0.0)
add_register("temps_fonctionnement", "indicateurs", "FLOAT32", 0.0)
add_register("disponibilite", "indicateurs", "FLOAT32", 0.0)
add_register("performance", "indicateurs", "FLOAT32", 0.0)
add_register("qualite_trs", "indicateurs", "FLOAT32", 0.0)
add_register("trs", "indicateurs", "FLOAT32", 0.0)

# 14. COMPATIBILITE TEMPORAIRE AVEC L'ANCIEN SIMULATEUR
REGISTER_MAP["ETAT_MACHINE"] = REGISTER_MAP["etat_machine"]
REGISTER_MAP["TEMPERATURE"] = REGISTER_MAP["temperature_moteur"]
REGISTER_MAP["VITESSE"] = REGISTER_MAP["vitesse_moteur"]
REGISTER_MAP["PRODUCTION_TOTALE"] = REGISTER_MAP["compteur_pieces_total"]
REGISTER_MAP["PIECES_CONFORMES"] = REGISTER_MAP["compteur_pieces_conformes"]
REGISTER_MAP["PIECES_DEFECTUEUSES"] = REGISTER_MAP["compteur_pieces_rejetees"]
