from flask import (
    Flask,
    render_template,
    request,
    jsonify
)

from database import (
    save_order,
    get_orders,
    get_order,
    update_order_status,
    save_feedback
)


# =========================================================
# FLASK APP
# =========================================================

app = Flask(__name__)


# =========================================================
# HOME PAGE
# =========================================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# =========================================================
# ADMIN ORDERS PAGE
# =========================================================

@app.route("/orders-page")
def orders_page():

    return render_template(
        "orders.html"
    )


# =========================================================
# GET ALL ORDERS
# =========================================================

@app.route(
    "/orders",
    methods=["GET"]
)
def orders():

    try:

        all_orders = get_orders()


        return jsonify({

            "success": True,

            "orders": all_orders

        })


    except Exception as e:

        print(
            "GET ORDERS ERROR:",
            e
        )


        return jsonify({

            "success": False,

            "message": str(e)

        }), 500


# =========================================================
# PLACE ORDER
# =========================================================

@app.route(
    "/place_order",
    methods=["POST"]
)
def place_order():

    try:

        data = request.get_json()


        if not data:

            return jsonify({

                "success": False,

                "message":
                "No data received."

            }), 400


        customer_name = str(
            data.get(
                "customer_name",
                ""
            )
        ).strip()


        table_number = str(
            data.get(
                "table_number",
                ""
            )
        ).strip()


        items = data.get(
            "items",
            []
        )


        total_amount = data.get(
            "total_amount",
            0
        )


        # -------------------------------------------------
        # VALIDATION
        # -------------------------------------------------

        if not customer_name:

            return jsonify({

                "success": False,

                "message":
                "Please enter customer name."

            }), 400


        if not table_number:

            return jsonify({

                "success": False,

                "message":
                "Please enter table number."

            }), 400


        if not items:

            return jsonify({

                "success": False,

                "message":
                "Cart is empty."

            }), 400


        try:

            total_amount = float(
                total_amount
            )

        except:

            return jsonify({

                "success": False,

                "message":
                "Invalid total amount."

            }), 400


        # -------------------------------------------------
        # SAVE ORDER
        # -------------------------------------------------

        order_id = save_order(

            customer_name,

            table_number,

            items,

            total_amount

        )


        return jsonify({

            "success": True,

            "message":
            "Order placed successfully!",

            "order_id":
            order_id

        })


    except Exception as e:

        print(
            "PLACE ORDER ERROR:",
            e
        )


        return jsonify({

            "success": False,

            "message":
            "Server error: " + str(e)

        }), 500


# =========================================================
# SINGLE ORDER
# =========================================================

@app.route(
    "/order/<int:order_id>",
    methods=["GET"]
)
def single_order(order_id):

    try:

        order = get_order(
            order_id
        )


        if not order:

            return jsonify({

                "success": False,

                "message":
                "Order not found."

            }), 404


        return jsonify({

            "success": True,

            "order": order

        })


    except Exception as e:

        print(
            "SINGLE ORDER ERROR:",
            e
        )


        return jsonify({

            "success": False,

            "message":
            "Server error."

        }), 500


# =========================================================
# UPDATE ORDER STATUS
# =========================================================

@app.route(
    "/update_status",
    methods=["POST"]
)
def update_status():

    try:

        data = request.get_json()


        if not data:

            return jsonify({

                "success": False,

                "message":
                "No data received."

            }), 400


        order_id = data.get(
            "order_id"
        )


        status = data.get(
            "status"
        )


        allowed_status = [

            "Pending",

            "Preparing",

            "Ready",

            "Completed",

            "Cancelled"

        ]


        if status not in allowed_status:

            return jsonify({

                "success": False,

                "message":
                "Invalid status."

            }), 400


        updated = update_order_status(

            order_id,

            status

        )


        if not updated:

            return jsonify({

                "success": False,

                "message":
                "Order not found."

            }), 404


        return jsonify({

            "success": True,

            "message":
            "Order status updated."

        })


    except Exception as e:

        print(
            "STATUS ERROR:",
            e
        )


        return jsonify({

            "success": False,

            "message":
            "Server error: " + str(e)

        }), 500


# =========================================================
# FEEDBACK
# =========================================================

@app.route(
    "/feedback",
    methods=["POST"]
)
def feedback():

    try:

        data = request.get_json()


        if not data:

            return jsonify({

                "success": False,

                "message":
                "No data received."

            }), 400


        order_id = data.get(
            "order_id"
        )


        rating = data.get(
            "rating"
        )


        feedback_text = data.get(
            "feedback_text",
            ""
        )


        if not rating:

            return jsonify({

                "success": False,

                "message":
                "Please give rating."

            }), 400


        try:

            rating = int(
                rating
            )

        except:

            return jsonify({

                "success": False,

                "message":
                "Invalid rating."

            }), 400


        if rating < 1 or rating > 5:

            return jsonify({

                "success": False,

                "message":
                "Rating must be between 1 and 5."

            }), 400


        save_feedback(

            order_id,

            rating,

            feedback_text

        )


        return jsonify({

            "success": True,

            "message":
            "Thank you for your feedback!"

        })


    except Exception as e:

        print(
            "FEEDBACK ERROR:",
            e
        )


        return jsonify({

            "success": False,

            "message":
            "Server error: " + str(e)

        }), 500


# =========================================================
# RUN SERVER
# =========================================================
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )