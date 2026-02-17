import os
import sys
from web3 import Web3
from eth_abi import encode

RPC_URL = "http://challenges.1pc.tf:35600/18684d2c-5b77-4630-8a35-35fc478b5ed0"
PRIVATE_KEY = "5eaf803bbd72257333254c85690e99153f2f61f24e3000d0ed88c5df022db596"
SETUP_CONTRACT_ADDR = "0xd5b31CdbC194a8a8616611A196EB9f35c9E904db"

SETUP_ABI = [
    {
        "inputs": [],
        "name": "challenge",
        "outputs": [{"internalType": "contract Challenge", "name": "", "type": "address"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "bytes", "name": "agreement", "type": "bytes"}],
        "name": "bindPact",
        "outputs": [],
        "stateMutability": "external",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "isSolved",
        "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
        "stateMutability": "view",
        "type": "function"
    }
]

CHALLENGE_ABI = [
    {
        "inputs": [],
        "name": "registerSeeker",
        "outputs": [],
        "stateMutability": "external",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "bytes", "name": "truth", "type": "bytes"}],
        "name": "transcend",
        "outputs": [],
        "stateMutability": "external",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "ascended",
        "outputs": [{"internalType": "address", "name": "", "type": "address"}],
        "stateMutability": "view",
        "type": "function"
    }
]

def main():
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    if not w3.is_connected():
        print("Failed to connect to RPC")
        return

    account = w3.eth.account.from_key(PRIVATE_KEY)
    print(f"Solver Address: {account.address}")

    setup_contract = w3.eth.contract(address=SETUP_CONTRACT_ADDR, abi=SETUP_ABI)
    
    challenge_addr = setup_contract.functions.challenge().call()
    print(f"Challenge Address: {challenge_addr}")
    
    challenge_contract = w3.eth.contract(address=challenge_addr, abi=CHALLENGE_ABI)

    print("Registering Seeker...")
    tx = challenge_contract.functions.registerSeeker().build_transaction({
        'from': account.address,
        'nonce': w3.eth.get_transaction_count(account.address),
        'gas': 200000,
        'gasPrice': w3.eth.gas_price
    })
    signed_tx = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
    w3.eth.wait_for_transaction_receipt(tx_hash)
    print("Registered as Seeker.")

    fragments = []
    fragment_essence = w3.to_wei(100, 'ether')
    for _ in range(10):
        fragments.append((account.address, fragment_essence, b''))

    dummy_bytes32 = b'\x00' * 32
    dummy_uint32 = 0
    invoker_binder = account.address
    witness = account.address

    types = ['(address,uint256,bytes)[]', 'bytes32', 'uint32', 'address', 'address']
    values = [fragments, dummy_bytes32, dummy_uint32, invoker_binder, witness]
    
    encoded_agreement = encode(types, values)
    
    print("Binding Pact...")
    try:
        tx = setup_contract.functions.bindPact(encoded_agreement).build_transaction({
            'from': account.address,
            'nonce': w3.eth.get_transaction_count(account.address),
            'gas': 500000,
            'gasPrice': w3.eth.gas_price
        })
        signed_tx = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
        tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        w3.eth.wait_for_transaction_receipt(tx_hash)
        print("Pact Bound.")
    except Exception as e:
        print(f"Error binding pact: {e}")

    print("Transcending...")
    try:
        tx = challenge_contract.functions.transcend(encoded_agreement).build_transaction({
            'from': account.address,
            'nonce': w3.eth.get_transaction_count(account.address),
            'gas': 500000,
            'gasPrice': w3.eth.gas_price
        })
        signed_tx = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
        tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        print("Transcended!")
    except Exception as e:
        print(f"Error transcending: {e}")

    ascended = challenge_contract.functions.ascended().call()
    print(f"Ascended Address: {ascended}")
    if ascended == account.address:
        print("SUCCESS: Challenge Solved!")
    else:
        print("FAILURE: Ascended address does not match.")

if __name__ == "__main__":
    main()