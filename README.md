 Interactive Blockchain Explorer
This project is a web-based, interactive blockchain simulator built with Python and Streamlit. It provides a visual and hands-on way to understand the core concepts of a blockchain, including transactions, blocks, mining, proof-of-work, and immutability.

Users can create wallets, send transactions, mine new blocks, and even attempt to tamper with the blockchain's history to see the security principles in action.

✨ Features
Interactive Blockchain Visualization: View the entire chain of blocks, with the newest blocks displayed at the top.

Wallet Management: Create new wallets on the fly and see live-updating balances for all users.

Transaction Pool (Mempool): A waiting area for transactions before they are confirmed and added to a block.

Proof-of-Work Mining: A simulation of the mining process, where a computational puzzle must be solved to add a new block.

Mining Rewards: Miners are rewarded with coins for their work, demonstrating how new currency is created.

Interactive Block Tampering: A key educational feature that allows you to edit the data in any block and instantly see how it breaks the cryptographic chain, visually demonstrating the concept of immutability.

⚙️ Requirements
To run this application, you will need Python 3.7+ and the following libraries:

streamlit

pandas

🚀 Installation & Setup
Clone the repository or save the code:
Save the provided Python script as final_app.py.

Install the required libraries:
Open your terminal or command prompt and run the following command:

Bash

pip install streamlit pandas
▶️ How to Run the Application
Navigate to the directory where you saved final_app.py in your terminal.

Run the following command:

Bash

streamlit run final_app.py
Your web browser will automatically open with the application running.

DEMO FLOW: HOW TO USE
Here’s a step-by-step guide to demonstrate the key features:

Create Wallets:

In the sidebar, use the "Wallet Management" form to create a few users (e.g., Alice, Bob, Charlie).

You will see their names appear in the Wallet Balances table with a starting balance of 0.

Create Transactions:

Use the dropdown menus in the "Create a Transaction" form to select a sender and recipient.

Add a few transactions. You will see them appear in the "Pending Transactions in Mempool" section in the main window.

Mine a Block:

In the "Mine a Block" section, select a user from the dropdown to receive the mining reward.

Click the "Mine New Block" button. A spinner will appear while the application calculates the proof-of-work.

Once complete, a new block will appear at the top of the chain, and the wallet balances in the sidebar will instantly update.

Tamper with the Chain (The "Aha!" Moment):

Go to a valid block in the middle of the chain (e.g., Block 1).

Click on it to expand its details.

In the "Transactions (Editable for Demo)" text area, change some data. For example, change a transaction amount from 10 to 1000.

Click the "Tamper with Block Data" button.

Instantly, the application will refresh, and you will see that the block you edited—and every block after it—is marked with a red 🚨 alert, visually proving that the cryptographic chain is broken.