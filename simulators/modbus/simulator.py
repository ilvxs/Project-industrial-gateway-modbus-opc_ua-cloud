import random
import time
from simulators.modbus.registers import (
    REGISTER_MAP,
    REGISTER_ORDER,
    INITIAL_VALUES,
    MACHINE_STOP,
    MACHINE_RUN,
    MACHINE_FAULT,
    STOP_REASONS,
    QUALITY_RESULTS,
    REJECTION_REASONS,
    ALARM_LEVELS,
)


class IndustrialSimulator:
    def __init__(self):
        # Initialisation des variables à partir de registers.py
        self.registers = {
            name: INITIAL_VALUES[REGISTER_MAP[name]]
            for name in REGISTER_ORDER
        }
        # Paramètres de simulation
        self.interval = 2
        self.quality_rate = 0.96
        self.production_accumulator = 0.0
        self.cycle = 0
        self.maintenance_interval = 500.0
        # Autorisation initiale de fonctionnement
        self.set_value("autorisation_marche", 1)
        self.set_value("mode_fonctionnement", 0)

    def set_value(self, name, value):
        self.registers[name] = value

    def get_value(self, name):
        return self.registers[name]

    def update_identification(self):
        self.set_value(
            "horodatage",
            int(time.time() * 1000)
        )

    def update_sensors(self):
        temperature = random.uniform(60, 75)
        vibration = random.uniform(1.0, 3.5)
        speed = random.uniform(110, 130)
        self.set_value("temperature_moteur", round(temperature, 2))
        self.set_value("vibration", round(vibration, 2))
        self.set_value("vitesse_moteur", round(speed, 2))
        self.set_value(
            "courant_electrique",
            round(random.uniform(5, 12), 2)
        )
        self.set_value(
            "tension_electrique",
            round(random.uniform(220, 240), 2)
        )
        self.set_value(
            "puissance_electrique",
            round(random.uniform(1.0, 3.0), 2)
        )
        self.set_value(
            "pression",
            round(random.uniform(3.0, 6.0), 2)
        )

    def update_production(self, elapsed_time):
        consigne_cadence = self.get_value("consigne_cadence")

        cadence = random.uniform(
            consigne_cadence * 0.95,
            consigne_cadence * 1.05
        )
        self.set_value("cadence_reelle", round(cadence, 2))
        # Temps de cycle réel en secondes
        cycle_time = 3600 / cadence if cadence > 0 else 0
        self.set_value("temps_cycle_reel", round(cycle_time, 2))
        # Accumulation de la production selon le temps écoulé
        self.production_accumulator += (
            cadence * elapsed_time / 3600
        )
        produced = int(self.production_accumulator)
        self.production_accumulator -= produced
        for _ in range(produced):
            conforming = random.random() < self.quality_rate
            total = self.get_value("compteur_pieces_total") + 1
            self.set_value("compteur_pieces_total", total)
            if conforming:
                self.set_value(
                    "compteur_pieces_conformes",
                    self.get_value("compteur_pieces_conformes") + 1
                )
                self.set_value(
                    "resultat_derniere_piece",
                    QUALITY_RESULTS["CONFORME"]
                )
                self.set_value(
                    "motif_rejet",
                    REJECTION_REASONS["AUCUN"]
                )
            else:
                self.set_value(
                    "compteur_pieces_rejetees",
                    self.get_value("compteur_pieces_rejetees") + 1
                )
                self.set_value(
                    "resultat_derniere_piece",
                    QUALITY_RESULTS["REJETEE"]
                )
                reason = random.choice([
                    "DIMENSION",
                    "POIDS",
                    "ASPECT",
                    "ASSEMBLAGE",
                    "AUTRE",
                ])
                self.set_value(
                    "motif_rejet",
                    REJECTION_REASONS[reason]
                )

    def update_maintenance(self, elapsed_time):
        if self.get_value("etat_machine") == MACHINE_RUN:
            hours = elapsed_time / 3600
            total_hours = (
                self.get_value("heures_fonctionnement_cumulees")
                + hours
            )
            self.set_value(
                "heures_fonctionnement_cumulees",
                round(total_hours, 4)
            )
            remaining = max(
                0,
                self.maintenance_interval - total_hours
            )
            self.set_value(
                "heures_avant_maintenance",
                round(remaining, 2)
            )
            if remaining <= 0:
                self.set_value("maintenance_requise", 1)

    def update_temps_production(self, elapsed_time, machine_running):

        # Temps de production planifie en secondes
        elapsed_time = max(0.0, float(elapsed_time))

        temps_planifie = (
            float(self.get_value("temps_production_planifie") or 0.0)
            + elapsed_time
        )

        temps_fonctionnement = float(
            self.get_value("temps_fonctionnement") or 0.0
        )

        # Ajouter le temps de fonctionnement uniquement
        # lorsque la machine est en marche
        if machine_running:
            temps_fonctionnement += elapsed_time

        # Enregistrer uniquement les donnees brutes
        self.set_value(
            "temps_production_planifie",
            round(temps_planifie, 3)
        )

        self.set_value(
            "temps_fonctionnement",
            round(temps_fonctionnement, 3)
        )

    def update_alarms(self):
        temperature = self.get_value("temperature_moteur")
        vibration = self.get_value("vibration")
        temperature_limit = self.get_value(
            "temperature_max_autorisee"
        )
        vibration_limit = self.get_value(
            "vibration_max_autorisee"
        )
        if temperature > temperature_limit:
            self.set_alarm(
                101,
                "AVERTISSEMENT",
                "Temperature moteur elevee"
            )
        elif vibration > vibration_limit:
            self.set_alarm(
                102,
                "AVERTISSEMENT",
                "Vibration excessive"
            )
        else:
            self.clear_alarm()

    def set_alarm(self, code, level, message):
        if self.get_value("code_alarme") != code:
            self.set_value(
                "code_alarme",
                code
            )
            self.set_value(
                "horodatage_derniere_panne",
                int(time.time() * 1000)
            )
        self.set_value("alarme_active", 1)
        self.set_value("niveau_alarme", ALARM_LEVELS[level])
        self.set_value("message_alarme", message.ljust(64)[:64])

    def clear_alarm(self):
        self.set_value("alarme_active", 0)
        self.set_value("code_alarme", 0)
        self.set_value(
            "niveau_alarme",
            ALARM_LEVELS["AUCUN"]
        )
        self.set_value(
            "message_alarme",
            "AUCUNE ALARME".ljust(64)
        )

    def update_safety(self):
        emergency_stop = self.get_value("arret_urgence_actif")
        door_closed = self.get_value("porte_securite_fermee")
        circuit_ok = self.get_value("circuit_securite_ok")
        if emergency_stop:
            self.stop_machine("ARRET_URGENCE")
            return False
        if not door_closed or not circuit_ok:
            self.stop_machine("ARRET_OPERATEUR")
            return False
        self.set_value("autorisation_marche", 1)
        return True

    def stop_machine(self, reason):
        self.set_value("etat_machine", MACHINE_STOP)
        self.set_value("vitesse_moteur", 0.0)
        self.set_value("cadence_reelle", 0.0)
        self.set_value("motif_arret", STOP_REASONS[reason])
        self.set_value("autorisation_marche", 0)

    def update(self, elapsed_time=None):
        if elapsed_time is None:
            elapsed_time = self.interval

        self.cycle += 1
        self.update_identification()

        # Verification des conditions de securite
        if not self.update_safety():
            self.update_temps_production(
                elapsed_time,
                machine_running=False
            )
            return

        # Demarrage automatique
        self.set_value("etat_machine", MACHINE_RUN)
        self.set_value("motif_arret", STOP_REASONS["AUCUN"])

        # Simulation des capteurs et de la production
        self.update_sensors()
        self.update_production(elapsed_time)

        # Mise a jour des alarmes et de la maintenance
        self.update_alarms()
        self.update_maintenance(elapsed_time)

        # Mise a jour des donnees brutes de production
        self.update_temps_production(elapsed_time, machine_running=True)

    def run(self, interval=2):
        self.interval = interval
        print("Demarrage du simulateur industriel MACHINE_01")
        previous_time = time.monotonic()
        try:
            while True:
                current_time = time.monotonic()
                elapsed_time = current_time - previous_time
                previous_time = current_time
                self.update(elapsed_time)
                print("\n--- ETAT DE MACHINE_01 ---")
                for name in REGISTER_ORDER:
                    print(f"{name}: {self.get_value(name)}")
                time.sleep(interval)
        except KeyboardInterrupt:
            self.stop_machine("ARRET_OPERATEUR")
            print("\nArret du simulateur.")
