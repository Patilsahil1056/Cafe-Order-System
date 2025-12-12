from flask import Flask, render_template, request, send_file, redirect
import pandas as pd
import os
import datetime

app = Flask(__name__)

# --- CONFIGURATION ---
FILE_NAME = 'customers.csv'
MENU = {
    "Burger": 99,
    "Pizza": 249,
    "Pasta": 199,
    "Sandwich": 149,
    "Coffee": 49,
    "Tea": 20
}

# --- ROUTE 1: HOME (ORDER FORM) ---
@app.route('/')
def home():
    # Pass 'mode="form"' to tell HTML to show the Form
    return render_template('index.html', menu=MENU, mode='form')

# --- ROUTE 2: VIEW DATABASE (TABLE) ---
@app.route('/view')
def view_database():
    orders = []
    if os.path.isfile(FILE_NAME):
        try:
            df = pd.read_csv(FILE_NAME)
            
            # Create a temporary 'id' column so we know which row to delete
            df['id'] = df.index 
            
            # Reverse order (newest on top)
            df = df.iloc[::-1]
            orders = df.to_dict(orient='records')
        except:
            orders = []
    
    return render_template('index.html', orders=orders, mode='data')

# --- NEW ROUTE: DELETE ORDER ---
@app.route('/delete/<int:row_id>')
def delete_order(row_id):
    if os.path.isfile(FILE_NAME):
        df = pd.read_csv(FILE_NAME)
        
        # Check if the row_id exists in the file indices
        if row_id in df.index:
            df = df.drop(row_id) # Delete the row
            df.to_csv(FILE_NAME, index=False) # Save changes
            
    return redirect('/view')

# --- ROUTE 3: DOWNLOAD ---
@app.route('/download')
def download_file():
    if os.path.isfile(FILE_NAME):
        return send_file(FILE_NAME, as_attachment=True)
    else:
        return "No orders found yet!"

# --- ROUTE 4: SUBMIT ORDER ---
@app.route('/submit', methods=['POST'])
def submit_order():
    name = request.form.get('customer_name')
    phone = request.form.get('customer_phone')
    selected_items = request.form.getlist('items') 

    if not name or not phone:
        return "❌ Error: Name and Phone required! <a href='/'>Go Back</a>"
    if not (phone.isdigit() and len(phone) == 10):
        return "❌ Error: Phone must be 10 digits! <a href='/'>Go Back</a>"
    if not selected_items:
        return "❌ Error: Select at least one item! <a href='/'>Go Back</a>"

    total_bill = 0
    for item in selected_items:
        total_bill += MENU[item]

    order_string = ", ".join(selected_items)
    order_time = datetime.datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    df = pd.DataFrame([{
        'Name': name, 'Phone': phone, 'Order': order_string, 
        'Bill': total_bill, 'Order Time': order_time
    }])

    # Smart Append Mode
    use_header = not os.path.isfile(FILE_NAME)
    df.to_csv(FILE_NAME, mode='a', header=use_header, index=False)

    return f"""
    <div style="text-align:center; font-family: sans-serif; margin-top: 50px;">
        <h1 style="color: green;">✅ Order Placed!</h1>
        <p>Total: ₹{total_bill}</p>
        <a href='/'>Place Another Order</a>
    </div>
    """

if __name__ == '__main__':
    app.run(debug=True)