import json
import pandas as pd
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage
import threading

load_dotenv()

# 1. Initialize our ultra-fast reasoning engine
llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0)

# --- THE AGENT'S TOOLS ---
# The @tool decorator tells LangGraph "Hey, the AI is allowed to execute this function!"

@tool
def read_bank_statement(filepath: str = "bank_statement.csv") -> str:
    """Use this tool to read the messy bank statement CSV and return the data."""
    try:
        df = pd.read_csv(filepath)
        return df.to_string()
    except Exception as e:
        return f"Error reading CSV: {str(e)}"

@tool
def get_unpaid_invoices(filepath: str = "internal_db.json") -> str:
    """Use this tool to fetch the current list of unpaid invoices from the database."""
    try:
        with open(filepath, 'r') as f:
            data = json.load(f)
        return json.dumps(data, indent=2)
    except Exception as e:
        return f"Error reading database: {str(e)}"
# Create a lock to prevent parallel database collisions!
db_lock = threading.Lock()

@tool
def mark_invoice_paid(invoice_id: str, amount_paid: float) -> str:
    """
    Use this tool to update the database when a payment matches an invoice.
    If the amount_paid is exactly equal to the amount_due, it marks it PAID.
    If it is less, it flags it as SHORT_PAYMENT.
    """
    filepath = "internal_db.json"
    
    # The lock forces parallel tool calls to wait in line
    with db_lock:
        with open(filepath, 'r') as f:
            db = json.load(f)
        
        for record in db:
            if record["invoice_id"] == invoice_id:
                if amount_paid == record["amount_due"]:
                    record["status"] = "PAID"
                    message = f"✅ SUCCESS: Invoice {invoice_id} marked as PAID in full."
                else:
                    record["status"] = f"SHORT_PAYMENT (Missing ${record['amount_due'] - amount_paid})"
                    message = f"⚠️ WARNING: Invoice {invoice_id} marked as SHORT_PAYMENT."
                
                with open(filepath, 'w') as f_out:
                    json.dump(db, f_out, indent=2)
                
                return message
                
        return f"❌ ERROR: Invoice {invoice_id} not found in database."

# Bundle the tools together
tools = [read_bank_statement, get_unpaid_invoices, mark_invoice_paid]

# Bind the tools to LLaMA 3.1 so it knows they exist
llm_with_tools = llm.bind_tools(tools)

print("🚀 Environment loaded. Tools successfully bound to LLaMA 3.1.")

agent_executor = create_react_agent(llm, tools)

def run_reconciliation():
    print("\n=======================================================")
    print("🤖 STARTING AUTONOMOUS RECONCILIATION AGENT")
    print("=======================================================\n")
    
    # This is the single command we give the agent. 
    # Notice how we don't write any if/else loops. We just tell it what we want in English.
    prompt = """
    You are an autonomous FinTech reconciliation agent. 
    You MUST follow these strict steps:
    1. Read the internal database of unpaid invoices using the get_unpaid_invoices tool.
    2. Read the messy bank statement using the read_bank_statement tool.
    3. Analyze the data yourself. Look for partial name matches (e.g., 'ACME GMBH' matches 'Acme Corporation'). 
    4. CRITICAL GUARDRAIL: If an invoice has NO matching deposit in the bank statement (like INV-1044), you MUST ignore it. DO NOT call any tools for unmatched invoices.
    5. ONLY for invoices that have a valid match, call the mark_invoice_paid tool individually.
    6. Give me a final summary of exactly what actions you took.
    """
    
    # Start the agent and stream its thought process to the terminal
    for chunk in agent_executor.stream(
        {"messages": [HumanMessage(content=prompt)]}, 
        stream_mode="values"
    ):
        message = chunk["messages"][-1]
        
        # Print the AI's internal thoughts
        if message.type == "ai" and message.content:
            print(f"🧠 THOUGHT: {message.content}\n")
            
        # Print when the AI physically uses a tool
        elif message.type == "tool":
            print(f"🛠️  ACTION: Executed '{message.name}' tool")
            print(f"📄 RESULT: {message.content}\n")

if __name__ == "__main__":
    run_reconciliation()