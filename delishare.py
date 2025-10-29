
from tkinter import simpledialog
import mysql.connector
import re
from tkinter import *
from tkinter import messagebox, simpledialog
from tkinter.ttk import Combobox, Style
from tkinter import ttk

# Database Connection
def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="2006",
        database="food_booking"
    )
    return conn

# Initialize Database
def initialize_database():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INT PRIMARY KEY AUTO_INCREMENT,
            name VARCHAR(255) NOT NULL,
            email VARCHAR(255) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            phone_number VARCHAR(15)
        )
    ''')

    # Create user_locations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_locations (
            location_id INT PRIMARY KEY AUTO_INCREMENT,
            user_id INT,
            location VARCHAR(255),
            FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
        )
    ''')

    # Create restaurants table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS restaurants (
            restaurant_id INT PRIMARY KEY AUTO_INCREMENT,
            name VARCHAR(255) NOT NULL,
            location VARCHAR(255),
            cuisine_type VARCHAR(255)
        )
    ''')

    # Create menu table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS menu (
            item_id INT PRIMARY KEY AUTO_INCREMENT,
            restaurant_id INT,
            item_name VARCHAR(255) NOT NULL,
            price DECIMAL(10, 2) NOT NULL,
            FOREIGN KEY (restaurant_id) REFERENCES restaurants (restaurant_id) ON DELETE CASCADE
        )
    ''')

    # Create basket table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS basket (
            basket_id INT PRIMARY KEY AUTO_INCREMENT,
            user_id INT,
            item_id INT,
            quantity INT,
            FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE,
            FOREIGN KEY (item_id) REFERENCES menu (item_id) ON DELETE CASCADE
        )
    ''')

    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            order_id INT PRIMARY KEY AUTO_INCREMENT,
            user_id INT,
            restaurant_id INT,
            item_id INT,
            quantity INT,
            total_price DECIMAL(10, 2),
            delivery_location VARCHAR(255),
            payment_type VARCHAR(50),
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE,
            FOREIGN KEY (restaurant_id) REFERENCES restaurants (restaurant_id) ON DELETE CASCADE,
            FOREIGN KEY (item_id) REFERENCES menu (item_id) ON DELETE CASCADE
        )
    ''')

    # Create card_details table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS card_details (
            card_id INT PRIMARY KEY AUTO_INCREMENT,
            user_id INT,
            card_number VARCHAR(16),
            expiry_date VARCHAR(5),
            cvv VARCHAR(3),
            FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
        )
    ''')

    conn.commit()
    conn.close()
    print("Database and tables created successfully!")

# Validate Password
def validate_password(password):
    return len(password) >= 8

# GUI Application
class FoodDeliveryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Delishare - Flavors at Your Fingertips")
        self.root.geometry("600x500")
        self.user_id = None
        self.style = Style()
        self.style.configure('TButton', font=('Arial', 12), padding=10)
        self.style.configure('TLabel', font=('Arial', 12), padding=10)
        self.show_main_menu()

    def show_main_menu(self):
        self.clear_frame()
        Label(self.root, text="Delishare", font=("Arial", 24)).pack(pady=10)
        Label(self.root, text="Flavors at Your Fingertips", font=("Arial", 14)).pack()

        if not self.user_id:
            Button(self.root, text="Login", command=self.show_login, width=20).pack(pady=5)
            Button(self.root, text="Register", command=self.show_register, width=20).pack(pady=5)
            Button(self.root, text="Change Password", command=self.show_change_password, width=20).pack(pady=5)
            Button(self.root, text="Exit", command=self.root.destroy, width=20).pack(pady=5)  # Exit button
        else:
            Button(self.root, text="View Restaurants", command=self.view_restaurants, width=20).pack(pady=5)
            Button(self.root, text="View Basket", command=self.view_basket, width=20).pack(pady=5)
            Button(self.root, text="View Orders", command=self.show_view_orders, width=20).pack(pady=5)
            Button(self.root, text="Change Location", command=self.show_change_location, width=20).pack(pady=5)
            Button(self.root, text="Manage Card Details", command=self.manage_card_details, width=20).pack(pady=5)
            Button(self.root, text="Logout", command=self.logout, width=20).pack(pady=5)

    def clear_frame(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear_frame()
        Label(self.root, text="Login", font=("Arial", 18)).pack(pady=10)

        Label(self.root, text="Email:").pack()
        self.login_email = Entry(self.root)
        self.login_email.pack()

        Label(self.root, text="Password:").pack()
        self.login_password = Entry(self.root, show="*")
        self.login_password.pack()

        Button(self.root, text="Login", command=self.login_user).pack(pady=10)
        Button(self.root, text="Back", command=self.show_main_menu).pack()

    def login_user(self):
        email = self.login_email.get()
        password = self.login_password.get()

        if not email or not password:
            messagebox.showerror("Error", "Email and password are required!")
            return

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = %s AND password = %s', (email, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            self.user_id = user[0]
            messagebox.showinfo("Success", "Login successful!")
            self.show_main_menu()
        else:
            messagebox.showerror("Error", "Invalid email or password.")

    def show_register(self):
        self.clear_frame()
        Label(self.root, text="Register", font=("Arial", 18)).pack(pady=10)

        Label(self.root, text="Name:").pack()
        self.register_name = Entry(self.root)
        self.register_name.pack()

        Label(self.root, text="Email:").pack()
        self.register_email = Entry(self.root)
        self.register_email.pack()

        Label(self.root, text="Password:").pack()
        self.register_password = Entry(self.root, show="*")
        self.register_password.pack()

        Label(self.root, text="Phone Number:").pack()
        self.register_phone = Entry(self.root)
        self.register_phone.pack()

        Label(self.root, text="Location:").pack()
        self.register_location = Entry(self.root)
        self.register_location.pack()

        Button(self.root, text="Register", command=self.register_user).pack(pady=10)
        Button(self.root, text="Back", command=self.show_main_menu).pack()

    def register_user(self):
        name = self.register_name.get()
        email = self.register_email.get()
        password = self.register_password.get()
        phone = self.register_phone.get()
        location = self.register_location.get()

        if not name or not email or not password or not phone or not location:
            messagebox.showerror("Error", "All fields are required!")
            return

        if not email.endswith('@gmail.com'):
            messagebox.showerror("Error", "Email must end with @gmail.com.")
            return

        if not re.match(r'^\d{10}$', phone):
            messagebox.showerror("Error", "Phone number must be exactly 10 digits.")
            return

        if not validate_password(password):
            messagebox.showerror("Error", "Password must be at least 8 characters long.")
            return

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('INSERT INTO users (name, email, password, phone_number) VALUES (%s, %s, %s, %s)',
                           (name, email, password, phone))
            user_id = cursor.lastrowid
            cursor.execute('INSERT INTO user_locations (user_id, location) VALUES (%s, %s)', (user_id, location))
            conn.commit()
            messagebox.showinfo("Success", "User registered successfully!")
            self.show_main_menu()
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def show_change_password(self):
        self.clear_frame()
        Label(self.root, text="Change Password", font=("Arial", 18)).pack(pady=10)

        Label(self.root, text="Email:").pack()
        self.change_email = Entry(self.root)
        self.change_email.pack()

        Label(self.root, text="Current Password:").pack()
        self.change_current_password = Entry(self.root, show="*")
        self.change_current_password.pack()

        Label(self.root, text="New Password:").pack()
        self.change_new_password = Entry(self.root, show="*")
        self.change_new_password.pack()

        Button(self.root, text="Change Password", command=self.change_password).pack(pady=10)
        Button(self.root, text="Back", command=self.show_main_menu).pack()

    def change_password(self):
        email = self.change_email.get()
        current_password = self.change_current_password.get()
        new_password = self.change_new_password.get()

        if not email or not current_password or not new_password:
            messagebox.showerror("Error", "All fields are required!")
            return

        if not validate_password(new_password):
            messagebox.showerror("Error", "New password must be at least 8 characters long.")
            return

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('SELECT * FROM users WHERE email = %s AND password = %s', (email, current_password))
            user = cursor.fetchone()
            if not user:
                messagebox.showerror("Error", "Invalid email or current password.")
                return

            cursor.execute('UPDATE users SET password = %s WHERE email = %s', (new_password, email))
            conn.commit()
            messagebox.showinfo("Success", "Password changed successfully!")
            self.show_main_menu()
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def show_change_location(self):
        self.clear_frame()
        Label(self.root, text="Change Location", font=("Arial", 18)).pack(pady=10)

        # Fetch saved locations
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT location FROM user_locations WHERE user_id = %s', (self.user_id,))
        saved_locations = cursor.fetchall()
        conn.close()

        # Display saved locations
        if saved_locations:
            Label(self.root, text="Saved Locations:").pack()
            for location in saved_locations:
                location_frame = Frame(self.root)
                location_frame.pack()

                Label(location_frame, text=location[0]).pack(side="left")
                Button(location_frame, text="Remove", command=lambda loc=location[0]: self.remove_location(loc)).pack(side="left")

        Label(self.root, text="New Location:").pack()
        self.new_location_entry = Entry(self.root)
        self.new_location_entry.pack()

        Button(self.root, text="Add Location", command=self.add_location).pack(pady=10)
        Button(self.root, text="Back", command=self.show_main_menu).pack()

    def add_location(self):
        new_location = self.new_location_entry.get()

        if not new_location:
            messagebox.showerror("Error", "Please enter a new location.")
            return

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('INSERT INTO user_locations (user_id, location) VALUES (%s, %s)', (self.user_id, new_location))
            conn.commit()
            messagebox.showinfo("Success", "Location added successfully!")
            self.show_change_location()  # Refresh the change location screen
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def remove_location(self, location):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('DELETE FROM user_locations WHERE user_id = %s AND location = %s', (self.user_id, location))
            conn.commit()
            messagebox.showinfo("Success", "Location removed successfully!")
            self.show_change_location()  # Refresh the change location screen
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def manage_card_details(self):
        self.clear_frame()
        Label(self.root, text="Manage Card Details", font=("Arial", 18)).pack(pady=10)

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM card_details WHERE user_id = %s', (self.user_id,))
        card_details = cursor.fetchall()
        conn.close()

        if not card_details:
            Label(self.root, text="No card details found.").pack()
        else:
            for card in card_details:
                card_frame = Frame(self.root)
                card_frame.pack()

                Label(card_frame, text=f"Card Number: {card[2]}, Expiry Date: {card[3]}, CVV: {card[4]}").pack(side="left")
                Button(card_frame, text="Remove", command=lambda card_id=card[0]: self.remove_card(card_id)).pack(side="left")

        Button(self.root, text="Add New Card", command=self.show_add_card_window).pack(pady=10)
        Button(self.root, text="Back", command=self.show_main_menu).pack()

    def remove_card(self, card_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('DELETE FROM card_details WHERE card_id = %s', (card_id,))
            conn.commit()
            messagebox.showinfo("Success", "Card details removed successfully!")
            self.manage_card_details()
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def show_add_card_window(self):
        # Create a new window for adding card details
        add_card_window = Toplevel(self.root)
        add_card_window.title("Add Card Details")
        add_card_window.geometry("300x200")

        Label(add_card_window, text="Card Number:").pack()
        card_number_entry = Entry(add_card_window)
        card_number_entry.pack()

        Label(add_card_window, text="Expiry Date (MM/YY):").pack()
        expiry_date_entry = Entry(add_card_window)
        expiry_date_entry.pack()

        Label(add_card_window, text="CVV:").pack()
        cvv_entry = Entry(add_card_window)
        cvv_entry.pack()

        def on_add_card():
            card_number = card_number_entry.get()
            expiry_date = expiry_date_entry.get()
            cvv = cvv_entry.get()

            if not card_number or not expiry_date or not cvv:
                messagebox.showerror("Error", "Please enter all card details.")
                return

            conn = get_db_connection()
            cursor = conn.cursor()
            try:
                cursor.execute('''
                    INSERT INTO card_details (user_id, card_number, expiry_date, cvv)
                    VALUES (%s, %s, %s, %s)
                ''', (self.user_id, card_number, expiry_date, cvv))
                conn.commit()
                messagebox.showinfo("Success", "Card details added successfully!")
                add_card_window.destroy()
                self.manage_card_details()
            except mysql.connector.Error as err:
                messagebox.showerror("Error", f"Error: {err}")
            finally:
                conn.close()

        Button(add_card_window, text="Add Card", command=on_add_card).pack(pady=10)

    def view_restaurants(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM restaurants')
        restaurants = cursor.fetchall()
        conn.close()

        self.clear_frame()
        Label(self.root, text="Restaurants", font=("Arial", 18)).pack(pady=10)

        if not restaurants:
            Label(self.root, text="No restaurants found.").pack()
        else:
            canvas = Canvas(self.root)
            scrollbar = Scrollbar(self.root, orient="vertical", command=canvas.yview)
            scrollable_frame = Frame(canvas)

            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(
                    scrollregion=canvas.bbox("all")
                )
            )

            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)

            for restaurant in restaurants:
                Button(scrollable_frame, text=f"{restaurant[1]} - {restaurant[3]}", 
                      command=lambda r=restaurant: self.view_restaurant_menu(r[0])).pack()

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

        Button(self.root, text="Back", command=self.show_main_menu).pack()

    def view_restaurant_menu(self, restaurant_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM menu WHERE restaurant_id = %s', (restaurant_id,))
        menu_items = cursor.fetchall()
        conn.close()

        self.clear_frame()
        Label(self.root, text="Menu", font=("Arial", 18)).pack(pady=10)

        if not menu_items:
            Label(self.root, text="No menu items found for this restaurant.").pack()
        else:
            canvas = Canvas(self.root)
            scrollbar = Scrollbar(self.root, orient="vertical", command=canvas.yview)
            scrollable_frame = Frame(canvas)

            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(
                    scrollregion=canvas.bbox("all")
                )
            )

            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)

            for item in menu_items:
                item_frame = Frame(scrollable_frame)
                item_frame.pack()

                Label(item_frame, text=f"ID: {item[0]}, Name: {item[2]}, Price: £{item[3]:.2f}").pack(side="left")

                quantity = IntVar(value=1)
                Spinbox(item_frame, from_=1, to=10, textvariable=quantity, width=5).pack(side="left")

                Button(item_frame, text="Add to Basket", 
                       command=lambda i=item[0], q=quantity: self.add_to_basket(i, q.get())).pack(side="left")

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

        Button(self.root, text="View Basket", command=self.view_basket).pack(pady=10)
        Button(self.root, text="Back", command=self.view_restaurants).pack()

    def add_to_basket(self, item_id, quantity):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('INSERT INTO basket (user_id, item_id, quantity) VALUES (%s, %s, %s)',
                           (self.user_id, item_id, quantity))
            conn.commit()
            messagebox.showinfo("Success", "Item added to basket!")
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def view_basket(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT basket.basket_id, menu.item_name, menu.price, basket.quantity
            FROM basket
            JOIN menu ON basket.item_id = menu.item_id
            WHERE basket.user_id = %s
        ''', (self.user_id,))
        basket_items = cursor.fetchall()
        conn.close()

        self.clear_frame()
        Label(self.root, text="Your Basket", font=("Arial", 18)).pack(pady=10)

        if not basket_items:
            Label(self.root, text="Your basket is empty.").pack()
        else:
            total_price = 0
            canvas = Canvas(self.root)
            scrollbar = Scrollbar(self.root, orient="vertical", command=canvas.yview)
            scrollable_frame = Frame(canvas)

            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(
                    scrollregion=canvas.bbox("all")
                )
            )

            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)

            for item in basket_items:
                item_frame = Frame(scrollable_frame)
                item_frame.pack()

                item_total = item[2] * item[3]
                total_price += item_total
                Label(item_frame, text=f"{item[1]} - £{item[2]:.2f} x {item[3]} = £{item_total:.2f}").pack(side="left")

                Button(item_frame, text="Remove", 
                       command=lambda b=item[0]: self.remove_from_basket(b)).pack(side="left")

                Button(item_frame, text="+", 
                       command=lambda b=item[0]: self.update_basket_quantity(b, 1)).pack(side="left")
                Button(item_frame, text="-", 
                       command=lambda b=item[0]: self.update_basket_quantity(b, -1)).pack(side="left")

            Label(scrollable_frame, text=f"Total: £{total_price:.2f}").pack()
            Button(scrollable_frame, text="Place Order", command=self.place_order).pack(pady=10)

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

        Button(self.root, text="Back", command=self.show_main_menu).pack()

    def update_basket_quantity(self, basket_id, delta):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('SELECT quantity FROM basket WHERE basket_id = %s', (basket_id,))
            current_quantity = cursor.fetchone()[0]
            new_quantity = current_quantity + delta

            if new_quantity <= 0:
                cursor.execute('DELETE FROM basket WHERE basket_id = %s', (basket_id,))
            else:
                cursor.execute('UPDATE basket SET quantity = %s WHERE basket_id = %s', (new_quantity, basket_id))

            conn.commit()
            self.view_basket()
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def remove_from_basket(self, basket_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('DELETE FROM basket WHERE basket_id = %s', (basket_id,))
            conn.commit()
            messagebox.showinfo("Success", "Item removed from basket!")
            self.view_basket()
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def place_order(self):
        self.clear_frame()
        Label(self.root, text="Place Order", font=("Arial", 18)).pack(pady=10)

        # Fetch saved locations
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT location FROM user_locations WHERE user_id = %s', (self.user_id,))
        saved_locations = cursor.fetchall()
        conn.close()

        # Display saved locations
        if saved_locations:
            Label(self.root, text="Select Delivery Location:").pack()
            self.selected_location = StringVar(value=saved_locations[0][0])
            for location in saved_locations:
                Radiobutton(self.root, text=location[0], variable=self.selected_location, value=location[0]).pack()

        # Button to add a new location
        Button(self.root, text="Add New Location", command=self.add_new_location).pack(pady=5)

        # Fetch saved card details
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM card_details WHERE user_id = %s', (self.user_id,))
        card_details = cursor.fetchall()
        conn.close()

        # Display saved card details
        if card_details:
            Label(self.root, text="Select Payment Method:").pack()
            self.selected_card = IntVar(value=card_details[0][0])
            for card in card_details:
                Radiobutton(self.root, text=f"Card ending with {card[2][-4:]}", variable=self.selected_card, value=card[0]).pack()

        # Button to add a new card
        Button(self.root, text="Add New Card", command=self.show_add_card_window).pack(pady=5)

        Button(self.root, text="Place Order", command=self.confirm_order).pack(pady=10)
        Button(self.root, text="Back", command=self.view_basket).pack()

    def add_new_location(self):
        new_location = simpledialog.askstring("New Location", "Enter new delivery location:")
        if new_location:
            conn = get_db_connection()
            cursor = conn.cursor()
            try:
                cursor.execute('INSERT INTO user_locations (user_id, location) VALUES (%s, %s)', (self.user_id, new_location))
                conn.commit()
                messagebox.showinfo("Success", "New location added successfully!")
                self.place_order()  # Refresh the place order screen
            except mysql.connector.Error as err:
                messagebox.showerror("Error", f"Error: {err}")
            finally:
                conn.close()

    def confirm_order(self):
        delivery_location = self.selected_location.get()
        card_id = self.selected_card.get()

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Move items from basket to orders
            cursor.execute('''
                INSERT INTO orders (user_id, restaurant_id, item_id, quantity, total_price, delivery_location, payment_type)
                SELECT b.user_id, m.restaurant_id, b.item_id, b.quantity, m.price * b.quantity, %s, 'Online Payment'
                FROM basket b
                JOIN menu m ON b.item_id = m.item_id
                WHERE b.user_id = %s
            ''', (delivery_location, self.user_id))
            # Clear the basket
            cursor.execute('DELETE FROM basket WHERE user_id = %s', (self.user_id,))
            conn.commit()
            messagebox.showinfo("Success", "Order placed successfully!")
            self.show_view_orders()
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def show_view_orders(self):
        self.clear_frame()
        Label(self.root, text="Your Orders", font=("Arial", 18)).pack(pady=10)

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT orders.order_id, restaurants.name, menu.item_name, orders.quantity, orders.total_price, orders.order_date
            FROM orders
            JOIN restaurants ON orders.restaurant_id = restaurants.restaurant_id
            JOIN menu ON orders.item_id = menu.item_id
            WHERE orders.user_id = %s
        ''', (self.user_id,))
        orders = cursor.fetchall()
        conn.close()

        if not orders:
            Label(self.root, text="No orders found.").pack()
        else:
            canvas = Canvas(self.root)
            scrollbar = Scrollbar(self.root, orient="vertical", command=canvas.yview)
            scrollable_frame = Frame(canvas)

            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(
                    scrollregion=canvas.bbox("all")
                )
            )

            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)

            self.selected_orders = []

            for order in orders:
                order_frame = Frame(scrollable_frame)
                order_frame.pack()

                Label(order_frame, text=f"Order ID: {order[0]}, Restaurant: {order[1]}, Item: {order[2]}, Quantity: {order[3]}, Total: £{order[4]:.2f}, Date: {order[5]}").pack(side="left")

                var = IntVar()
                Checkbutton(order_frame, variable=var, command=lambda o=order[0], v=var: self.toggle_order_selection(o, v)).pack(side="left")

            Button(scrollable_frame, text="Cancel Selected", command=self.cancel_selected_orders).pack(pady=10)
            Button(scrollable_frame, text="Cancel All", command=self.cancel_all_orders).pack(pady=10)

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

        Button(self.root, text="Back", command=self.show_main_menu).pack()

    def toggle_order_selection(self, order_id, var):
        if var.get() == 1:
            self.selected_orders.append(order_id)
        else:
            self.selected_orders.remove(order_id)

    def cancel_selected_orders(self):
        if not self.selected_orders:
            messagebox.showerror("Error", "No orders selected.")
            return

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            for order_id in self.selected_orders:
                cursor.execute('DELETE FROM orders WHERE order_id = %s', (order_id,))
            conn.commit()
            messagebox.showinfo("Success", "Selected orders canceled. Refund will be processed within a minute.")
            self.show_view_orders()
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def cancel_all_orders(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('DELETE FROM orders WHERE user_id = %s', (self.user_id,))
            conn.commit()
            messagebox.showinfo("Success", "All orders canceled. Refund will be processed within a minute.")
            self.show_view_orders()
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def logout(self):
        self.user_id = None
        messagebox.showinfo("Success", "Logged out successfully!")
        self.show_main_menu()

# Main Application
if __name__ == "__main__":
    initialize_database()
    root = Tk()
    app = FoodDeliveryApp(root)
    root.mainloop()
