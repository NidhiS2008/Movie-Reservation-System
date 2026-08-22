from flask import Flask, render_template, request, redirect, url_for, flash
from flask_socketio import SocketIO, emit

from models import db, Movie, Showtime, Booking, User


app = Flask(__name__)

# DATABASE CONFIGURATION

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///cinema.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

app.secret_key = "cinebook-secret-key"

# CONNECT DATABASE

db.init_app(app)

# SOCKET.IO

socketio = SocketIO(
    app,
    cors_allowed_origins="*"
)



# HOME PAGE


@app.route("/")
def home():

    movies = Movie.query.all()

    return render_template(
        "index.html",
        movies=movies
    )


# BOOKING PAGE


@app.route("/book/<int:movie_id>")
def book(movie_id):

    movie = Movie.query.get_or_404(movie_id)

    # Get all showtimes for this movie
    showtimes = Showtime.query.filter_by(
        movie_id=movie.id
    ).all()

    return render_template(
        "booking.html",
        movie=movie,
        showtimes=showtimes
    )

# GET BOOKED SEATS

@app.route("/api/booked-seats/<int:show_id>")
def booked_seats(show_id):

    bookings = Booking.query.filter_by(
        show_id=show_id
    ).all()

    seats = [
        booking.seat_number
        for booking in bookings
    ]

    return {
        "booked_seats": seats
    }

# CONFIRM BOOKING

@app.route("/confirm-booking", methods=["POST"])
def confirm_booking():

    show_id = request.form.get("show_id")

    seats = request.form.getlist("seats")


    # Check showtime
    if not show_id:

        flash("Please select a showtime.")

        return redirect(
            url_for("home")
        )


    # Check seats
    if not seats:

        flash("Please select at least one seat.")

        return redirect(
            url_for("home")
        )


    # Find selected showtime
    showtime = Showtime.query.get_or_404(
        int(show_id)
    )


    # CREATE DEMO USER

    user = User.query.first()


    if user is None:

        user = User(
            username="demo_user",
            email="demo@example.com",
            password_hash="demo_password"
        )

        db.session.add(user)

        db.session.commit()


    # CHECK WHETHER SEATS ARE ALREADY BOOKED

    booked_seats = []


    for seat in seats:

        existing_booking = Booking.query.filter_by(
            show_id=showtime.id,
            seat_number=seat
        ).first()


        if existing_booking:

            booked_seats.append(seat)


    # If any selected seat is already booked
    if booked_seats:

        flash(
            "These seats are already booked: "
            + ", ".join(booked_seats)
        )

        return redirect(
            url_for(
                "book",
                movie_id=showtime.movie_id
            )
        )

    # SAVE BOOKINGS

    for seat in seats:

        booking = Booking(

            user_id=user.id,

            show_id=showtime.id,

            seat_number=seat,

            status="Confirmed"

        )

        db.session.add(booking)


    db.session.commit()

    # BOOKING CONFIRMATION PAGE

    return render_template(

        "confirmation.html",

        movie=showtime.movie,

        showtime=showtime,

        seats=seats,

        username=user.username

    )

# REAL-TIME SEAT LOCKING

@socketio.on("select_seat")
def handle_seat_selection(data):

    seat_id = data.get("seat_id")

    show_id = data.get("show_id")

    user_session = data.get("user")


    emit(

        "update_seat_status",

        {

            "seat_id": seat_id,

            "show_id": show_id,

            "status": "locked",

            "user": user_session

        },

        broadcast=True,

        include_self=False

    )

# CREATE DATABASE

with app.app_context():

    db.create_all()

    # ADD SAMPLE MOVIES

    if Movie.query.count() == 0:

        movie1 = Movie(

            title="Avengers: Endgame",

            genre="Action",

            duration=181

        )


        movie2 = Movie(

            title="Inception",

            genre="Sci-Fi",

            duration=148

        )


        movie3 = Movie(

            title="Interstellar",

            genre="Science Fiction",

            duration=169

        )


        movie4 = Movie(

            title="The Dark Knight",

            genre="Action",

            duration=152

        )


        db.session.add_all([

            movie1,

            movie2,

            movie3,

            movie4

        ])


        db.session.commit()

    # ADD SAMPLE SHOWTIMES

    if Showtime.query.count() == 0:

        movies = Movie.query.all()


        for movie in movies:

            show1 = Showtime(

                movie_id=movie.id,

                screen_name="Screen 1",

                time_slot="10:00 AM"

            )


            show2 = Showtime(

                movie_id=movie.id,

                screen_name="Screen 2",

                time_slot="02:00 PM"

            )


            show3 = Showtime(

                movie_id=movie.id,

                screen_name="Screen 1",

                time_slot="06:00 PM"

            )


            show4 = Showtime(

                movie_id=movie.id,

                screen_name="Screen 3",

                time_slot="09:30 PM"

            )


            db.session.add_all([

                show1,

                show2,

                show3,

                show4

            ])


        db.session.commit()

# RUN APPLICATION

if __name__ == "__main__":

    socketio.run(

        app,

        debug=True

    )