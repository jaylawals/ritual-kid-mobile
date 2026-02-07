import hashlib
import json
import datetime


class Blockchain:
    def __init__(self):
        self.chain = []
        self.pending_transactions = []
        self.create_block(previous_hash="0")

    def create_block(self, previous_hash=None):
        if previous_hash is None:
            previous_hash = self.hash(self.chain[-1]) if self.chain else "0"

        block = {
            "index": len(self.chain) + 1,
            "timestamp": str(datetime.datetime.now()),
            "transactions": self.pending_transactions,
            "previous_hash": previous_hash,
        }
        block["hash"] = self.hash(block)
        self.chain.append(block)
        self.pending_transactions = []
        return block

    def add_transaction(self, sender, recipient, amount):
        transaction = {
            "sender": sender,
            "recipient": recipient,
            "amount": amount,
            "timestamp": str(datetime.datetime.now()),
        }
        self.pending_transactions.append(transaction)
        return transaction

    def hash(self, block):
        block_string = json.dumps(block, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

    def get_balance(self, user):
        balance = 0
        for block in self.chain:
            for transaction in block["transactions"]:
                if transaction["recipient"] == user:
                    balance += transaction["amount"]
                if transaction["sender"] == user:
                    balance -= transaction["amount"]
        return balance
