import streamlit as st
import boto3
from boto3.dynamodb.conditions import Key
import uuid
import hashlib
from datetime import datetime

# --- AWS CONFIGURATION ---
# The container reads these variables directly from the 'docker run -e' flags
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
table = dynamodb.Table('HouseholdInventory')

# --- HELPER FUNCTIONS ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed_password):
    return hash_password(password) == hashed_password

# --- DATABASE OPERATIONS ---
def register_user(username, password):
    # Check if user already exists
    response = table.query(
        KeyConditionExpression=Key('UserId').eq(f"USER#{username}")
    )
    if response.get('Items'):
        return False, "Username already exists."

    # Create new user record
    try:
        table.put_item(
            Item={
                'UserId': f"USER#{username}",
                'ProductId': 'PROFILE',
                'Password': hash_password(password),
                'CreatedAt': datetime.utcnow().isoformat()
            }
        )
        return True, "Registration successful! Please log in."
    except Exception as e:
        return False, f"Error registering user: {str(e)}"

def login_user(username, password):
    try:
        response = table.get_item(
            Key={
                'UserId': f"USER#{username}",
                'ProductId': 'PROFILE'
            }
        )
        item = response.get('Item')
        if item and verify_password(password, item['Password']):
            return True
        return False
    except Exception as e:
        st.error(f"Login database error: {str(e)}")
        return False

def add_inventory_item(username, item_name, expiry_date, quantity):
    try:
        product_id = f"PROD#{uuid.uuid4().hex[:8]}"
        table.put_item(
            Item={
                'UserId': f"USER#{username}",
                'ProductId': product_id,
                'ItemName': item_name,
                'ExpiryDate': expiry_date.strftime('%Y-%m-%d'),
                'Quantity': int(quantity),
                'UpdatedAt': datetime.utcnow().isoformat()
            }
        )
        return True
    except Exception as e:
        st.error(f"Error saving item: {str(e)}")
        return False

def get_user_inventory(username):
    try:
        response = table.query(
            KeyConditionExpression=Key('UserId').eq(f"USER#{username}")
        )
        items = response.get('Items', [])
        # Filter out the core user profile metadata item
        return [i for i in items if i['ProductId'] != 'PROFILE']
    except Exception as e:
        st.error(f"Error fetching inventory: {str(e)}")
        return []

def delete_inventory_item(username, product_id):
    try:
        table.delete_item(
            Key={
                'UserId': f"USER#{username}",
                'ProductId': product_id
            }
        )
        return True
    except Exception as e:
        st.error(f"Error deleting item: {str(e)}")
        return False

# --- UI STYLING ENGINE ---
def apply_styles(is_logged_in):
    if not is_logged_in:
        st.markdown("""<style>
        .stApp {
            background: linear-gradient(rgba(0,0,0,0.6), rgba(0,0,0,0.6)),
                        url("https://expiry-tracker-media-6086111e.s3.us-east-1.amazonaws.com/grocery.jpg");
            background-size: cover;
            background-position: center;
        }

        /* Layout container width fix for Docker responsive overrides */
        div[data-testid="stAppViewContainer"] .block-container {
            max-width: 500px !important;
            padding-top: 5rem !important;
            padding-bottom: 5rem !important;
            margin: auto !important;
        }

        /* Glassmorphic card properties */
        div[data-testid="stForm"] {
            background: rgba(255, 255, 255, 0.15) !important;
            backdrop-filter: blur(15px) !important;
            -webkit-backdrop-filter: blur(15px) !important;
            border-radius: 20px !important;
            padding: 40px !important;
            width: 100% !important;
            border: 1px solid rgba(255,255,255,0.2) !important;
        }

        div[data-testid="stForm"] div[data-testid="stTextInput"] {
            width: 100% !important;
        }

        h1, label, p {
            color: white !important;
            text-align: center !important;
        }
        </style>""", unsafe_allow_html=True)
    else:
        # Dashboard style definitions
        st.markdown("""<style>
        h1 { text-align: left; color: #1E293B; }
        .stButton>button { width: 100%; }
        </style>""", unsafe_allow_html=True)

