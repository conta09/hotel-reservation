from db_connection import get_connection
from customers import add_customer, delete_customer, get_customers, update_customer

connection = get_connection()

if connection:
    while True:
        print("\nCustomer menu")
        print("1. View customers")
        print("2. Insert customer")
        print("3. Update customer")
        print("4. Delete customer")
        print("5. Exit")
        choice = input("Choose an option: ")

        if choice == "1":
            customers = get_customers(connection)
            print("ID | First name | Last name | Email | Phone")
            for customer in customers:
                print(" | ".join(str(value) for value in customer))
            if not customers:
                print("No customers found.")
        elif choice == "2":
            first_name = input("First name: ")
            last_name = input("Last name: ")
            email = input("Email: ")
            phone = input("Phone: ")
            add_customer(connection, first_name, last_name, email, phone)
            print("Customer added.")
        elif choice == "3":
            customer_id = int(input("Customer ID: "))
            first_name = input("New first name: ")
            last_name = input("New last name: ")
            email = input("New email: ")
            phone = input("New phone: ")
            if update_customer(
                connection, customer_id, first_name, last_name, email, phone
            ):
                print("Customer updated.")
            else:
                print("No customer found with that ID.")
        elif choice == "4":
            customer_id = int(input("Customer ID: "))
            if input("Confirm delete? (y/n): ").lower() == "y":
                if delete_customer(connection, customer_id):
                    print("Customer deleted.")
                else:
                    print("No customer found with that ID.")
            else:
                print("Delete cancelled.")
        elif choice == "5":
            break
        else:
            print("Invalid option.")

    connection.close()
else:
    print("Could not connect to database.")
