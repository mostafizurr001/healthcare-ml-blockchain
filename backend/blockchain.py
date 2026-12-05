from typing import Dict, Any, List
from web3 import Web3
import json
from eth_account import Account
from eth_account.messages import encode_defunct
import hashlib
from datetime import datetime
import asyncio

class BlockchainManager:
    def __init__(self, node_url: str, contract_address: str, private_key: str):
        self.w3 = Web3(Web3.HTTPProvider(node_url))
        self.contract_address = contract_address
        self.account = Account.from_key(private_key)
        self.contract = self._load_contract()
        
    def _load_contract(self):
        # Load contract ABI
        abi = [
            {
                "inputs": [
                    {
                        "internalType": "string",
                        "name": "dataHash",
                        "type": "string"
                    },
                    {
                        "internalType": "string",
                        "name": "metadata",
                        "type": "string"
                    }
                ],
                "name": "storeHealthRecord",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [
                    {
                        "internalType": "string",
                        "name": "dataHash",
                        "type": "string"
                    }
                ],
                "name": "verifyHealthRecord",
                "outputs": [
                    {
                        "internalType": "bool",
                        "name": "",
                        "type": "bool"
                    }
                ],
                "stateMutability": "view",
                "type": "function"
            }
        ]
        return self.w3.eth.contract(address=self.contract_address, abi=abi)
    
    async def store_health_record(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Store health record hash on blockchain"""
        # Compute data hash
        data_hash = self._compute_hash(data)
        
        # Prepare metadata
        metadata = json.dumps({
            "timestamp": datetime.utcnow().isoformat(),
            "record_type": data.get("record_type", "general"),
            "version": "1.0"
        })
        
        # Build transaction
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        
        # Estimate gas
        gas_estimate = self.contract.functions.storeHealthRecord(
            data_hash,
            metadata
        ).estimate_gas({'from': self.account.address})
        
        # Build transaction
        transaction = self.contract.functions.storeHealthRecord(
            data_hash,
            metadata
        ).build_transaction({
            'from': self.account.address,
            'gas': gas_estimate,
            'gasPrice': self.w3.eth.gas_price,
            'nonce': nonce,
        })
        
        # Sign and send transaction
        signed_txn = self.w3.eth.account.sign_transaction(transaction, self.account.key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
        
        # Wait for transaction receipt
        tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        return {
            "data_hash": data_hash,
            "transaction_hash": tx_receipt['transactionHash'].hex(),
            "block_number": tx_receipt['blockNumber'],
            "metadata": metadata
        }
    
    async def verify_health_record(self, data_hash: str) -> bool:
        """Verify health record on blockchain"""
        try:
            return await self.contract.functions.verifyHealthRecord(data_hash).call()
        except Exception as e:
            print(f"Error verifying record: {e}")
            return False
    
    def _compute_hash(self, data: Dict[str, Any]) -> str:
        """Compute SHA-256 hash of data"""
        data_string = json.dumps(data, sort_keys=True)
        return hashlib.sha256(data_string.encode()).hexdigest()
    
    async def get_record_history(self, data_hash: str) -> List[Dict[str, Any]]:
        """Get history of record modifications"""
        # Get all events related to this record
        events = self.contract.events.HealthRecordModified.createFilter(
            fromBlock=0,
            argument_filters={'dataHash': data_hash}
        ).get_all_entries()
        
        return [
            {
                "timestamp": self.w3.eth.get_block(event['blockNumber'])['timestamp'],
                "transaction_hash": event['transactionHash'].hex(),
                "block_number": event['blockNumber'],
                "metadata": json.loads(event['args']['metadata'])
            }
            for event in events
        ]
    
    async def batch_store_records(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Store multiple health records in batch"""
        results = []
        
        for record in records:
            try:
                result = await self.store_health_record(record)
                results.append({
                    "status": "success",
                    "data_hash": result["data_hash"],
                    "transaction_hash": result["transaction_hash"]
                })
            except Exception as e:
                results.append({
                    "status": "error",
                    "error": str(e),
                    "data": record
                })
        
        return results
    
    async def verify_record_integrity(self, 
                                    data: Dict[str, Any], 
                                    stored_hash: str) -> Dict[str, Any]:
        """Verify integrity of health record"""
        current_hash = self._compute_hash(data)
        stored_verified = await self.verify_health_record(stored_hash)
        
        return {
            "is_valid": current_hash == stored_hash and stored_verified,
            "current_hash": current_hash,
            "stored_hash": stored_hash,
            "blockchain_verified": stored_verified
        }
    
    async def get_blockchain_stats(self) -> Dict[str, Any]:
        """Get blockchain statistics"""
        latest_block = self.w3.eth.get_block('latest')
        
        return {
            "latest_block": latest_block['number'],
            "network_id": self.w3.net.version,
            "gas_price": self.w3.eth.gas_price,
            "sync_status": self.w3.eth.syncing
        }