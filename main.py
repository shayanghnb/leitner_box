import time
import os
import getpass
from database import Session
from models import User, Card
from datetime import datetime
from leitner_logic import show_box, add_card, modify_card, review_cards

current_user_id = None


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def get_session():
    return Session()


def register():
    session = get_session()
    try:
        while True:
            username = input("Please enter your username to register: ").lower()
            existing_user = session.query(User).filter(User.username == username).first()
            if existing_user:
                print("Username already exists! Please choose a different one.")
                continue
            else:
                break

        while True:
            password = input("please enter your password: ")
            confirm_password = input("Please confirm your password: ")
            if password != confirm_password:
                print("Passwords do not match! Try again.")
            else:
                break

        new_user = User(username=username, password=password)
        session.add(new_user)
        session.flush()

        first_card = Card(
            user_id=new_user.id,
            question="Main Box",
            answer="Your first box",
            created_at=datetime.now()
        )
        session.add(first_card)
        session.commit()

        print("User registered successfully!")
    except Exception as e:
        session.rollback()
        print(f"Registration failed: {e}")
    finally:
        session.close()

    time.sleep(2)
    clear_screen()


def dashboard():
    global current_user_id
    while True:
        clear_screen()
        print("\n--- User Dashboard ---")
        print("1. Show Box")
        print("2. Add Card")
        print("3. Modify Card")
        print("4. Review Cards")
        print("5. Logout")

        choice = input("Enter your choice: ")

        if choice == "1":
            show_box(current_user_id)
        elif choice == "2":
            add_card(current_user_id)
        elif choice == "3":
            modify_card(current_user_id)
        elif choice == "4":
            review_cards(current_user_id)
        elif choice == "5":
            current_user_id = None
            print("Logging out...")
            time.sleep(1)
            return
        else:
            print("Invalid choice!")
            time.sleep(1)


def login():
    global current_user_id

    username = input("Please enter your username: ").lower()
    password = input("please enter your password: ")

    session = get_session()
    try:
        user = session.query(User).filter(User.username == username, User.password == password).first()

        if user:
            current_user_id = user.id
            print(f"Welcome back, {user.username}!")
            time.sleep(2)
            dashboard()
        else:
            print("Username or password is invalid!")
            time.sleep(2)
    except Exception as e:
        session.rollback()
        print(f"Login error: {e}")
    finally:
        session.close()


def menu():
    while True:
        clear_screen()
        print("\n--- Welcome To Login Panel ---")
        print("1. Register")
        print("2. Login")
        print("3. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            register()
        elif choice == "2":
            login()
        elif choice == "3":
            print("Have a Good Time :)")
            exit()
        else:
            print("Invalid choice!")
            time.sleep(1)


if __name__ == "__main__":
    menu()