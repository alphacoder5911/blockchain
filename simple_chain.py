import hashlib
import time

# Define the structure of a Block
class Block:
    def __init__(self, index, transactions, timestamp, previous_hash, nonce=0):
        self.index = index
        self.transactions = transactions
        self.timestamp = timestamp
        self.previous_hash = previous_hash
        self.nonce = nonce

    def compute_hash(self):
        """
        Computes the hash (digital fingerprint) of the block.
        """
        # We string together all the block's data to create the hash
        block_string = str(self.index) + str(self.transactions) + \
                       str(self.timestamp) + str(self.previous_hash) + str(self.nonce)
        # Use the SHA-256 hashing algorithm
        return hashlib.sha256(block_string.encode()).hexdigest()

# Define the Blockchain itself
class Blockchain:
    def __init__(self):
        # The list where we store the blocks
        self.chain = []
        # The difficulty of the "mining" puzzle (how many leading zeros are required)
        self.difficulty = 2
        # Create the very first block, the "Genesis Block"
        self.create_genesis_block()

    def create_genesis_block(self):
        """
        Creates the very first block in the chain. It has no previous hash.
        """
        genesis_block = Block(0, ["Genesis Block"], time.time(), "0")
        genesis_block.hash = self.proof_of_work(genesis_block)
        self.chain.append(genesis_block)

    @property
    def last_block(self):
        """A quick way to get the most recent block."""
        return self.chain[-1]

    def proof_of_work(self, block):
        """
        This is the "mining" process. It finds a hash that meets the difficulty requirement.
        """
        computed_hash = block.compute_hash()
        # Keep trying different 'nonce' values until the hash starts with enough zeros
        while not computed_hash.startswith('0' * self.difficulty):
            block.nonce += 1
            computed_hash = block.compute_hash()
        return computed_hash

    def add_block(self, transactions):
        """
        Adds a new block to the chain after mining it.
        """
        last_block = self.last_block
        new_block = Block(index=last_block.index + 1,
                          transactions=transactions,
                          timestamp=time.time(),
                          previous_hash=last_block.hash)
        
        # Mine the new block to make it valid
        new_block.hash = self.proof_of_work(new_block)
        
        # Add the valid block to the chain
        self.chain.append(new_block)


# --- How to use it ---

if __name__ == "__main__":
    # 1. Create a new blockchain
    my_blockchain = Blockchain()
    print("Blockchain created. Mining Genesis Block...")

    # 2. Add some new blocks with transaction data
    print("Mining block 1...")
    my_blockchain.add_block(["Alice sends 5 BTC to Bob"])
    
    print("Mining block 2...")
    my_blockchain.add_block(["Bob sends 2 BTC to Charlie"])
    
    print("Mining block 3...")
    my_blockchain.add_block(["Charlie sends 1 BTC to Alice"])
    
    print("\n--- BLOCKCHAIN IS VALID ---")
    
    # 3. Print out the entire blockchain to see it
    for block in my_blockchain.chain:
        print("\n--------------------")
        print(f"Index: {block.index}")
        print(f"Timestamp: {block.timestamp}")
        print(f"Transactions: {block.transactions}")
        print(f"Previous Hash: {block.previous_hash}")
        print(f"Hash: {block.hash}")
        print(f"Nonce: {block.nonce}")
        print("--------------------")