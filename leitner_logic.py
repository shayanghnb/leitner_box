import os
import random
from datetime import datetime, timedelta
from database import Session
from models import Card


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def get_session():
    return Session()


def show_box(user_id):
    clear_screen()
    session = get_session()
    try:
        for slot in range(1, 7):
            count = session.query(Card).filter(Card.user_id == user_id, Card.slot_number == slot).count()
            print(f"Slot {slot} -> CARDS: {count}")

        slot_choice = input("Select slot (0 to exit): ")
        if slot_choice == "0":
            return

        cards = session.query(Card).filter(Card.user_id == user_id, Card.slot_number == int(slot_choice)).all()

        clear_screen()
        print(f"=== SLOT {slot_choice} CARDS ===")

        for i, card in enumerate(cards, start=1):
            print(f"[{i}] {card.question} :: {card.answer}")

        input("PRESS ENTER TO RETURN")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        session.close()


def add_card(user_id):
    clear_screen()
    card_input = input("ENTER CARD (Question :: Answer): ")

    if "::" not in card_input:
        input("INVALID FORMAT. PRESS ENTER..")
        return

    question, answer = card_input.split("::", 1)

    session = get_session()
    try:
        new_card = Card(
            user_id=user_id,
            question=question.strip(),
            answer=answer.strip(),
            slot_number=1,
            created_at=datetime.now(),
            last_review_date=datetime.now(),
            next_review_date=datetime.now() + timedelta(days=1)
        )
        session.add(new_card)
        session.commit()
        input("CARD ADDED SUCCESSFULLY. PRESS ENTER!!")
    except Exception as e:
        session.rollback()
        print(f"Error: {e}")
        input("Error adding card...")
    finally:
        session.close()


def modify_card(user_id):
    clear_screen()
    slot = input("Select slot: ")

    session = get_session()
    try:
        cards = session.query(Card).filter(Card.user_id == user_id, Card.slot_number == int(slot)).all()

        if not cards:
            input("No cards found. Press Enter...")
            return

        for i, card in enumerate(cards, start=1):
            print(f"{i}) {card.question} :: {card.answer}")

        try:
            index = int(input("Select card number: ")) - 1
            selected_card = cards[index]
        except (ValueError, IndexError):
            input("Invalid selection.")
            return

        action = input("Delete (D) or Edit (E): ").lower()

        if action == "d":
            session.delete(selected_card)
            print("Card Deleted.")
        elif action == "e":
            new_data = input("Enter new Question :: Answer: ")
            if "::" in new_data:
                q, a = new_data.split("::", 1)
                selected_card.question = q.strip()
                selected_card.answer = a.strip()
                print("Card Updated.")
            else:
                print("Invalid format.")

        session.commit()
    except Exception as e:
        session.rollback()
        print(f"Error: {e}")
    finally:
        session.close()
        input("Operation completed. Press Enter...")


def review_cards(user_id):
    clear_screen()
    try:
        slot = int(input("Select slot to review: "))
    except ValueError:
        return

    session = get_session()
    try:
        cards = session.query(Card).filter(Card.user_id == user_id, Card.slot_number == slot).all()

        if not cards:
            input("No cards to review in this slot. Press Enter...")
            return

        card = random.choice(cards)

        clear_screen()
        print("Question:")
        print(card.question)

        input("PRESS ENTER TO REVEAL ANSWER...")

        print("ANSWER:")
        print(card.answer)

        learned = input("Did you learn it? (y/n): ").lower()

        days_map = {1: 1, 2: 3, 3: 7, 4: 14, 5: 30}

        if learned == "y":
            if card.slot_number < 6:
                card.slot_number += 1
                days_to_add = days_map.get(card.slot_number, 0)
                card.next_review_date = datetime.now() + timedelta(days=days_to_add)

        elif learned == "n":
            time_diff = (datetime.now() - card.last_review_date).days
            if time_diff > 2 and card.slot_number > 1:
                card.slot_number -= 1

        card.last_review_date = datetime.now()
        session.commit()
        input("REVIEW FINISHED. PRESS ENTER...")

    except Exception as e:
        session.rollback()
        print(f"Error: {e}")
    finally:
        session.close()