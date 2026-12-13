
import asyncio
import math
import random
import time

from datetime import datetime, timezone

from . import configuration as config

from .modele_machine import (
    EtatMachine,
    MotifArret,
    ResultatQualite,
    MotifRejet,
    NiveauAlarme,
)


# SIMULATEUR DE LA MACHINE INDUSTRIELLE
class SimulateurMachine:

    # DUREES DES SCENARIOS
    DUREE_DEMARRAGE = 3.0
    DUREE_PAUSE = 8.0
    DUREE_PANNE = 10.0
    DUREE_MAINTENANCE = 15.0

    INTERVALLE_PAUSE_MIN = 75.0
    INTERVALLE_PAUSE_MAX = 105.0

    INTERVALLE_PANNE_MIN = 180.0
    INTERVALLE_PANNE_MAX = 240.0

    PROBABILITE_REJET = 0.03

    # INITIALISATION
    def __init__(
        self,
        donnees_machine,
        gestionnaire_noeuds=None,
        graine=None
    ):

        self.donnees = donnees_machine

        self.gestionnaire_noeuds = gestionnaire_noeuds

        self.generateur = random.Random(graine)

        self._actif = False

        # Gestion des arrets temporaires
        self._type_attente = "DEMARRAGE"

        self._temps_attente = self.DUREE_DEMARRAGE

        self._temps_panne_restant = 0.0

        self._temps_maintenance_restant = 0.0

        # Temps de fonctionnement de la simulation

        self._temps_marche_total = 0.0

        self._prochaine_pause = self._nouvel_intervalle_pause()

        self._prochaine_panne = self._nouvel_intervalle_panne()

        # Gestion du cycle de production

        self._temps_cycle_courant = self._generer_temps_cycle()

        self._temps_cycle_restant = self._temps_cycle_courant

        # Horloge de simulation

        self._instant_precedent = None

    # GENERATION DES INTERVALLES
    def _nouvel_intervalle_pause(self):

        return self.generateur.uniform(
            self.INTERVALLE_PAUSE_MIN,
            self.INTERVALLE_PAUSE_MAX
        )

    def _nouvel_intervalle_panne(self):

        return self.generateur.uniform(
            self.INTERVALLE_PANNE_MIN,
            self.INTERVALLE_PANNE_MAX
        )

    def _generer_temps_cycle(self):

        temps_ideal = self.donnees.temps_cycle_ideal

        return max(
            0.5,
            self.generateur.gauss(temps_ideal, 0.12)
        )

    # BOUCLE PRINCIPALE
    # Lance une boucle asynchrone qui actualise la machine selon FREQUENCE_MAJ_SECONDES et transmet les valeurs à OPC UA
    async def executer(self):

        self._actif = True

        self._instant_precedent = time.monotonic()

        print("[SIMULATEUR] Demarrage du simulateur OPC UA.")

        try:

            while self._actif:

                debut_cycle = time.monotonic()

                delta = debut_cycle - self._instant_precedent

                self._instant_precedent = debut_cycle

                self.mettre_a_jour(delta)

                # Synchronisation avec les noeuds OPC UA

                if self.gestionnaire_noeuds is not None:

                    await self.gestionnaire_noeuds.mettre_a_jour_noeuds()

                # Respect de la frequence de mise a jour

                duree_execution = time.monotonic() - debut_cycle

                attente = max(
                    0.0,
                    config.FREQUENCE_MAJ_SECONDES - duree_execution
                )

                await asyncio.sleep(attente)

        finally:

            self._actif = False

            print("[SIMULATEUR] Arret du simulateur.")

    def arreter(self):

        self._actif = False

    # MISE A JOUR GENERALE
    # Décide ce que la machine doit faire selon son état : production, arrêt, panne, maintenance ou sécurité
    def mettre_a_jour(self, delta):

        if delta <= 0:
            return

        self.donnees.horodatage = datetime.now(timezone.utc)

        # Mise à jour des données brutes nécessaires au TRS
        self._mettre_a_jour_temps_production(delta)

        # Verification des conditions de securite
        if self.donnees.arret_urgence_actif:

            self._mettre_en_arret_securite(
                MotifArret.ARRET_URGENCE
            )

            self._mettre_a_jour_capteurs_arret(delta)

            return

        if not self.donnees.porte_securite_fermee:

            self._mettre_en_arret_securite(
                MotifArret.ARRET_OPERATEUR
            )

            self._mettre_a_jour_capteurs_arret(delta)

            return

        if not self.donnees.circuit_securite_ok:

            self._mettre_en_arret_securite(
                MotifArret.ARRET_URGENCE
            )

            self._mettre_a_jour_capteurs_arret(delta)

            return

        # Gestion de la maintenance

        if self.donnees.maintenance_en_cours:

            self._mettre_a_jour_maintenance(delta)

            self._mettre_a_jour_capteurs_arret(delta)

            return

        # Gestion d'une panne en cours

        if self.donnees.etat_machine == EtatMachine.PANNE:

            self._mettre_a_jour_panne(delta)

            self._mettre_a_jour_capteurs_arret(delta)

            return

        # Gestion d'une machine arretee

        if self.donnees.etat_machine == EtatMachine.ARRET:

            if (
                self.donnees.maintenance_requise
                or self.donnees.heures_avant_maintenance <= 0
            ):

                self._demarrer_maintenance()

            elif (
                self.donnees.autorisation_marche
                and self._type_attente in ("DEMARRAGE", "PAUSE")
            ):

                self._temps_attente -= delta

                if self._temps_attente <= 0:

                    self._mettre_en_marche()

            self._mettre_a_jour_capteurs_arret(delta)

            return

        # Arret demande par l'operateur

        if not self.donnees.autorisation_marche:

            self._mettre_en_arret_operateur()

            self._mettre_a_jour_capteurs_arret(delta)

            return

        # Fonctionnement normal
        self._mettre_a_jour_capteurs_marche(delta)

        self._mettre_a_jour_production(delta)

        self._mettre_a_jour_heures(delta)

        self._mettre_a_jour_alarme()

        # Une maintenance peut avoir ete declenchee

        if self.donnees.etat_machine != EtatMachine.MARCHE:

            return

        # Detection des anomalies

        if (
            self.donnees.temperature_moteur
            > self.donnees.temperature_max_autorisee
        ):

            self._declencher_panne(
                201,
                NiveauAlarme.CRITIQUE,
                "SURCHAUFFE_MOTEUR"
            )

        elif self._temps_marche_total >= self._prochaine_panne:

            self._declencher_panne(
                202,
                NiveauAlarme.ERREUR,
                "BLOCAGE_MECANIQUE"
            )

        elif self._temps_marche_total >= self._prochaine_pause:

            self._declencher_pause()

    def _mettre_a_jour_temps_production(self, delta: float) -> None:
        """Met à jour uniquement les temps bruts nécessaires au calcul du TRS."""

        if delta <= 0:
            return

        # Vérifier si la machine était réellement en fonctionnement
        en_marche = (
            self.donnees.etat_machine == EtatMachine.MARCHE
            and self.donnees.autorisation_marche
            and not self.donnees.arret_urgence_actif
            and self.donnees.porte_securite_fermee
            and self.donnees.circuit_securite_ok
            and not self.donnees.maintenance_en_cours
        )

        # Exclure les pauses planifiées et la maintenance
        pause_planifiee = self._type_attente == "PAUSE"

        maintenance_planifiee = (
            self._type_attente == "MAINTENANCE"
            or self.donnees.maintenance_en_cours
        )

        # Temps de production planifié
        if not pause_planifiee and not maintenance_planifiee:
            self.donnees.temps_production_planifie += delta

        # Temps de fonctionnement réel
        if en_marche:
            self.donnees.temps_fonctionnement += delta

            # Conservé pour gérer les intervalles de pause et de panne
            self._temps_marche_total += delta

    # GESTION DES ETATS
    def _mettre_en_marche(self):

        self.donnees.etat_machine = EtatMachine.MARCHE

        self.donnees.motif_arret = MotifArret.AUCUN

        self._type_attente = None

        self._temps_cycle_courant = self._generer_temps_cycle()

        self._temps_cycle_restant = self._temps_cycle_courant

        print("[SIMULATEUR] Machine en marche.")

    def _mettre_en_arret_operateur(self):

        self.donnees.etat_machine = EtatMachine.ARRET

        self.donnees.motif_arret = MotifArret.ARRET_OPERATEUR

        self._type_attente = "OPERATEUR"

        self.donnees.cadence_reelle = 0.0

        self._reinitialiser_cycle()

        print("[SIMULATEUR] Arret demande par l'operateur.")

    def _mettre_en_arret_securite(self, motif):

        self.donnees.autorisation_marche = False

        self.donnees.etat_machine = EtatMachine.ARRET

        self.donnees.motif_arret = motif

        self._type_attente = "SECURITE"

        self.donnees.cadence_reelle = 0.0

        self._reinitialiser_cycle()

        print("[SIMULATEUR] Arret de securite active.")

    def _declencher_pause(self):

        self.donnees.etat_machine = EtatMachine.ARRET

        self.donnees.motif_arret = MotifArret.PAUSE_PLANIFIEE

        self._type_attente = "PAUSE"

        self._temps_attente = self.DUREE_PAUSE

        self.donnees.cadence_reelle = 0.0

        self._reinitialiser_cycle()

        self._prochaine_pause = (
            self._temps_marche_total + self._nouvel_intervalle_pause()
        )

        print("[SIMULATEUR] Pause planifiee.")

    def _declencher_panne(self, code, niveau, message):

        self.donnees.etat_machine = EtatMachine.PANNE

        self.donnees.motif_arret = MotifArret.PANNE_TECHNIQUE

        self.donnees.alarme_active = True

        self.donnees.code_alarme = code

        self.donnees.niveau_alarme = niveau

        self.donnees.message_alarme = message

        self.donnees.nombre_pannes += 1

        self.donnees.horodatage_derniere_panne = datetime.now(
            timezone.utc
        )

        self._temps_panne_restant = self.DUREE_PANNE

        self.donnees.cadence_reelle = 0.0

        self._reinitialiser_cycle()

        self._prochaine_panne = (
            self._temps_marche_total + self._nouvel_intervalle_panne()
        )

        # Eviter une pause juste apres la panne

        self._prochaine_pause = (
            self._temps_marche_total + self._nouvel_intervalle_pause()
        )

        print("[SIMULATEUR] PANNE :", message)

    def _mettre_a_jour_panne(self, delta):

        self._temps_panne_restant -= delta

        if self._temps_panne_restant <= 0:

            self.donnees.alarme_active = False

            self.donnees.code_alarme = 0

            self.donnees.niveau_alarme = NiveauAlarme.AUCUN

            self.donnees.message_alarme = "AUCUNE_ALARME"

            self.donnees.etat_machine = EtatMachine.ARRET

            if self.donnees.autorisation_marche:

                self._type_attente = "DEMARRAGE"

                self._temps_attente = self.DUREE_DEMARRAGE

            else:

                self._type_attente = "OPERATEUR"

            print("[SIMULATEUR] Panne resolue.")

    # GESTION DE LA MAINTENANCE
    def _demarrer_maintenance(self):

        if self.donnees.maintenance_en_cours:
            return

        self.donnees.maintenance_requise = True

        self.donnees.maintenance_en_cours = True

        self.donnees.etat_machine = EtatMachine.ARRET

        self.donnees.motif_arret = MotifArret.MAINTENANCE

        self._type_attente = "MAINTENANCE"

        self._temps_maintenance_restant = self.DUREE_MAINTENANCE

        self.donnees.cadence_reelle = 0.0

        self._reinitialiser_cycle()

        print("[SIMULATEUR] Maintenance demarree.")

    def _mettre_a_jour_maintenance(self, delta):

        self._temps_maintenance_restant -= delta

        if self._temps_maintenance_restant <= 0:

            self.donnees.maintenance_en_cours = False

            self.donnees.maintenance_requise = False

            self.donnees.heures_avant_maintenance = (
                config.HEURES_AVANT_MAINTENANCE
            )

            self.donnees.horodatage_derniere_maintenance = datetime.now(
                timezone.utc
            )

            if self.donnees.autorisation_marche:

                self._type_attente = "DEMARRAGE"

                self._temps_attente = self.DUREE_DEMARRAGE

            else:

                self._type_attente = "OPERATEUR"

            print("[SIMULATEUR] Maintenance terminee.")

    def _mettre_a_jour_heures(self, delta):

        heures = delta / 3600.0

        self.donnees.heures_fonctionnement_cumulees += heures

        self.donnees.heures_avant_maintenance = max(
            0.0,
            self.donnees.heures_avant_maintenance - heures
        )

        if self.donnees.heures_avant_maintenance <= 0:

            self._demarrer_maintenance()

    # SIMULATION DES CAPTEURS
    # Produisent des mesures variables mais cohérentes avec l'état de fonctionnement
    def _approcher(self, valeur, cible, vitesse, delta):

        facteur = min(1.0, vitesse * delta)

        return valeur + (cible - valeur) * facteur

    def _mettre_a_jour_capteurs_marche(self, delta):

        d = self.donnees

        # Vitesse du moteur

        d.vitesse_moteur = self._approcher(
            d.vitesse_moteur,
            d.consigne_vitesse_moteur,
            1.8,
            delta
        ) + self.generateur.uniform(-3.0, 3.0)

        d.vitesse_moteur = max(0.0, d.vitesse_moteur)

        # Temperature du moteur

        d.temperature_moteur = self._approcher(
            d.temperature_moteur,
            70.0,
            0.04,
            delta
        ) + self.generateur.uniform(-0.15, 0.15)

        # Vibrations

        d.vibration = max(
            0.0,
            1.5 + self.generateur.gauss(0.0, 0.25)
        )

        if self.generateur.random() < 0.01:

            d.vibration += self.generateur.uniform(1.0, 2.0)

        # Courant electrique

        d.courant_electrique = max(
            0.0,
            12.0 + self.generateur.gauss(0.0, 0.4)
        )

        # Tension electrique

        d.tension_electrique = (
            400.0 + self.generateur.gauss(0.0, 1.5)
        )

        # Puissance electrique triphasee en watts

        d.puissance_electrique = (
            math.sqrt(3)
            * d.tension_electrique
            * d.courant_electrique
            * 0.85
        )

        # Pression pneumatique

        d.pression = max(
            0.0,
            config.PRESSION_CIBLE_BAR
            + self.generateur.gauss(0.0, 0.05)
        )

    def _mettre_a_jour_capteurs_arret(self, delta):

        d = self.donnees

        # Le moteur ralentit et refroidit

        d.vitesse_moteur = 0.0

        d.temperature_moteur = self._approcher(
            d.temperature_moteur,
            25.0,
            0.02,
            delta
        )

        d.vibration = max(
            0.0,
            d.vibration - 1.5 * delta
        )

        d.courant_electrique = 0.0

        d.puissance_electrique = 0.0

        d.tension_electrique = 400.0

        d.pression = config.PRESSION_CIBLE_BAR

    # SIMULATION DE LA PRODUCTION
    # Gèrent les cycles de fabrication, les compteurs de pièces et les défauts de qualité
    def _mettre_a_jour_production(self, delta):

        self._temps_cycle_restant -= delta

        while self._temps_cycle_restant <= 0:

            # Une nouvelle piece est produite

            self._produire_piece()

            # Enregistrement du dernier cycle termine

            self.donnees.temps_cycle_reel = self._temps_cycle_courant

            self.donnees.cadence_reelle = (
                60.0 / self._temps_cycle_courant
            )

            # Preparation du cycle suivant

            self._temps_cycle_courant = self._generer_temps_cycle()

            self._temps_cycle_restant += self._temps_cycle_courant

    def _produire_piece(self):

        d = self.donnees

        d.compteur_pieces_total += 1

        if self.generateur.random() < self.PROBABILITE_REJET:

            d.compteur_pieces_rejetees += 1

            d.resultat_derniere_piece = ResultatQualite.REJETEE

            d.motif_rejet = self.generateur.choice([
                MotifRejet.DIMENSION,
                MotifRejet.POIDS,
                MotifRejet.ASPECT,
                MotifRejet.ASSEMBLAGE,
            ])

        else:

            d.compteur_pieces_conformes += 1

            d.resultat_derniere_piece = ResultatQualite.CONFORME

            d.motif_rejet = MotifRejet.AUCUN

    # GESTION DES ALARMES
    def _mettre_a_jour_alarme(self):

        d = self.donnees

        # Ne pas ecraser une alarme de panne

        if d.etat_machine == EtatMachine.PANNE:
            return

        if (
            d.temperature_moteur
            >= 0.85 * d.temperature_max_autorisee
        ):

            d.alarme_active = True

            d.code_alarme = 101

            d.niveau_alarme = NiveauAlarme.AVERTISSEMENT

            d.message_alarme = "TEMPERATURE_ELEVEE"

        elif (
            d.vibration
            >= 0.80 * d.vibration_max_autorisee
        ):

            d.alarme_active = True

            d.code_alarme = 102

            d.niveau_alarme = NiveauAlarme.AVERTISSEMENT

            d.message_alarme = "VIBRATION_ELEVEE"

        elif d.niveau_alarme == NiveauAlarme.AVERTISSEMENT:

            d.alarme_active = False

            d.code_alarme = 0

            d.niveau_alarme = NiveauAlarme.AUCUN

            d.message_alarme = "AUCUNE_ALARME"

    # REINITIALISATION DU CYCLE
    def _reinitialiser_cycle(self):

        self._temps_cycle_courant = self._generer_temps_cycle()

        self._temps_cycle_restant = self._temps_cycle_courant

    # COMMANDES DE LA MACHINE
    def demander_arret(self):

        self.donnees.autorisation_marche = False

        self._mettre_en_arret_operateur()

    def demander_demarrage(self):

        d = self.donnees

        if (
            d.arret_urgence_actif
            or not d.porte_securite_fermee
            or not d.circuit_securite_ok
            or d.etat_machine == EtatMachine.PANNE
            or d.maintenance_en_cours
        ):

            print("[SIMULATEUR] Demarrage refuse : condition non satisfaite.")

            return False

        d.autorisation_marche = True

        if d.etat_machine == EtatMachine.ARRET:

            self._type_attente = "DEMARRAGE"

            self._temps_attente = self.DUREE_DEMARRAGE

        print("[SIMULATEUR] Demande de demarrage acceptee.")

        return True

    def activer_arret_urgence(self):

        self.donnees.arret_urgence_actif = True

        self._mettre_en_arret_securite(
            MotifArret.ARRET_URGENCE
        )

    def reinitialiser_arret_urgence(self):

        self.donnees.arret_urgence_actif = False

        print("[SIMULATEUR] Arret d'urgence reinitialise.")

    def ouvrir_porte_securite(self):

        self.donnees.porte_securite_fermee = False

        self._mettre_en_arret_securite(
            MotifArret.ARRET_OPERATEUR
        )

    def fermer_porte_securite(self):

        self.donnees.porte_securite_fermee = True

        print("[SIMULATEUR] Porte de securite fermee.")

    def demarrer_maintenance(self):

        if self.donnees.etat_machine == EtatMachine.PANNE:

            print("[SIMULATEUR] Maintenance impossible pendant une panne.")

            return False

        self._demarrer_maintenance()

        return True
