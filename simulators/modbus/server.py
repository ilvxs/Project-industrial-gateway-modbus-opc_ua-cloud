import asyncio
from pymodbus.simulator import DataType, SimData, SimDevice
from pymodbus.server import StartAsyncTcpServer
from simulators.modbus.registers import (
    REGISTER_MAP,
    REGISTER_TYPES,
    REGISTER_COUNTS,
    REGISTER_ORDER,
)
from simulators.modbus.simulator import IndustrialSimulator

# Configuration du serveur Modbus TCP
HOST = "0.0.0.0"
PORT = 5020
DEVICE_ID = 1
INTERVAL = 2
MAX_REGISTER_ADDRESS = 999

# Creation du simulateur industriel
simulator = IndustrialSimulator()
def create_holding_data():
    holding_data = []
    # Trier les variables selon leurs adresses
    variables = sorted(
        REGISTER_ORDER,
        key=lambda name: REGISTER_MAP[name]
    )
    current_address = 0
    for name in variables:
        address = REGISTER_MAP[name]
        count = REGISTER_COUNTS[name]
        # Remplir les adresses inutilisees
        if address > current_address:
            gap = address - current_address
            holding_data.append(
                SimData(
                    address=current_address,
                    count=gap,
                    values=0,
                    datatype=DataType.REGISTERS,
                    readonly=True
                )
            )

        # Creer le registre avec son type reel
        holding_data.append(
            SimData(
                address=address,
                values=simulator.get_value(name),
                datatype=DataType[REGISTER_TYPES[name]],
                string_encoding="ascii",
                readonly=True
            )
        )
        current_address = address + count
    # Completer jusqu'a l'adresse 999
    if current_address <= MAX_REGISTER_ADDRESS:
        remaining = MAX_REGISTER_ADDRESS + 1 - current_address
        holding_data.append(
            SimData(
                address=current_address,
                count=remaining,
                values=0,
                datatype=DataType.REGISTERS,
                readonly=True
            )
        )
    return holding_data

async def sync_registers(
    function_code,
    start_address,
    address,
    count,
    current_registers,
    set_values
):
    # Actualisation uniquement lors d'une lecture
    if set_values is None:
        for name in REGISTER_ORDER:
            register_address = REGISTER_MAP[name]
            data = SimData(
                address=register_address,
                values=simulator.get_value(name),
                datatype=DataType[REGISTER_TYPES[name]],
                string_encoding="ascii"
            )
            # Convertir la valeur en registres de 16 bits
            encoded_values = data.build_registers(
                block_bits=False
            )
            # Copier les valeurs dans les registres demandes
            for offset, value in enumerate(encoded_values):
                index = register_address + offset - start_address
                if 0 <= index < len(current_registers):
                    current_registers[index] = value
    return None

def create_device():
    # Blocs neutres pour les zones non utilisees
    coils = [
        SimData(
            address=0,
            values=False,
            datatype=DataType.BITS,
            readonly=True
        )
    ]
    discrete_inputs = [
        SimData(
            address=0,
            values=False,
            datatype=DataType.BITS,
            readonly=True
        )
    ]
    input_registers = [
        SimData(
            address=0,
            datatype=DataType.INVALID,
            readonly=True
        )
    ]
    return SimDevice(
        id=DEVICE_ID,
        simdata=(
            coils,
            discrete_inputs,
            create_holding_data(),
            input_registers
        ),
        action=sync_registers
    )

async def update_simulator():
    while True:
        simulator.update(INTERVAL)
        await asyncio.sleep(INTERVAL)

async def main():
    device = create_device()
    print("-----------------------------------")
    print(" SERVEUR MODBUS TCP - MACHINE_01")
    print("-----------------------------------")
    print(f"Adresse : {HOST}")
    print(f"Port : {PORT}")
    print(f"Device ID : {DEVICE_ID}")
    print("Bloc : Holding Registers")
    print("Variables : 53")
    print("Demarrage du serveur...")

    await asyncio.gather(
        StartAsyncTcpServer(
            device,
            address=(HOST, PORT)
        ),
        update_simulator()
    )
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nArret du serveur Modbus TCP.")
