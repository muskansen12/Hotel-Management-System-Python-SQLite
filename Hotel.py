import sqlite3
from datetime import datetime

# -------------------------------
# Database Setup
# -------------------------------
conn = sqlite3.connect('hotel.db')
cursor = conn.cursor()

# Create tables
cursor.execute('''
CREATE TABLE IF NOT EXISTS rooms (
    room_id INTEGER PRIMARY KEY,
    type TEXT,
    price_per_night REAL,
    available INTEGER
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS bookings (
    booking_id INTEGER PRIMARY KEY,
    guest_name TEXT,
    room_id INTEGER,
    check_in DATE,
    check_out DATE,
    total_bill REAL,
    FOREIGN KEY(room_id) REFERENCES rooms(room_id)
)
''')

conn.commit()


# -------------------------------
# Functions
# -------------------------------

def add_room():
    type_ = input("Enter room type (Single/Double/Deluxe): ")
    price = float(input("Enter price per night: "))
    cursor.execute("INSERT INTO rooms (type, price_per_night, available) VALUES (?, ?, 1)", (type_, price))
    conn.commit()
    print("Room added successfully!")

def view_rooms():
    cursor.execute("SELECT * FROM rooms")
    rooms = cursor.fetchall()
    print("\n--- Rooms ---")
    for room in rooms:
        status = "Available" if room[3] else "Booked"
        print(f"ID: {room[0]}, Type: {room[1]}, Price: {room[2]}, Status: {status}")
    print("-------------\n")

def book_room():
    guest = input("Enter guest name: ")
    view_rooms()
    room_id = int(input("Enter Room ID to book: "))

    # Check if room is available
    cursor.execute("SELECT available, price_per_night FROM rooms WHERE room_id=?", (room_id,))
    room = cursor.fetchone()
    if not room:
        print("Invalid room ID!")
        return
    if room[0] == 0:
        print("Room not available!")
        return

    check_in = input("Enter check-in date (YYYY-MM-DD): ")
    check_out = input("Enter check-out date (YYYY-MM-DD): ")

    # Calculate total bill
    date_format = "%Y-%m-%d"
    days = (datetime.strptime(check_out, date_format) - datetime.strptime(check_in, date_format)).days
    total_bill = days * room[1]

    # Insert booking
    cursor.execute('''INSERT INTO bookings (guest_name, room_id, check_in, check_out, total_bill)
                      VALUES (?, ?, ?, ?, ?)''', (guest, room_id, check_in, check_out, total_bill))
    cursor.execute("UPDATE rooms SET available=0 WHERE room_id=?", (room_id,))
    conn.commit()
    print(f"Room booked successfully! Total bill: ${total_bill}")

def check_out():
    booking_id = int(input("Enter booking ID for check-out: "))
    cursor.execute("SELECT room_id, total_bill FROM bookings WHERE booking_id=?", (booking_id,))
    booking = cursor.fetchone()
    if not booking:
        print("Invalid booking ID!")
        return

    room_id, total_bill = booking
    cursor.execute("UPDATE rooms SET available=1 WHERE room_id=?", (room_id,))
    cursor.execute("DELETE FROM bookings WHERE booking_id=?", (booking_id,))
    conn.commit()
    print(f"Checked out successfully! Total bill was: ${total_bill}")


def view_bookings():
    cursor.execute('''
    SELECT b.booking_id, b.guest_name, r.type, b.check_in, b.check_out, b.total_bill
    FROM bookings b JOIN rooms r ON b.room_id = r.room_id
    ''')
    bookings = cursor.fetchall()
    print("\n--- Bookings ---")
    for b in bookings:
        print(f"Booking ID: {b[0]}, Guest: {b[1]}, Room Type: {b[2]}, Check-in: {b[3]}, Check-out: {b[4]}, Bill: ${b[5]}")
    print("----------------\n")


# -------------------------------
# CLI Menu
# -------------------------------
def menu():
    while True:
        print("1. Add Room")
        print("2. View Rooms")
        print("3. Book Room")
        print("4. View Bookings")
        print("5. Check-out")
        print("6. Exit")
        choice = input("Enter your choice: ")

        if choice == '1':
            add_room()
        elif choice == '2':
            view_rooms()
        elif choice == '3':
            book_room()
        elif choice == '4':
            view_bookings()
        elif choice == '5':
            check_out()
        elif choice == '6':
            print("Exiting...")
            break
        else:
            print("Invalid choice! Try again.")


if __name__ == "__main__":
    menu()
