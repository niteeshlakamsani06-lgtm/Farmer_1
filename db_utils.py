import sqlite3

DB_FILE = "Rice_mill.db"
def create_database():
    """Creates the database and slips table if not exists."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS slips (
            slip_id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            miller_name              TEXT,
            customer_name            TEXT,
            rst_no                   TEXT,
            bags                     INTEGER,
            net_weight_kg            REAL,
            vehicle_no               TEXT,
            moisture                 TEXT,
            type_of_grains           TEXT,
            miller_price             REAL,
            farmer_price             REAL,
            moisture_cutting         REAL,
            final_paddy_weight_kg    REAL,
            bags_75kg                REAL,
            mill_amount              REAL,
            final_mc_amount_miller   REAL,
            farmer_amount            REAL,
            final_mc_amount_farmer   REAL,
            note                     TEXT,
            phone_number             TEXT,
            aadhaar                  TEXT,
            commission               REAL,
            ikp_bags_equivalent      REAL
        )
    ''')
    conn.commit()
    conn.close()



def insert_slip(data):
    """Insert a new record into the slips table.

    Expects a dict with all required keys (matching those above).
    """
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO slips (
            miller_name, customer_name, rst_no, bags, net_weight_kg,
            vehicle_no, moisture, type_of_grains, miller_price, farmer_price,
            moisture_cutting, final_paddy_weight_kg, bags_75kg, mill_amount,
            final_mc_amount_miller, farmer_amount, final_mc_amount_farmer, note,
            phone_number, aadhaar, commission, ikp_bags_equivalent
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data.get("miller_name"),
        data.get("customer_name"),
        data.get("rst_no"),
        data.get("bags"),
        data.get("net_weight_kg"),
        data.get("vehicle_no"),
        data.get("moisture"),
        data.get("type_of_grains"),
        data.get("miller_price"),
        data.get("farmer_price"),
        data.get("moisture_cutting"),
        data.get("final_paddy_weight_kg"),
        data.get("bags_75kg"),
        data.get("mill_amount"),
        data.get("final_mc_amount_miller"),
        data.get("farmer_amount"),
        data.get("final_mc_amount_farmer"),
        data.get("note"),
        data.get("phone_number"),
        data.get("aadhaar"),
        data.get("commission"),
        data.get("ikp_bags_equivalent")
    ))
    conn.commit()
    conn.close()


def get_all_slips():
    """Fetch all slip records as list of dicts."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM slips ORDER BY slip_id DESC')
    rows = cursor.fetchall()
    colnames = [d[0] for d in cursor.description]
    conn.close()
    return [dict(zip(colnames, row)) for row in rows]

# Example/test usage: Uncomment this block to run directly and test table creation!
# if __name__ == '__main__':
#     create_database()
#     print("Table created.")
