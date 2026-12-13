from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum

from . import configuration as config


# FONCTION UTILITAIRE : récupère la date et l'heure actuelles en UTC
def obtenir_heure_utc():
    return datetime.now(timezone.utc)


# ENUMERATIONS
# l'état de la machine peut prendre uniquement trois valeurs prédéfinies
class EtatMachine(str, Enum):
    MARCHE = "MARCHE"
    ARRET = "ARRET"
    PANNE = "PANNE"


class ModeFonctionnement(str, Enum):
    AUTOMATIQUE = "AUTOMATIQUE"
    MANUEL = "MANUEL"
    REGLAGE = "REGLAGE"


class MotifArret(str, Enum):
    AUCUN = "AUCUN"
    PAUSE_PLANIFIEE = "PAUSE_PLANIFIEE"
    MANQUE_MATIERE = "MANQUE_MATIERE"
    MAINTENANCE = "MAINTENANCE"
    ARRET_OPERATEUR = "ARRET_OPERATEUR"
    ARRET_URGENCE = "ARRET_URGENCE"
    PANNE_TECHNIQUE = "PANNE_TECHNIQUE"


class ResultatQualite(str, Enum):
    CONFORME = "CONFORME"
    REJETEE = "REJETEE"
    EN_ATTENTE = "EN_ATTENTE"


class MotifRejet(str, Enum):
    AUCUN = "AUCUN"
    DIMENSION = "DIMENSION"
    POIDS = "POIDS"
    ASPECT = "ASPECT"
    ASSEMBLAGE = "ASSEMBLAGE"
    AUTRE = "AUTRE"


class NiveauAlarme(str, Enum):
    AUCUN = "AUCUN"
    AVERTISSEMENT = "AVERTISSEMENT"
    ERREUR = "ERREUR"
    CRITIQUE = "CRITIQUE"


# MODELE DE DONNEES DE LA MACHINE
@dataclass
class DonneesMachine:

    # 1. IDENTIFICATION
    identifiant_site: str = config.IDENTIFIANT_SITE
    identifiant_atelier: str = config.IDENTIFIANT_ATELIER
    identifiant_ligne: str = config.IDENTIFIANT_LIGNE

    identifiant_machine: str = config.IDENTIFIANT_MACHINE
    nom_machine: str = config.NOM_MACHINE
    protocole: str = config.PROTOCOLE

    horodatage: datetime = field(default_factory=obtenir_heure_utc)

    # 2. ETAT ET FONCTIONNEMENT
    etat_machine: EtatMachine = EtatMachine.ARRET

    mode_fonctionnement: ModeFonctionnement = (
        ModeFonctionnement.AUTOMATIQUE
    )

    motif_arret: MotifArret = MotifArret.PAUSE_PLANIFIEE

    autorisation_marche: bool = True

    # 3. CAPTEURS ET MESURES PHYSIQUES
    temperature_moteur: float = 25.0

    vitesse_moteur: float = 0.0

    vibration: float = 0.0

    courant_electrique: float = 0.0

    tension_electrique: float = 400.0

    puissance_electrique: float = 0.0

    pression: float = 0.0

    # 4. PRODUCTION
    compteur_pieces_total: int = 0

    compteur_pieces_conformes: int = 0

    compteur_pieces_rejetees: int = 0

    temps_cycle_reel: float = 0.0

    cadence_reelle: float = 0.0

    objectif_production: int = config.OBJECTIF_PRODUCTION

    identifiant_lot: str = "LOT_001"

    # 5. QUALITE
    resultat_derniere_piece: ResultatQualite = (
        ResultatQualite.EN_ATTENTE
    )

    motif_rejet: MotifRejet = MotifRejet.AUCUN

    # 6. SECURITE
    arret_urgence_actif: bool = False

    porte_securite_fermee: bool = True

    circuit_securite_ok: bool = True

    # 7. ALARMES ET PANNES
    alarme_active: bool = False

    code_alarme: int = 0

    niveau_alarme: NiveauAlarme = NiveauAlarme.AUCUN

    message_alarme: str = "AUCUNE_ALARME"

    nombre_pannes: int = 0

    horodatage_derniere_panne: datetime | None = None

    # 8. MAINTENANCE
    maintenance_requise: bool = False

    maintenance_en_cours: bool = False

    heures_fonctionnement_cumulees: float = 0.0

    heures_avant_maintenance: float = (
        config.HEURES_AVANT_MAINTENANCE
    )

    horodatage_derniere_maintenance: datetime = (
        field(default_factory=obtenir_heure_utc)
    )

    # 9. PARAMETRES DE FONCTIONNEMENT
    consigne_vitesse_moteur: float = (
        config.VITESSE_CIBLE_TR_MIN
    )

    consigne_cadence: float = (
        config.CADENCE_CIBLE_PIECES_MIN
    )

    temps_cycle_ideal: float = (
        config.TEMPS_CYCLE_IDEAL_SECONDES
    )

    temperature_max_autorisee: float = (
        config.TEMPERATURE_MAX_AUTORISEE_C
    )

    vibration_max_autorisee: float = (
        config.VIBRATION_MAX_AUTORISEE_MM_S
    )

    consigne_pression: float = config.PRESSION_CIBLE_BAR

    # 10. DONNEES BRUTES POUR LE TRS
    temps_production_planifie: float = 0.0
    temps_fonctionnement: float = 0.0
