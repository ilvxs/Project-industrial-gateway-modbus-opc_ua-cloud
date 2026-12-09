import asyncio
from asyncua import Server
from . import configuration as config
from .modele_machine import DonneesMachine
from .noeuds import GestionnaireNoeudsOPCUA
from .simulateur import SimulateurMachine


# DEMARRAGE DU SERVEUR OPC UA
async def lancer_serveur():

    # 1. INITIALISATION DU SERVEUR
    serveur = Server()

    await serveur.init()

    serveur.set_endpoint(
        config.POINT_ECOUTE_SERVEUR
    )

    serveur.set_server_name(
        "Serveur OPC UA - " + config.NOM_MACHINE
    )

    # 2. ENREGISTREMENT DE L'ESPACE DE NOMS
    index_espace_noms = await serveur.register_namespace(
        config.URI_ESPACE_NOMS
    )

    # 3. CREATION DU MODELE DE LA MACHINE
    donnees_machine = DonneesMachine()

    # 4. CREATION DES NOEUDS OPC UA
    gestionnaire_noeuds = GestionnaireNoeudsOPCUA(
        serveur,
        index_espace_noms,
        donnees_machine
    )

    await gestionnaire_noeuds.creer_noeuds()

    # 5. INITIALISATION DU SIMULATEUR
    simulateur = SimulateurMachine(
        donnees_machine,
        gestionnaire_noeuds
    )

    serveur_demarre = False

    # 6. DEMARRAGE ET EXECUTION
    try:

        await serveur.start()

        serveur_demarre = True

        print("=" * 50)

        print("[SERVEUR] Serveur OPC UA demarre.")

        print(
            "[SERVEUR] Adresse :",
            config.ADRESSE_CLIENT_LOCALE
        )

        print(
            "[SERVEUR] Espace de noms :",
            config.URI_ESPACE_NOMS
        )

        print(
            "[SERVEUR] Machine :",
            donnees_machine.identifiant_machine
        )

        print("=" * 50)

        await simulateur.executer()

    finally:

        simulateur.arreter()

        if serveur_demarre:

            await serveur.stop()

            print("[SERVEUR] Serveur OPC UA arrete.")


# POINT D'ENTREE DU PROGRAMME
def main():

    try:

        asyncio.run(lancer_serveur())

    except KeyboardInterrupt:

        print("\n[SERVEUR] Arret demande par l'utilisateur.")


if __name__ == "__main__":

    main()
