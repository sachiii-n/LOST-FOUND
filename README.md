# Lost & Found 🔍

A desktop application that helps a campus community report, browse, and reconnect with lost and found items. Built with **PyQt5** for the interface and a **SQLAlchemy**-backed database for storage, it lets users post an item as lost or found, search and filter the live listings, and view full details in a click.

## Features

- **Post an item** — Add a lost or found item with a title, description, status, location, and contact info through a simple popup form.
- **Live listings table** — All lost and found items are pulled straight from the database and shown in a searchable, filterable table.
- **Search & filter** — Search by title or location, and narrow results by category (Accessories, Bags, Cards, Electronics, Other) or status (Lost / Found).
- **Item details view** — Double-click any row to open a popup with the full details of that item.
- **Status colour-coding** — Lost items are flagged in orange, found items in green, for quick visual scanning.
- **Form validation** — Required fields are checked before an item is submitted, with clear error prompts for missing info.

## Tech Stack

- **Python 3**
- **PyQt5** — desktop GUI
- **SQLAlchemy** — database ORM (backend/operations layer)

## Project Structure

```
LOST-FOUND/
├── display.py          # Main application entry point — PyQt5 UI, table, dialogs
└── backend/
    └── operations.py   # Database operations (fetching, adding lost/found items)
```

## Getting Started

### Prerequisites

- Python 3.8+
- pip

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/sachiii-n/LOST-FOUND.git
   cd LOST-FOUND
   ```

2. Install the dependencies:
   ```bash
   pip install PyQt5 SQLAlchemy
   ```

3. Run the app:
   ```bash
   python display.py
   ```

## Usage

1. Launch the app — the main window opens with a live table of all lost and found items.
2. Use the **search bar** to look up an item by title or location.
3. Use the **category** and **status** dropdowns to narrow the list further.
4. Click **+ Post Item** to report something you've lost or found. Fill in the title, description, status, location, and contact info, then submit.
5. **Double-click** any row in the table to see full details for that item.

## Roadmap

- [ ] Photo upload and image-based matching between lost and found reports
- [ ] Notifications when a potential match is found
- [ ] Admin view for managing/removing resolved items

## Contributing

This started as a college mini project. Contributions, suggestions, and pull requests are welcome — feel free to open an issue to discuss what you'd like to change.

## License

No license has been specified yet for this project.
