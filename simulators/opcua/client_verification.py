
import asyncio

from asyncua import Client

from . import configuration as config


# ==========================================
# RECUPERATION D'UN NOEUD ENFANT
# ==========================================

async def obtenir_enfant(parent, index_espace_noms, nom):

    return await parent.get_child([
        f"{index_espace_noms}:{nom}"
    ])


# ==========================================
# VERIFICATION DU SERVEUR OPC UA
# ==========================================

async def verifier_serveur():

    adresse = config.ADRESSE_CLIENT_LOCALE

    print("[CLIENT] Connexion au serveur OPC UA...")

    async with Client(url=adresse) as client:

        print("[CLIENT] Connexion reussie.")

        # Recuperation de l'index de notre espace de noms

        index = await client.get_namespace_index(
            config.URI_ESPACE_NOMS
        )

        # Navigation dans l'arborescence

        noeud_site = await obtenir_enfant(
            client.nodes.objects,
            index,
            "site"
        )

        noeud_atelier = await obtenir_enfant(
            noeud_site,
            index,
            "atelier"
        )

        noeud_ligne = await obtenir_enfant(
            noeud_atelier,
            index,
            "ligne"
        )

        noeud_machine = await obtenir_enfant(
            noeud_ligne,
            index,
            config.IDENTIFIANT_MACHINE
        )

        # Recuperation des groupes

        noeud_etat = await obtenir_enfant(
            noeud_machine,
            index,
            "etat_fonctionnement"
        )

        noeud_capteurs = await obtenir_enfant(
            noeud_machine,
            index,
            "capteurs"
        )

        noeud_production = await obtenir_enfant(
            noeud_machine,
            index,
            "production"
        )

        # Recuperation des variables

        noeuds = {

            "etat_machine": await obtenir_enfant(
                noeud_etat, index, "etat_machine"
            ),

            "temperature_moteur": await obtenir_enfant(
                noeud_capteurs, index, "temperature_moteur"
            ),

            "vitesse_moteur": await obtenir_enfant(
                noeud_capteurs, index, "vitesse_moteur"
            ),

            "vibration": await obtenir_enfant(
                noeud_capteurs, index, "vibration"
            ),

            "compteur_pieces_total": await obtenir_enfant(
                noeud_production, index, "compteur_pieces_total"
            ),

            "cadence_reelle": await obtenir_enfant(
                noeud_production, index, "cadence_reelle"
            ),
        }

        print("[CLIENT] Arborescence trouvee.")

        # Lecture periodique des variables

        for numero in range(5):

            print("\n" + "=" * 45)

            print(f"LECTURE NUMERO {numero + 1}")

            print("=" * 45)

            for nom, noeud in noeuds.items():

                valeur = await noeud.read_value()

                print(f"{nom}: {valeur}")

            await asyncio.sleep(2)

    print("\n[CLIENT] Verification terminee.")


# ==========================================
# POINT D'ENTREE
# ==========================================

if __name__ == "__main__":

    try:

        asyncio.run(verifier_serveur())

    except KeyboardInterrupt:

        print("\n[CLIENT] Verification interrompue.")

    except Exception as erreur:

        print("[CLIENT] Erreur :", erreur)
