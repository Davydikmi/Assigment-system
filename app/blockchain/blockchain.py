import hashlib
import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional


class Block:
    def __init__(self, index: int, timestamp: str, data: Dict[str, Any], previous_hash: str, nonce: int = 0, hash: Optional[str] = None):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = hash or self.calculate_hash()

    def calculate_hash(self) -> str:
        block_string = json.dumps(
            {
                "index": self.index,
                "timestamp": self.timestamp,
                "data": self.data,
                "previous_hash": self.previous_hash,
                "nonce": self.nonce,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        return hashlib.sha256(block_string.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
            "hash": self.hash,
        }

    @classmethod
    def from_dict(cls, block_dict: Dict[str, Any]) -> "Block":
        return cls(
            index=block_dict["index"],
            timestamp=block_dict["timestamp"],
            data=block_dict["data"],
            previous_hash=block_dict["previous_hash"],
            nonce=block_dict.get("nonce", 0),
            hash=block_dict.get("hash"),
        )

    def __repr__(self) -> str:
        return f"<Block(index={self.index}, hash={self.hash[:8]}..., previous_hash={self.previous_hash[:8]}..., nonce={self.nonce})>"


class Blockchain:
    def __init__(self, chain_file: Optional[str] = None):
        self.chain_file = chain_file or self._get_default_chain_file()
        self.chain: List[Block] = []
        self._load_chain()

    def _get_default_chain_file(self) -> str:
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        data_dir = os.path.join(root_dir, "data")
        os.makedirs(data_dir, exist_ok=True)
        return os.path.join(data_dir, "blockchain.json")

    def _load_chain(self) -> None:
        if os.path.exists(self.chain_file):
            try:
                with open(self.chain_file, "r", encoding="utf-8") as blob:
                    raw_blocks = json.load(blob)
                self.chain = [Block.from_dict(block_dict) for block_dict in raw_blocks]
            except (json.JSONDecodeError, KeyError, TypeError):
                self.chain = []

        if not self.chain:
            self.create_genesis_block()
            self._save_chain()

    def _save_chain(self) -> None:
        os.makedirs(os.path.dirname(self.chain_file), exist_ok=True)
        with open(self.chain_file, "w", encoding="utf-8") as blob:
            json.dump([block.to_dict() for block in self.chain], blob, indent=2)

    def create_genesis_block(self) -> Block:
        genesis_block = Block(
            index=0,
            timestamp=datetime.utcnow().isoformat(),
            data={"type": "genesis"},
            previous_hash="0",
        )
        self.chain = [genesis_block]
        self._save_chain()
        return genesis_block

    def add_block(self, data: Dict[str, Any]) -> Block:
        previous_hash = self.chain[-1].hash if self.chain else "0"
        block = Block(
            index=len(self.chain),
            timestamp=datetime.utcnow().isoformat(),
            data=data,
            previous_hash=previous_hash,
        )
        block.hash = block.calculate_hash()
        self.chain.append(block)
        self._save_chain()
        return block

    def calculate_hash(self, block: Optional[Block] = None, **kwargs: Any) -> str:
        if block is not None:
            return block.calculate_hash()

        required_keys = {"index", "timestamp", "data", "previous_hash", "nonce"}
        if not required_keys.issubset(kwargs):
            raise ValueError("Missing block fields for hash calculation")

        block_string = json.dumps(
            {
                "index": kwargs["index"],
                "timestamp": kwargs["timestamp"],
                "data": kwargs["data"],
                "previous_hash": kwargs["previous_hash"],
                "nonce": kwargs["nonce"],
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        return hashlib.sha256(block_string.encode("utf-8")).hexdigest()

    def is_chain_valid(self) -> bool:
        if not self.chain:
            return False

        for index in range(1, len(self.chain)):
            current_block = self.chain[index]
            previous_block = self.chain[index - 1]

            if current_block.hash != current_block.calculate_hash():
                return False
            if current_block.previous_hash != previous_block.hash:
                return False

        return True

    def get_block(self, index: int) -> Optional[Block]:
        return next((block for block in self.chain if block.index == index), None)

    def get_all_blocks(self) -> List[Block]:
        return list(self.chain)

    def __repr__(self) -> str:
        return f"<Blockchain(length={len(self.chain)}, valid={self.is_chain_valid()})>"
