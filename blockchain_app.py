import hashlib
import time
import streamlit as st

# -------------------------------------------------------------------
#  1. THE CORE BLOCKCHAIN LOGIC (from our previous script)
# -------------------------------------------------------------------

class Block:
    def __init__(self, index, transactions, timestamp, previous_hash, nonce=0):
        self.index = index
        self.transactions = transactions
        self.timestamp = timestamp
        self.previous_hash = previous_hash
        self.nonce = nonce
        # We compute the hash right away and store it
        self.hash = self.compute_hash()

    def compute_hash(self):
        """Computes the hash of the block."""
        block_string = str(self.index) + str(self.transactions) + \
                       str(self.timestamp) + str(self.previous_hash) + str(self.nonce)
        return hashlib.sha256(block_string.encode()).hexdigest()

class Blockchain:
    def __init__(self):
        self.chain = []
        self.difficulty = 2  # How many leading zeros
        self.create_genesis_block()

    def create_genesis_block(self):
        """Creates the very first block in the chain."""
        genesis_block = Block(0, ["Genesis Block"], time.time(), "0")
        genesis_block.hash = self.proof_of_work(genesis_block)
        self.chain.append(genesis_block)

    @property
    def last_block(self):
        """Gets the most recent block."""
        return self.chain[-1]

    def proof_of_work(self, block):
        """The mining process to find a valid hash."""
        computed_hash = block.compute_hash()
        while not computed_hash.startswith('0' * self.difficulty):
            block.nonce += 1
            computed_hash = block.compute_hash()
        return computed_hash

    def add_block(self, transactions):
        """Adds a new block to the chain."""
        last_block = self.last_block
        new_block = Block(index=last_block.index + 1,
                          transactions=transactions,
                          timestamp=time.time(),
                          previous_hash=last_block.hash)
        
        new_block.hash = self.proof_of_work(new_block)
        self.chain.append(new_block)

    def is_chain_valid(self, chain):
        """Checks if the entire blockchain is valid."""
        for i in range(1, len(chain)):
            current_block = chain[i]
            previous_block = chain[i-1]
            
            # Check 1: Does the stored hash match the re-calculated hash?
            if current_block.hash != current_block.compute_hash():
                return False
            
            # Check 2: Does the previous_hash link match the actual previous hash?
            if current_block.previous_hash != previous_block.hash:
                return False
        return True


# -------------------------------------------------------------------
#  2. THE STREAMLIT FRONTEND INTERFACE
# -------------------------------------------------------------------

st.set_page_config(page_title="Blockchain Demo", layout="wide")
st.title("🔗 Public Blockchain Environment")
st.markdown("This is a visual demo of a blockchain. Add blocks, or try to tamper with the data in an existing block and see what happens!")

# Use Streamlit's session state to keep our blockchain object persistent
if 'blockchain' not in st.session_state:
    st.session_state.blockchain = Blockchain()

# --- Section to Add a New Block ---
st.header("Add a New Block")
new_data = st.text_area("Enter data for the new block (e.g., transaction details):")
if st.button("Mine New Block"):
    if new_data:
        st.session_state.blockchain.add_block([new_data])
        st.success("Block mined and added successfully!")
    else:
        st.warning("Please enter some data for the block.")

# --- Section to Display the Blockchain ---
st.header("The Current Blockchain")
st.markdown("---")

blockchain = st.session_state.blockchain
for i, block in enumerate(blockchain.chain):
    
    # Check if the block is valid
    is_valid = True
    # Check 1: The hash should start with the required number of zeros
    if not block.hash.startswith('0' * blockchain.difficulty):
        is_valid = False
    # Check 2: The 'previous_hash' of this block must match the hash of the block before it
    if i > 0 and block.previous_hash != blockchain.chain[i-1].hash:
        is_valid = False
        
    # Use a container with a border color based on validity
    if is_valid:
        container = st.container(border=True)
    else:
        # If invalid, make the border red using markdown and unsafe_allow_html
        st.markdown(f'<div style="border:2px solid red; padding:10px;">', unsafe_allow_html=True)
        container = st.container()

    col1, col2 = container.columns([1, 3])

    with col1:
        if not is_valid:
            st.error(f"Block {block.index} is INVALID!", icon="🚨")
        else:
            st.success(f"Block {block.index}", icon="✅")
        st.write(f"**Nonce:** {block.nonce}")

    with col2:
        st.markdown(f"**Data:** `{block.transactions}`")
        st.markdown(f"**Timestamp:** `{time.ctime(block.timestamp)}`")
        st.markdown(f"**Previous Hash:** `{block.previous_hash}`")
        st.markdown(f"**Block Hash:** `{block.hash}`")
    
    if not is_valid:
        st.markdown('</div>', unsafe_allow_html=True)
        
st.markdown("---")