# --- APPLICATION CONTROLLER ---
def main():
    st.set_page_config(page_title="Household Expiry Tracker", page_icon="🍏", layout="centered")

    # Initialize session state keys
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'username' not in st.session_state:
        st.session_state.username = ""

    apply_styles(st.session_state.logged_in)

    # VIEW: GATEWAY SCREEN (Login / Registration)
    if not st.session_state.logged_in:
        st.markdown("<h1 style='font-size: 2.5rem; margin-bottom: 20px;'>Household Expiry Tracker</h1>", unsafe_allow_html=True)

        auth_mode = st.tabs(["Sign In", "Create Account"])

        with auth_mode[0]:
            with st.form("login_form"):
                user = st.text_input("Username").strip()
                pwd = st.text_input("Password", type="password")
                submit = st.form_submit_button("Sign In")

                if submit:
                    if user and pwd:
                        if login_user(user, pwd):
                            st.session_state.logged_in = True
                            st.session_state.username = user
                            st.rerun()
                        else:
                            st.error("Invalid username or password.")
                    else:
                        st.warning("Please enter your credentials.")

        with auth_mode[1]:
            with st.form("register_form"):
                new_user = st.text_input("Choose Username").strip()
                new_pwd = st.text_input("Choose Password", type="password")
                confirm_pwd = st.text_input("Confirm Password", type="password")
                submit_reg = st.form_submit_button("Register")

                if submit_reg:
                    if new_user and new_pwd and confirm_pwd:
                        if new_pwd != confirm_pwd:
                            st.error("Passwords do not match.")
                        elif len(new_pwd) < 6:
                            st.error("Password must be at least 6 characters.")
                        else:
                            success, msg = register_user(new_user, new_pwd)
                            if success:
                                st.success(msg)
                            else:
                                st.error(msg)
                    else:
                        st.warning("Please complete all entry fields.")

    # VIEW: APPLICATION DASHBOARD
    else:
        st.markdown(f"<h1>Welcome, {st.session_state.username}! 👋</h1>", unsafe_allow_html=True)

        # Sidebar Options
        if st.sidebar.button("Log Out"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.rerun()

        # Inventory Form Input
        st.subheader("Add New Item to Tracker")
        with st.expander("Open Entry Form", expanded=False):
            with st.form("inventory_entry"):
                item_name = st.text_input("Item Description (e.g., Milk, Spinach)").strip()
                expiry = st.date_input("Expiration Date", min_value=datetime.today())
                qty = st.number_input("Quantity", min_value=1, step=1, value=1)
                save_item = st.form_submit_button("Add Item")

                if save_item:
                    if item_name:
                        if add_inventory_item(st.session_state.username, item_name, expiry, qty):
                            st.success(f"Added {item_name} successfully!")
                            st.rerun()
                    else:
                        st.error("Item description cannot be left blank.")

        # Main Display Table Dashboard
        st.subheader("Current Stock Inventory")
        inventory = get_user_inventory(st.session_state.username)

        if not inventory:
            st.info("Your inventory tracker is currently empty. Add items above to begin monitoring!")
        else:
            for row in inventory:
                col1, col2, col3, col4 = st.columns([3, 2, 2, 1])

                # Expiration parsing warning calculation
                exp_date = datetime.strptime(row['ExpiryDate'], '%Y-%m-%d')
                days_left = (exp_date.date() - datetime.today().date()).days

                if days_left < 0:
                    status_text = f"❌ EXPIRED ({abs(days_left)} days ago)"
                elif days_left <= 3:
                    status_text = f"⚠️ Warning ({days_left} days left)"
                else:
                    status_text = f"✅ Healthy ({days_left} days left)"

                with col1:
                    st.markdown(f"**{row['ItemName']}**")
                with col2:
                    st.text(f"Qty: {row['Quantity']}")
                with col3:
                    st.caption(status_text)
                with col4:
                    if st.button("🗑️", key=row['ProductId']):
                        if delete_inventory_item(st.session_state.username, row['ProductId']):
                            st.rerun()

if __name__ == "__main__":
    main()
