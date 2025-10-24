import streamlit as st
import pandas as pd
import numpy as np
from datetime import date

# --- 1. CONFIGURATION AND DATA SETUP ---

st.set_page_config(layout="wide", page_title="Functional Finance Dashboard")

# Initialize Session State for Transactions and Goals
# This ensures data persists across user interactions
if 'transactions' not in st.session_state:
    st.session_state.transactions = [
        {'id': 1, 'type': 'income', 'amount': 5000.00, 'category': 'Salary', 'date': '2025-10-01'},
        {'id': 2, 'type': 'expense', 'amount': 1200.00, 'category': 'Rent', 'date': '2025-10-05'},
        {'id': 3, 'type': 'expense', 'amount': 300.00, 'category': 'Groceries', 'date': '2025-10-10'},
        {'id': 4, 'type': 'expense', 'amount': 150.00, 'category': 'Entertainment', 'date': '2025-10-15'}
    ]

if 'goals' not in st.session_state:
    st.session_state.goals = [
        {'name': 'Emergency Fund', 'target': 10000.00, 'current': 3500.00},
        {'name': 'Vacation', 'target': 3000.00, 'current': 1200.00},
        {'name': 'New Laptop', 'target': 1500.00, 'current': 800.00}
    ]


# --- 2. CORE FUNCTIONS ---

def calculate_summary():
    """Calculates income, expense, and balance from current session state."""
    # Create DataFrame from the current state
    df = pd.DataFrame(st.session_state.transactions)

    if df.empty:
        return 0.0, 0.0, 0.0

    total_income = df[df['type'] == 'income']['amount'].sum()
    total_expense = df[df['type'] == 'expense']['amount'].sum()
    balance = total_income - total_expense
    return total_income, total_expense, balance


def add_transaction(transaction_type, amount, category):
    """Adds a new transaction to the session state."""
    new_id = len(st.session_state.transactions) + 1
    new_transaction = {
        'id': new_id,
        'type': transaction_type.lower(),
        'amount': float(amount),
        'category': category,
        'date': date.today().strftime("%Y-%m-%d")
    }
    # Prepend the new transaction to the list
    st.session_state.transactions.insert(0, new_transaction)
    st.success(f"Added {transaction_type}: ${amount:,.2f} for {category}")


# --- 3. STREAMLIT UI LAYOUT ---

st.title("💰 Functional Personal Finance Dashboard")
st.markdown("---")

total_income, total_expense, balance = calculate_summary()

## Financial Summary Cards
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="Total Income", value=f"${total_income:,.2f}", delta="▲")

with col2:
    st.metric(label="Total Expenses", value=f"${total_expense:,.2f}", delta_color="inverse", delta="▼")

with col3:
    st.metric(label="Current Balance", value=f"${balance:,.2f}")

st.markdown("---")

## Transactions and Goals Layout
col_left, col_right = st.columns([1, 1])

# --- Left Column: Transaction Form ---
with col_left:
    st.header("➕ Add New Transaction")

    with st.form("new_transaction_form", clear_on_submit=True):
        transaction_type = st.selectbox("Type", ["Expense", "Income"])
        amount = st.number_input("Amount", min_value=0.01, format="%.2f", step=1.0)
        category = st.text_input("Category", "e.g., Groceries, Rent, Freelance")

        submitted = st.form_submit_button("Submit Transaction")

        # Check if form submitted and data is valid
        if submitted and amount and category:
            add_transaction(transaction_type, amount, category)

    st.header("📉 Recent Transactions")

    # Display recent transactions
    df_display = pd.DataFrame(st.session_state.transactions)

    if not df_display.empty:
        df_display['Amount'] = np.where(df_display['type'] == 'income',
                                        '+$' + df_display['amount'].round(2).astype(str),
                                        '-$' + df_display['amount'].round(2).astype(str))

        df_display.rename(columns={'date': 'Date', 'category': 'Category'}, inplace=True)
        df_display = df_display[['Date', 'Category', 'Amount']].head(10)

        st.dataframe(df_display, use_container_width=True, hide_index=True)
    else:
        st.info("No transactions recorded yet.")

# --- Right Column: Savings Goals ---
with col_right:
    st.header("🎯 Savings Goals")

    for goal in st.session_state.goals:
        progress = (goal['current'] / goal['target']) * 100

        st.subheader(goal['name'])

        # Display progress bar
        st.progress(min(progress / 100, 1.0))

        st.markdown(f"**Current:** ${goal['current']:,.0f} | **Target:** ${goal['target']:,.0f}")
        st.caption(f"{progress:.1f}% Complete")
        st.markdown("---")