# IDENTIFICATION DE LA MACHINE
IDENTIFIANT_SITE = "SITE_01"
IDENTIFIANT_ATELIER = "ATELIER_01"
IDENTIFIANT_LIGNE = "LIGNE_01"

IDENTIFIANT_MACHINE = "MACHINE_02"
NOM_MACHINE = "Machine_OPC_UA_02"
PROTOCOLE = "OPC_UA"

# CONFIGURATION DU SERVEUR OPC UA
URI_ESPACE_NOMS = "urn:ensah:industrie:opcua"

POINT_ECOUTE_SERVEUR = "opc.tcp://0.0.0.0:4840/ensah/opcua/"

# pour que le client communique avec un serveur qui fonctionne sur la même machine.
ADRESSE_CLIENT_LOCALE = "opc.tcp://127.0.0.1:4840/ensah/opcua/"

# PARAMETRES DE SIMULATION
# à quelle fréquence les données de la machine seront actualisées
FREQUENCE_MAJ_SECONDES = 1.0

# le temps théorique nécessaire pour produire une pièce
TEMPS_CYCLE_IDEAL_SECONDES = 4.5

# représente la vitesse de rotation souhaitée du moteur
VITESSE_CIBLE_TR_MIN = 1500.0

CADENCE_CIBLE_PIECES_MIN = (
    60.0 / TEMPS_CYCLE_IDEAL_SECONDES
)    # cadence cible (pieces/min)

# LIMITES DE FONCTIONNEMENT
TEMPERATURE_MAX_AUTORISEE_C = 85.0    # détecter une surchauffe

VIBRATION_MAX_AUTORISEE_MM_S = 5.0    # détecter des vibrations anormales

PRESSION_CIBLE_BAR = 5.2    # définir la pression souhaitée

# PRODUCTION ET MAINTENANCE
OBJECTIF_PRODUCTION = 2000    # objectif de production (pièces)

# intervalle de fonctionnement prévu avant la prochaine maintenance (heures)
HEURES_AVANT_MAINTENANCE = 100.0
