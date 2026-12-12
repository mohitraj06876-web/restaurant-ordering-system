import sqlite3
import json
from datetime import datetime


DATABASE = "restaurant.db"


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_connection():

    conn = sqlite3.connect(
        DATABASE,
        timeout=30,
        check_same_thread=False
    )

    conn.row_factory = sqlite3.Row

    # Database locking कम करने के लिए
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=30000;")

    return conn


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

def init_database():

    conn = get_connection()
    cursor = conn.cursor()

    # -----------------------------------------------------
    # ORDERS TABLE
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            customer_name TEXT NOT NULL,

            table_number TEXT NOT NULL,

            items TEXT NOT NULL,

            total_amount REAL NOT NULL,

            status TEXT NOT NULL DEFAULT 'Pending',

            order_time TEXT NOT NULL,

            ready_time TEXT

        )
    """)

    # -----------------------------------------------------
    # FEEDBACK TABLE
    # -----------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            order_id INTEGER,

            rating INTEGER NOT NULL,

            feedback_text TEXT,

            created_at TEXT NOT NULL

        )
    """)

    conn.commit()


    # =====================================================
    # OLD DATABASE MIGRATION
    # =====================================================

    cursor.execute("PRAGMA table_info(orders)")

    columns = [
        row["name"]
        for row in cursor.fetchall()
    ]


    # -----------------------------------------------------
    # customer_name
    # -----------------------------------------------------

    if "customer_name" not in columns:

        cursor.execute("""
            ALTER TABLE orders
            ADD COLUMN customer_name TEXT
        """)


    # -----------------------------------------------------
    # table_number
    # -----------------------------------------------------

    if "table_number" not in columns:

        cursor.execute("""
            ALTER TABLE orders
            ADD COLUMN table_number TEXT
        """)


    # -----------------------------------------------------
    # items
    # -----------------------------------------------------

    if "items" not in columns:

        cursor.execute("""
            ALTER TABLE orders
            ADD COLUMN items TEXT
        """)


    # -----------------------------------------------------
    # total_amount
    # -----------------------------------------------------

    if "total_amount" not in columns:

        cursor.execute("""
            ALTER TABLE orders
            ADD COLUMN total_amount REAL DEFAULT 0
        """)


    # -----------------------------------------------------
    # status
    # -----------------------------------------------------

    if "status" not in columns:

        cursor.execute("""
            ALTER TABLE orders
            ADD COLUMN status TEXT DEFAULT 'Pending'
        """)


    # -----------------------------------------------------
    # order_time
    # -----------------------------------------------------

    if "order_time" not in columns:

        cursor.execute("""
            ALTER TABLE orders
            ADD COLUMN order_time TEXT
        """)


    # -----------------------------------------------------
    # ready_time
    # -----------------------------------------------------

    if "ready_time" not in columns:

        cursor.execute("""
            ALTER TABLE orders
            ADD COLUMN ready_time TEXT
        """)


    # -----------------------------------------------------
    # OLD NULL ORDER TIMES FIX
    # -----------------------------------------------------

    current_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute("""
        UPDATE orders
        SET order_time = ?
        WHERE order_time IS NULL
           OR order_time = ''
    """, (current_time,))


    # -----------------------------------------------------
    # OLD NULL STATUS FIX
    # -----------------------------------------------------

    cursor.execute("""
        UPDATE orders
        SET status = 'Pending'
        WHERE status IS NULL
           OR status = ''
    """)


    conn.commit()

    conn.close()


# =========================================================
# SAVE ORDER
# =========================================================

def save_order(
    customer_name,
    table_number,
    items,
    total_amount
):

    conn = get_connection()

    try:

        if isinstance(items, list):

            items = json.dumps(
                items,
                ensure_ascii=False
            )


        order_time = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )


        cursor = conn.cursor()


        cursor.execute("""
            INSERT INTO orders
            (
                customer_name,
                table_number,
                items,
                total_amount,
                status,
                order_time,
                ready_time
            )

            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (

            customer_name,

            table_number,

            items,

            total_amount,

            "Pending",

            order_time,

            None

        ))


        order_id = cursor.lastrowid

        conn.commit()

        return order_id


    finally:

        conn.close()


# =========================================================
# GET ALL ORDERS
# =========================================================

def get_orders():

    conn = get_connection()

    try:

        cursor = conn.cursor()


        cursor.execute("""
            SELECT
                id,
                customer_name,
                table_number,
                items,
                total_amount,
                status,
                order_time,
                ready_time
            FROM orders
            ORDER BY id DESC
        """)


        rows = cursor.fetchall()

        orders = []


        for row in rows:

            order = dict(row)


            try:

                order["items"] = json.loads(
                    order["items"]
                )

            except:

                pass


            orders.append(order)


        return orders


    finally:

        conn.close()


# =========================================================
# GET SINGLE ORDER
# =========================================================

def get_order(order_id):

    conn = get_connection()

    try:

        cursor = conn.cursor()


        cursor.execute("""
            SELECT
                id,
                customer_name,
                table_number,
                items,
                total_amount,
                status,
                order_time,
                ready_time
            FROM orders
            WHERE id = ?
        """, (order_id,))


        row = cursor.fetchone()


        if not row:

            return None


        order = dict(row)


        try:

            order["items"] = json.loads(
                order["items"]
            )

        except:

            pass


        return order


    finally:

        conn.close()


# =========================================================
# UPDATE ORDER STATUS
# =========================================================

def update_order_status(
    order_id,
    status
):

    conn = get_connection()

    try:

        cursor = conn.cursor()


        # Ready होने पर ready_time save होगा
        if status == "Ready":

            ready_time = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )


            cursor.execute("""
                UPDATE orders

                SET
                    status = ?,
                    ready_time = ?

                WHERE id = ?
            """, (

                status,

                ready_time,

                order_id

            ))


        else:

            cursor.execute("""
                UPDATE orders

                SET status = ?

                WHERE id = ?
            """, (

                status,

                order_id

            ))


        conn.commit()


        return cursor.rowcount > 0


    finally:

        conn.close()


# =========================================================
# SAVE FEEDBACK
# =========================================================

def save_feedback(
    order_id,
    rating,
    feedback_text
):

    conn = get_connection()

    try:

        created_at = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )


        cursor = conn.cursor()


        cursor.execute("""
            INSERT INTO feedback
            (
                order_id,
                rating,
                feedback_text,
                created_at
            )

            VALUES (?, ?, ?, ?)
        """, (

            order_id,

            rating,

            feedback_text

        ))


        conn.commit()


    finally:

        conn.close()


# =========================================================
# START DATABASE
# =========================================================

init_database()