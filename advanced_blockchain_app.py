import hashlib
import time
import streamlit as st
import pandas as pd

# -------------------------------------------------------------------
#  1. THE CORE BLOCKCHAIN LOGIC (Unchanged)
# -------------------------------------------------------------------

class Block:
    def __init__(self, index, transactions, timestamp, previous_hash, nonce=0):
        self.index = index
        self.transactions = transactions
        self.timestamp = timestamp
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.compute_hash()

    def compute_hash(self):
        # We need a consistent way to hash the transactions dictionary
        transaction_string = str(sorted(self.transactions, key=lambda x: x['timestamp']))
        block_string = str(self.index) + transaction_string + \
                       str(self.timestamp) + str(self.previous_hash) + str(self.nonce)
        return hashlib.sha256(block_string.encode()).hexdigest()

class Blockchain:
    def __init__(self):
        self.pending_transactions = []
        self.chain = []
        self.difficulty = 3
        self.mining_reward = 50
        self.create_genesis_block()

    def create_genesis_block(self):
        genesis_transactions = [{"sender": "N/A", "recipient": "N/A", "amount": 0, "timestamp": time.time()}]
        genesis_block = Block(0, genesis_transactions, time.time(), "0")
        genesis_block.hash = self.proof_of_work(genesis_block)
        self.chain.append(genesis_block)

    @property
    def last_block(self):
        return self.chain[-1]

    def proof_of_work(self, block):
        computed_hash = block.compute_hash()
        while not computed_hash.startswith('0' * self.difficulty):
            block.nonce += 1
            computed_hash = block.compute_hash()
        return computed_hash
    
    def add_transaction(self, sender, recipient, amount):
        self.pending_transactions.append({
            'sender': sender,
            'recipient': recipient,
            'amount': amount,
            'timestamp': time.time() # Add timestamp for consistent hashing
        })

    def mine_block(self, miner_address):
        if not self.pending_transactions:
            return False
        reward_transaction = {
            "sender": "Network",
            "recipient": miner_address,
            "amount": self.mining_reward,
            "timestamp": time.time()
        }
        transactions_to_include = self.pending_transactions + [reward_transaction]
        new_block = Block(index=self.last_block.index + 1,
                          transactions=transactions_to_include,
                          timestamp=time.time(),
                          previous_hash=self.last_block.hash)
        new_block.hash = self.proof_of_work(new_block)
        self.chain.append(new_block)
        self.pending_transactions = []
        return True

# -------------------------------------------------------------------
#  2. UX-FOCUSED STREAMLIT UI
# -------------------------------------------------------------------

# --- Initialize Session State ---
if 'blockchain' not in st.session_state:
    st.session_state.blockchain = Blockchain()
if 'wallets' not in st.session_state:
    st.session_state.wallets = {"Network": 1000000} # Start with some users
if 'balances' not in st.session_state:
    st.session_state.balances = pd.DataFrame(columns=["Wallet Address", "Balance"])

blockchain = st.session_state.blockchain

# --- Balance Calculation Function ---
def calculate_balances():
    balances = {wallet: 0 for wallet in st.session_state.wallets}
    for block in blockchain.chain:
        for tx in block.transactions:
            sender = tx['sender']
            recipient = tx['recipient']
            amount = tx['amount']
            if sender in balances:
                balances[sender] -= amount
            if recipient in balances:
                balances[recipient] += amount
    
    df = pd.DataFrame(list(balances.items()), columns=["Wallet Address", "Balance"])
    st.session_state.balances = df.sort_values(by="Balance", ascending=False)

# --- UI Layout ---
st.set_page_config(page_title="Interactive Block Explorer", layout="wide")

