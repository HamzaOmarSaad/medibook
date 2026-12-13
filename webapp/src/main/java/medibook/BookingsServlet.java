package medibook;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@WebServlet("/bookings")
public class BookingsServlet extends HttpServlet {
    private final ApiClient api = new ApiClient();

    public static final class BookingRow {
        private final int appointmentId;
        private final String doctorName;
        private final String specialty;
        private final String room;
        private final String slotDate;
        private final String startTime;
        private final String status;
        private final String reason;
        private final String bookedOn;

        BookingRow(JsonObject appointment, String doctorName, String specialty, String room,
                   String slotDate, String startTime) {
            appointmentId = integer(appointment, "appointment_id");
            this.doctorName = doctorName;
            this.specialty = specialty;
            this.room = room;
            this.slotDate = slotDate;
            this.startTime = startTime;
            status = string(appointment, "status");
            String appointmentReason = string(appointment, "reason").trim();
            reason = appointmentReason.isEmpty() ? "No reason provided" : appointmentReason;
            String created = string(appointment, "created_at");
            bookedOn = created.length() >= 10 ? created.substring(0, 10) : created;
        }

        public int getAppointmentId() { return appointmentId; }
        public String getDoctorName() { return doctorName; }
        public String getSpecialty() { return specialty; }
        public String getRoom() { return room; }
        public String getSlotDate() { return slotDate; }
        public String getStartTime() { return startTime; }
        public String getStatus() { return status; }
        public String getReason() { return reason; }
        public String getBookedOn() { return bookedOn; }
    }

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse res)
            throws ServletException, IOException {
        Object sessionId = req.getSession(false).getAttribute("patient_id");
        if (!(sessionId instanceof Number)) {
            res.sendRedirect(req.getContextPath() + "/login.jsp");
            return;
        }
        int patientId = ((Number) sessionId).intValue();
        String appointmentBase = ConfigLoader.get("APPOINTMENT_BASE_URL");
        ApiClient.Result result = api.get(appointmentBase + "/api/appointments?patient_id=" + patientId);
        if (result.unavailable() || result.status() >= 400) {
            ServletSupport.forwardApiError(req, res, result, "/bookings", "Try again");
            return;
        }
        if (result.body() == null || !result.body().isJsonArray()) {
            ServletSupport.forwardError(req, res, 502, "INVALID_RESPONSE",
                    "The appointment service returned an unexpected response.", "/doctors", "Browse doctors");
            return;
        }

        JsonArray appointments = result.body().getAsJsonArray();
        Map<Integer, JsonObject> doctorCache = new HashMap<>();
        List<BookingRow> bookings = new ArrayList<>(appointments.size());
        String doctorBase = ConfigLoader.get("DOCTOR_BASE_URL");
        for (JsonElement element : appointments) {
            if (!element.isJsonObject()) continue;
            JsonObject appointment = element.getAsJsonObject();
            int doctorId = integer(appointment, "doctor_id");
            int slotId = integer(appointment, "slot_id");

            JsonObject doctor = doctorCache.computeIfAbsent(doctorId, id -> {
                ApiClient.Result doctorResult = api.get(doctorBase + "/api/doctors/" + id);
                return doctorResult.status() == 200 && doctorResult.body() != null
                        && doctorResult.body().isJsonObject()
                        ? doctorResult.body().getAsJsonObject() : null;
            });
            ApiClient.Result slotResult = api.get(doctorBase + "/api/slots/" + slotId);
            JsonObject slot = slotResult.status() == 200 && slotResult.body() != null
                    && slotResult.body().isJsonObject() ? slotResult.body().getAsJsonObject() : null;

            bookings.add(new BookingRow(appointment,
                    doctor == null ? "Doctor #" + doctorId : string(doctor, "name"),
                    doctor == null ? "" : string(doctor, "specialty"),
                    doctor == null ? "" : string(doctor, "room"),
                    slot == null ? "Date unavailable" : string(slot, "slot_date"),
                    slot == null ? "Time unavailable" : string(slot, "start_time")));
        }

        req.setAttribute("bookings", bookings);
        req.setAttribute("bookingCount", bookings.size());
        req.getRequestDispatcher("/bookings.jsp").forward(req, res);
    }

    private static int integer(JsonObject object, String key) {
        return object.has(key) && !object.get(key).isJsonNull() ? object.get(key).getAsInt() : 0;
    }

    private static String string(JsonObject object, String key) {
        return object.has(key) && !object.get(key).isJsonNull() ? object.get(key).getAsString() : "";
    }
}
