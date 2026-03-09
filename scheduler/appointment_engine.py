import uuid
from datetime import datetime

# In-memory appointment store
appointments = []

class AppointmentEngine:
    async def execute_action(self, agent_data: dict) -> dict:
        intent = agent_data.get("intent", "unknown")

        if intent == "book":
            doctor = agent_data.get("doctor", "General Physician")
            date = agent_data.get("date", "tomorrow")
            appt_id = str(uuid.uuid4())[:8].upper()
            appointment = {
                "id": appt_id,
                "doctor": doctor,
                "date": date,
                "time": "10:00 AM",
                "status": "confirmed",
                "created_at": datetime.now().isoformat()
            }
            appointments.append(appointment)
            return {
                "success": True,
                "message": f"✅ Appointment #{appt_id} booked with {doctor} on {date} at 10:00 AM",
                "appointment": appointment
            }

        elif intent == "cancel":
            if appointments:
                cancelled = appointments.pop()
                cancelled["status"] = "cancelled"
                return {
                    "success": True,
                    "message": f"✅ Appointment #{cancelled['id']} with {cancelled['doctor']} has been cancelled"
                }
            return {"success": False, "message": "❌ No appointments found to cancel"}

        elif intent == "reschedule":
            new_date = agent_data.get("date", "next available")
            if appointments:
                appt = appointments[-1]
                old_date = appt["date"]
                appt["date"] = new_date
                return {
                    "success": True,
                    "message": f"✅ Appointment #{appt['id']} rescheduled from {old_date} to {new_date}"
                }
            return {"success": False, "message": "❌ No appointments found to reschedule"}

        elif intent == "check":
            return {
                "success": True,
                "message": "📅 Available slots: 10:00 AM, 2:00 PM, 4:00 PM tomorrow"
            }

        else:
            return {
                "success": True,
                "message": "ℹ️ How can I help? You can book, cancel, reschedule, or check appointments."
            }

    def get_all_appointments(self):
        return [a for a in appointments if a.get("status") == "confirmed"]
