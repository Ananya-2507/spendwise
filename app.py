import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date
st.set_page_config(
    page_title="Spendwise",
    page_icon="💰",
    layout="wide"
)
DATA_FILE=Path("data/expenses.csv")
DATA_FILE.parent.mkdir(exist_ok=True)

if(DATA_FILE.exists()):
    expenses=pd.read_csv(DATA_FILE)
else:
    expenses=pd.DataFrame(
        columns=["Date","Amount","Category","Description"]
    )

st.title("💰 Spendwise ")
st.subheader("Your Personal Expense Tracker")
st.write("Track,manage and analyse your daily expense.")
st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["➕ Add", "📊 Dashboard", "✏️ Manage", "📋 History"])
with tab1:
    st.header("Add New Expense")
    with st.form("expense_form"):
        expense_date=st.date_input(
            "Date",
            value=date.today()

        )
        amount=st.number_input(
            "Amount(rs.)",
            min_value=1.0,
            step=10.0
        )
        category=st.selectbox(
            "Category",
            ["Food","Travel","Shopping","Bills","Education","Other"]
        )
        description=st.text_input("Description")
        submitted=st.form_submit_button("Add Expense")

        if(submitted):
            new_expense=pd.DataFrame([{
                "Date": str(expense_date),
                "Amount": amount,
                "Category": category,
                "Description": description

            }])

            expenses=pd.concat(
                [expenses,new_expense],
                ignore_index=True
            )

            expenses.to_csv(DATA_FILE, index=False)
            st.success("Expenses added successfully")

with tab2:
    st.header("Expense Dashboard")
    if not expenses.empty:

        total_expense=expenses["Amount"].sum()
        highest_expense=expenses["Amount"].max()
        average_expense=expenses["Amount"].mean()
        col1,col2,col3=st.columns(3)
        col1.metric("Total Spent", f"rs.{total_expense:.2f}")
        col2.metric("Highest Spent", f"rs.{highest_expense:.2f}")
        col3.metric("Average Expense",f"rs.{average_expense:.2f}")
    else:
        st.info("Add expenses to see your dashboard")

    st.divider()
    st.header("Monthly Budget")
    BUDGET_FILE=Path("data/budget.txt")
    saved=float(BUDGET_FILE.read_text()) if BUDGET_FILE.exists() else 5000.0
    budget=st.number_input("set your budget (rs.)",min_value=1.0,value=saved)
    BUDGET_FILE.write_text(str(budget))

    this_month=date.today().strftime("%Y-%m")
    in_month=expenses["Date"].astype(str).str.startswith(this_month)
    spent=float(expenses.loc[in_month,"Amount"].sum())

    c1,c2,c3=st.columns(3)
    c1.metric("Budget",f"rs.{budget:.2f}")
    c2.metric("Spent This Month",f"rs.{spent:.2f}")
    c3.metric("Reamining",f"rs.{budget-spent:.2f}")

    st.progress(min(spent/budget,1.0))
    if(spent>budget):
        st.warning("WARNING!!..Budget has been crossed")
    elif(spent>=0.8*budget):
        st.warning("80 percent budget has been spent!!")
    else:
        st.success("Budeget is in control")


    st.header("Category wise spending")
    if not expenses.empty:
        category_expenses=expenses.groupby("Category")["Amount"].sum()
        st.bar_chart(category_expenses)
    else:
        st.info("Add expenses to see category wise analysis")

    st.divider()

with tab3:
    st.header("Manage Expenses")
    with st.expander("✏️ Edit Expense", expanded=False):
        if not expenses.empty:
            
            st.subheader("Edit Expense")
            edit_id=st.selectbox(
                "Select Expense To Edit",
                expenses.index
            )
            with st.form("edit_expense_form"):
                edit_date=st.date_input(
                    "New Date",
                    value=pd.to_datetime(
                        expenses.loc[edit_id,"Date"]
                    ).date()
                )
                edit_amount=st.number_input(
                    "New Amount",
                    min_value=1.0,
                    value=float(expenses.loc[edit_id,"Amount"])
                )
                edit_category=st.selectbox(
                    "New Category,",
                    ["Food","Travel","Shopping","Bills","Education","Other"],
                    index=["Food","Travel","Shopping","Bills","Education","Other"].index(
                        expenses.loc[edit_id,"Category"]
                    )
                )
                edit_description=st.text_input(
                    "New Description",
                    value=str(expenses.loc[edit_id,"Description"])
                )
                update=st.form_submit_button("Update Expense")
            if update:
                expenses.loc[edit_id,"Date"]=str(edit_date)
                expenses.loc[edit_id,"Amount"]=edit_amount
                expenses.loc[edit_id,"Category"]=edit_category
                expenses.loc[edit_id,"Description"]=edit_description
                expenses.to_csv(DATA_FILE,index=False)
                st.success("Expense Updated Successfully!")
                st.rerun()

    if not expenses.empty:
        selected_expense=st.selectbox(
            "Select expense to delete",
            expenses.index,
            format_func=lambda i: (
                f"{expenses.loc[i,'Date']}|"
                f"rs.{expenses.loc[i,'Amount']} | "
                f"{expenses.loc[i,'Category']}"
            )
        )



    if st.button("Delete selected Expense"):
        expenses=expenses.drop(selected_expense)
        expenses.to_csv(DATA_FILE,index=False)
        st.success("Expense deleted successfully")
        st.rerun()
    else:
        st.info("No  expenses available to delete.")
    st.divider()
with tab4:
    st.header("All Transactions")

    if not expenses.empty:
        st.dataframe(expenses , use_container_width=True)
    else:
        st.info("No expenses added yet. Add your first expense!")
    if not expenses.empty:
        st.download_button(
            label="Download Expenses",
            data=expenses.to_csv(index=False),
            file_name="spendwise_expenses.csv",
            mime="text/csv"
        )
    st.divider()
    st.header("Search Expenses")
    query=st.text_input("Search by the Description")
    if query:
        found=expenses["Description"].astype(str).str.contains(query,case=False,regex=False)
        st.dataframe(expenses[found])




    
