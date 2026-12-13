from datetime import datetime
from enum import Enum

from asyncua import ua


# ORGANISATION DES VARIABLES OPC UA
CHAMPS_PAR_GROUPE = {
    # 1. IDENTIFICATION
    "identification": {
        "identifiant_site": ua.VariantType.String,
        "identifiant_atelier": ua.VariantType.String,
        "identifiant_ligne": ua.VariantType.String,
        "identifiant_machine": ua.VariantType.String,
        "nom_machine": ua.VariantType.String,
        "protocole": ua.VariantType.String,
        "horodatage": ua.VariantType.DateTime,
    },

    # 2. ETAT ET FONCTIONNEMENT
    "etat_fonctionnement": {
        "etat_machine": ua.VariantType.String,
        "mode_fonctionnement": ua.VariantType.String,
        "motif_arret": ua.VariantType.String,
        "autorisation_marche": ua.VariantType.Boolean,
    },

    # 3. CAPTEURS
    "capteurs": {
        "temperature_moteur": ua.VariantType.Double,
        "vitesse_moteur": ua.VariantType.Double,
        "vibration": ua.VariantType.Double,
        "courant_electrique": ua.VariantType.Double,
        "tension_electrique": ua.VariantType.Double,
        "puissance_electrique": ua.VariantType.Double,
        "pression": ua.VariantType.Double,
    },

    # 4. PRODUCTION
    "production": {
        "compteur_pieces_total": ua.VariantType.Int64,
        "compteur_pieces_conformes": ua.VariantType.Int64,
        "compteur_pieces_rejetees": ua.VariantType.Int64,
        "temps_cycle_reel": ua.VariantType.Double,
        "cadence_reelle": ua.VariantType.Double,
        "objectif_production": ua.VariantType.Int64,
        "identifiant_lot": ua.VariantType.String,
    },

    # 5. QUALITE
    "qualite": {
        "resultat_derniere_piece": ua.VariantType.String,
        "motif_rejet": ua.VariantType.String,
    },

    # 6. SECURITE
    "securite": {
        "arret_urgence_actif": ua.VariantType.Boolean,
        "porte_securite_fermee": ua.VariantType.Boolean,
        "circuit_securite_ok": ua.VariantType.Boolean,
    },

    # 7. ALARMES ET PANNES
    "alarmes_et_pannes": {
        "alarme_active": ua.VariantType.Boolean,
        "code_alarme": ua.VariantType.Int64,
        "niveau_alarme": ua.VariantType.String,
        "message_alarme": ua.VariantType.String,
        "nombre_pannes": ua.VariantType.Int64,
        "horodatage_derniere_panne": ua.VariantType.String,
    },

    # 8. MAINTENANCE
    "maintenance": {
        "maintenance_requise": ua.VariantType.Boolean,
        "maintenance_en_cours": ua.VariantType.Boolean,
        "heures_fonctionnement_cumulees": ua.VariantType.Double,
        "heures_avant_maintenance": ua.VariantType.Double,
        "horodatage_derniere_maintenance": ua.VariantType.DateTime,
    },

    # 9. CONSIGNES
    "consignes": {
        "consigne_vitesse_moteur": ua.VariantType.Double,
        "consigne_cadence": ua.VariantType.Double,
        "temps_cycle_ideal": ua.VariantType.Double,
        "temperature_max_autorisee": ua.VariantType.Double,
        "vibration_max_autorisee": ua.VariantType.Double,
        "consigne_pression": ua.VariantType.Double,
    },

    # 10. DONNEES BRUTES POUR LE TRS
    "indicateurs_trs": {
        "temps_production_planifie": ua.VariantType.Double,
        "temps_fonctionnement": ua.VariantType.Double,
    },
}


# GESTION DES NOEUDS OPC UA
class GestionnaireNoeudsOPCUA:

    def __init__(
        self,
        serveur,
        index_espace_noms,
        donnees_machine
    ):

        self.serveur = serveur

        self.index_espace_noms = index_espace_noms

        self.donnees_machine = donnees_machine

        self.noeuds_variables = {}

        self.types_variantes = {
            nom: type_variant
            for champs in CHAMPS_PAR_GROUPE.values()
            for nom, type_variant in champs.items()
        }

    # CONVERSION DES DONNEES
    def obtenir_valeur(self, nom_attribut):

        valeur = getattr(
            self.donnees_machine,
            nom_attribut
        )

        # Conversion des enumerations en texte
        if isinstance(valeur, Enum):
            return valeur.value

        # Gestion de la date de derniere panne
        if nom_attribut == "horodatage_derniere_panne":

            if isinstance(valeur, datetime):
                return valeur.isoformat()

            return ""

        return valeur

    # CREATION DE L'ARBORESCENCE OPC UA ET TOUTES LES VARIABLES SUR LE SERVEUR
    # Elle est exécutée une seule fois au démarrage.
    async def creer_noeuds(self):

        index = self.index_espace_noms

        # Creation de la hierarchie industrielle
        noeud_site = await self.serveur.nodes.objects.add_object(
            index,
            "site"
        )

        noeud_atelier = await noeud_site.add_object(
            index,
            "atelier"
        )

        noeud_ligne = await noeud_atelier.add_object(
            index,
            "ligne"
        )

        noeud_machine = await noeud_ligne.add_object(
            index,
            self.donnees_machine.identifiant_machine
        )

        # Creation des groupes et de leurs variables
        for nom_groupe, champs in CHAMPS_PAR_GROUPE.items():

            noeud_groupe = await noeud_machine.add_object(
                index,
                nom_groupe
            )

            for nom_attribut, type_variant in champs.items():

                valeur = self.obtenir_valeur(
                    nom_attribut
                )

                noeud_variable = await noeud_groupe.add_variable(
                    index,
                    nom_attribut,
                    ua.Variant(valeur, type_variant)
                )

                self.noeuds_variables[nom_attribut] = (
                    noeud_variable
                )

        return noeud_machine

    # MISE A JOUR DES VARIABLES OPC UA
    # Cette méthode récupère les nouvelles valeurs de DonneesMachine et les transmet aux variables OPC UA
    async def mettre_a_jour_noeuds(self):

        if not self.noeuds_variables:

            raise RuntimeError(
                "Les noeuds OPC UA doivent etre crees avant leur mise a jour."
            )

        for nom_attribut, noeud_variable in (
            self.noeuds_variables.items()
        ):

            valeur = self.obtenir_valeur(
                nom_attribut
            )

            type_variant = self.types_variantes[
                nom_attribut
            ]

            await noeud_variable.write_value(
                ua.Variant(valeur, type_variant)
            )