# --- Sidebar (Control Panel) ---
with st.sidebar:
    st.title("🔗 Interactive Block Explorer")
    st.markdown("---")
    
    # Wallet Management
    st.subheader("👤 Wallet Management")
    with st.form("new_wallet_form", clear_on_submit=True, border=False):
        new_wallet = st.text_input("Enter New Wallet Name")
        if st.form_submit_button("Create Wallet", use_container_width=True):
            if new_wallet and new_wallet not in st.session_state.wallets:
                st.session_state.wallets[new_wallet] = 0
                calculate_balances()
    
    st.dataframe(st.session_state.balances, use_container_width=True, hide_index=True)

    st.markdown("---")
    
    # Transaction Creation
    st.subheader("💰 Create a Transaction")
    wallet_options = list(st.session_state.wallets.keys())
    with st.form("transaction_form", clear_on_submit=True, border=False):
        sender = st.selectbox("Sender Wallet", options=wallet_options)
        recipient = st.selectbox("Recipient Wallet", options=wallet_options)
        amount = st.number_input("Amount", min_value=0.1, step=0.1, format="%.1f")
        if st.form_submit_button("Add to Transaction Pool", use_container_width=True):
            if sender and recipient and sender != recipient:
                blockchain.add_transaction(sender, recipient, amount)
            else:
                st.warning("Sender and Recipient cannot be the same.")

    st.markdown("---")

    # Mining Controls
    st.subheader("⛏️ Mine a Block")
    miner = st.selectbox("Select Miner Wallet", options=wallet_options)
    if st.button("Mine New Block", use_container_width=True, type="primary"):
        with st.spinner("Mining in progress..."):
            if blockchain.mine_block(miner):
                st.success("Block Mined Successfully!")
                calculate_balances()
                st.balloons()
            else:
                st.warning("No pending transactions to mine.")

# --- Main Content Area ---
st.header("Blockchain Visualizer")

# Pending Transactions Pool
if blockchain.pending_transactions:
    with st.expander("📦 View Pending Transactions in Mempool", expanded=True):
        st.json(blockchain.pending_transactions)

# Blockchain Display with Tampering Feature
for i, block in enumerate(reversed(blockchain.chain)):
    actual_index = len(blockchain.chain) - 1 - i
    
    # Validation logic
    is_valid = True
    error_message = ""
    # Check 1: Proof of work
    if not block.hash.startswith('0' * blockchain.difficulty):
        is_valid = False
        error_message = "Invalid Proof of Work: Hash does not meet difficulty target."
    # Check 2: Previous hash link
    if actual_index > 0:
        if block.previous_hash != blockchain.chain[actual_index - 1].hash:
            is_valid = False
            error_message = "Chain Broken: Previous hash does not match the hash of the block before it."

    status_icon = "✅" if is_valid else "🚨"
    expander_title = f"{status_icon} Block {block.index} - ({len(block.transactions)} transactions)"
    
    with st.expander(expander_title, expanded=actual_index == len(blockchain.chain) - 1):
        if not is_valid:
            st.error(f"**INVALID BLOCK!** {error_message}")

        st.markdown(f"**Hash:** `{block.hash}`")
        st.markdown(f"**Previous Hash:** `{block.previous_hash}`")
        st.markdown(f"**Nonce:** `{block.nonce}`")

        # Interactive Tampering Form
        with st.form(f"edit_block_{block.index}", border=False):
            st.markdown("**Transactions (Editable for Demo):**")
            # Convert list of dicts to a more editable string format
            tx_str = "\n".join([f"{tx['sender']} -> {tx['recipient']}: {tx['amount']}" for tx in block.transactions])
            edited_txs = st.text_area("Transaction Data", value=tx_str, height=150, label_visibility="collapsed")
            if st.form_submit_button("Tamper with Block Data"):
                # A simple parser to convert string back to transaction list (for demo purposes)
                new_txs = []
                for line in edited_txs.strip().split('\n'):
                    parts = line.split(" -> ")
                    sender = parts[0]
                    recipient_amount = parts[1].split(": ")
                    recipient = recipient_amount[0]
                    amount = float(recipient_amount[1])
                    new_txs.append({"sender": sender, "recipient": recipient, "amount": amount, "timestamp": time.time()})
                
                block.transactions = new_txs
                # NOTE: This only changes the data; the hash is NOT recomputed, thus breaking the chain.
                calculate_balances()
                st.rerun()