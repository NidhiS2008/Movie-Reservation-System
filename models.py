from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


# MOVIE

class Movie(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    title = db.Column(
        db.String(200),
        nullable=False
    )

    genre = db.Column(
        db.String(100),
        nullable=False
    )

    duration = db.Column(
        db.Integer,
        nullable=False
    )

    showtimes = db.relationship(
        "Showtime",
        backref="movie",
        lazy=True,
        cascade="all, delete-orphan"
    )


# SHOWTIME

class Showtime(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    movie_id = db.Column(
        db.Integer,
        db.ForeignKey("movie.id"),
        nullable=False
    )

    screen_name = db.Column(
        db.String(100),
        nullable=False
    )

    time_slot = db.Column(
        db.String(50),
        nullable=False
    )

    bookings = db.relationship(
        "Booking",
        backref="showtime",
        lazy=True,
        cascade="all, delete-orphan"
    )


# USER

class User(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    username = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(200),
        nullable=False
    )

    password_hash = db.Column(
        db.String(200),
        nullable=False
    )

    bookings = db.relationship(
        "Booking",
        backref="user",
        lazy=True
    )


# BOOKING

class Booking(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    show_id = db.Column(
        db.Integer,
        db.ForeignKey("showtime.id"),
        nullable=False
    )

    seat_number = db.Column(
        db.String(20),
        nullable=False
    )

    status = db.Column(
        db.String(50),
        default="Confirmed"
    )