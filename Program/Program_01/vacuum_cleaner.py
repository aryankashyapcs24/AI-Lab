"""Choose a reflex action in a two-room vacuum environment."""


def choose_action(room, status):
    room = room.strip().upper().removeprefix("ROOM ").strip()
    status = status.strip().lower()
    if room not in ("A", "B"):
        raise ValueError("Location must be Room A or Room B.")
    if status not in ("clean", "dirty"):
        raise ValueError("Status must be Clean or Dirty.")
    if status == "dirty":
        return "Suck"
    return "Move Right" if room == "A" else "Move Left"


def main():
    room = input("Current location (A/B): ")
    status = input("Room status (Clean/Dirty): ")
    try:
        print("Action:", choose_action(room, status))
    except ValueError as error:
        print(error)


if __name__ == "__main__":
    main()
