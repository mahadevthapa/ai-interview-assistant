
import json
from datetime import date, datetime, time
from typing import Any, Dict

from email_validator import EmailNotValidError, validate_email
from groq import Groq
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.database_models import InterviewBooking
from app.services.memory_service import memory_service


class BookingService:

    REQUIRED_FIELDS = [
        "name",
        "email",
        "date",
        "time"
    ]

    def __init__(self) -> None:
        self.client = Groq(
            api_key=settings.GROQ_API_KEY
        )

    def extract_booking_details(
        self,
        message: str
    ) -> Dict[str, Any]:

        prompt = f"""
Extract interview booking information from this message.

Return ONLY valid JSON in this format:

{{
  "intent": "booking or other",
  "name": null,
  "email": null,
  "date": null,
  "time": null
}}

Rules:
- Use intent booking when the user wants to schedule
  or modify an interview.
- Do not invent missing information.
- Date must use YYYY-MM-DD when clearly available.
- Time should use 24-hour HH:MM format when possible.
- Use null for missing information.

User message:
{message}
"""

        response = self.client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Extract booking details accurately."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            response_format={"type": "json_object"},
            temperature=0
        )

        content = response.choices[0].message.content

        return json.loads(content or "{}")

    def validate_booking(
        self,
        booking: Dict[str, Any]
    ) -> None:

        try:
            validate_email(booking["email"])
        except (EmailNotValidError, KeyError) as error:
            raise ValueError(
                "Please provide a valid email address."
            ) from error

        try:
            interview_date = date.fromisoformat(
                booking["date"]
            )

            if interview_date < date.today():
                raise ValueError(
                    "Interview date cannot be in the past."
                )

        except (ValueError, TypeError) as error:
            raise ValueError(
                "Please provide a valid future date in YYYY-MM-DD format."
            ) from error

        try:
            interview_time = time.fromisoformat(
                booking["time"]
            )

            if interview_time.tzinfo is not None:
                raise ValueError("Timezone offsets are not supported.")

        except (ValueError, TypeError) as error:
            raise ValueError(
                "Please provide the time in HH:MM format."
            ) from error

        if not booking.get("name", "").strip():
            raise ValueError("Name cannot be empty.")

    def save_booking(
        self,
        booking: Dict[str, Any],
        db: Session
    ) -> InterviewBooking:

        self.validate_booking(booking)

        record = InterviewBooking(
            name=booking["name"],
            email=booking["email"],
            interview_date=booking["date"],
            interview_time=booking["time"],
            status="confirmed"
        )

        db.add(record)
        db.commit()
        db.refresh(record)

        return record

    def process_booking(
        self,
        session_id: str,
        message: str,
        db: Session
    ) -> str:

        pending = memory_service.get_pending_booking(
            session_id
        )

        normalized_message = message.strip().lower()

        # Handle confirmation.
        if pending.get("awaiting_confirmation"):

            if normalized_message in [
                "yes", "confirm", "confirmed",
                "yes please", "book it"
            ]:

                try:
                    record = self.save_booking(
                        pending,
                        db
                    )

                    memory_service.clear_pending_booking(
                        session_id
                    )

                    return (
                        "Your interview has been successfully booked! "
                        f"Booking ID: {record.id}. "
                        f"Name: {record.name}. "
                        f"Date: {record.interview_date}. "
                        f"Time: {record.interview_time}."
                    )

                except ValueError as error:
                    return str(error)

            if normalized_message in [
                "no", "cancel", "no thanks"
            ]:

                memory_service.clear_pending_booking(
                    session_id
                )

                return "Your booking request has been cancelled."

        # Extract new information.
        try:
            extracted = self.extract_booking_details(
                message
            )
        except Exception:
            return (
                "I couldn't understand the booking details. "
                "Please provide your name, email, date and time."
            )

        if extracted.get("intent") != "booking" and not pending:
            return ""

        # Merge newly extracted details.
        booking = {
            "name": pending.get("name") or extracted.get("name"),
            "email": pending.get("email") or extracted.get("email"),
            "date": pending.get("date") or extracted.get("date"),
            "time": pending.get("time") or extracted.get("time")
        }

        # Check missing information.
        missing = [
            field for field in self.REQUIRED_FIELDS
            if not booking.get(field)
        ]

        if missing:

            memory_service.save_pending_booking(
                session_id,
                booking
            )

            return (
                "I'd be happy to arrange your interview. "
                "Please provide: "
                + ", ".join(missing)
                + "."
            )

        # Validate before requesting confirmation.
        try:
            self.validate_booking(booking)

        except ValueError as error:
            memory_service.save_pending_booking(
                session_id,
                booking
            )

            return str(error)

        # Do not save until the candidate confirms.
        booking["awaiting_confirmation"] = True

        memory_service.save_pending_booking(
            session_id,
            booking
        )

        return (
            "Please confirm your interview booking:\n"
            f"Name: {booking['name']}\n"
            f"Email: {booking['email']}\n"
            f"Date: {booking['date']}\n"
            f"Time: {booking['time']}\n\n"
            "Would you like me to confirm this booking? "
            "Reply Yes or No."
        )


booking_service = BookingService()
