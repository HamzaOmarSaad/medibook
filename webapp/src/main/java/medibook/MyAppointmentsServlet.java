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
import java.util.List;

@WebServlet("/my-appointments")
public class MyAppointmentsServlet extends HttpServlet {
    private final ApiClient api = new ApiClient();

    public static final class AppointmentView {
        private final int appointmentId;
        private final String doctorName, specialty, room, date, time, status, reason, bookedOn;
        AppointmentView(JsonObject appointment, JsonObject doctor, JsonObject slot) {
            this.appointmentId = appointment.get("appointment_id").getAsInt();
            this.doctorName = string(doctor, "name");
            this.specialty = string(doctor, "specialty");
            this.room = string(doctor, "room");
            this.date = string(slot, "slot_date");
            this.time = string(slot, "start_time");
            this.status = appointment.get("status").getAsString();
            this.reason = appointment.has("reason") && !appointment.get("reason").isJsonNull()
                    && !appointment.get("reason").getAsString().isBlank()
                    ? appointment.get("reason").getAsString().trim() : "No reason provided";
            String created = string(appointment, "created_at");
            this.bookedOn = created.length() >= 10 ? created.substring(0, 10) : created;
        }
        public int getAppointmentId() { return appointmentId; }
        public String getDoctorName() { return doctorName; }
        public String getSpecialty() { return specialty; }
        public String getRoom() { return room; }
        public String getDate() { return date; }
        public String getTime() { return time; }
        public String getStatus() { return status; }
        public String getReason() { return reason; }
        public String getBookedOn() { return bookedOn; }
    }

    @Override protected void doGet(HttpServletRequest req, HttpServletResponse res)
            throws ServletException, IOException {
        int patientId = patientId(req);
        ApiClient.Result history = api.get(ConfigLoader.get("PATIENT_BASE_URL")
                + "/api/patients/" + patientId + "/appointments");
        if (history.unavailable() || history.status() >= 400) {
            ServletSupport.forwardApiError(req, res, history, "/my-appointments", "Try again");
            return;
        }
        if (history.body() == null || !history.body().isJsonObject()
                || !history.body().getAsJsonObject().has("appointments")
                || history.body().getAsJsonObject().get("appointments") == null
                || !history.body().getAsJsonObject().get("appointments").isJsonArray()) {
            ServletSupport.forwardError(req, res, 502, "INVALID_RESPONSE",
                    "Patient service returned an unexpected response.", "/doctors", "Browse doctors");
            return;
        }
        JsonArray rows = history.body().getAsJsonObject().getAsJsonArray("appointments");
        List<AppointmentView> appointments = new ArrayList<>(rows.size());
        String doctorBase = ConfigLoader.get("DOCTOR_BASE_URL");
        for (JsonElement element : rows) {
            if (!element.isJsonObject()) continue;
            JsonObject row = element.getAsJsonObject();
            int doctorId = row.get("doctor_id").getAsInt();
            int slotId = row.get("slot_id").getAsInt();
            ApiClient.Result doctor = api.get(doctorBase + "/api/doctors/" + doctorId);
            ApiClient.Result slot = api.get(doctorBase + "/api/slots/" + slotId);
            if (doctor.unavailable() || doctor.status() >= 400) {
                ServletSupport.forwardApiError(req, res, doctor,
                        "/my-appointments", "Retry appointments");
                return;
            }
            if (doctor.body() == null || !doctor.body().isJsonObject()
                    || !doctor.body().getAsJsonObject().has("name")) {
                ServletSupport.forwardError(req, res, 502, "INVALID_RESPONSE",
                        "Doctor service returned an unexpected response.",
                        "/my-appointments", "Retry appointments");
                return;
            }
            if (slot.unavailable() || slot.status() >= 400) {
                ServletSupport.forwardApiError(req, res, slot,
                        "/my-appointments", "Retry appointments");
                return;
            }
            if (slot.body() == null || !slot.body().isJsonObject()
                    || !slot.body().getAsJsonObject().has("slot_date")
                    || !slot.body().getAsJsonObject().has("start_time")) {
                ServletSupport.forwardError(req, res, 502, "INVALID_RESPONSE",
                        "Schedule service returned an unexpected response.",
                        "/my-appointments", "Retry appointments");
                return;
            }
            appointments.add(new AppointmentView(
                    row, doctor.body().getAsJsonObject(), slot.body().getAsJsonObject()));
        }
        req.setAttribute("appointments", appointments);
        req.getRequestDispatcher("/my-appointments.jsp").forward(req, res);
    }

    @Override protected void doPost(HttpServletRequest req, HttpServletResponse res)
            throws ServletException, IOException {
        Integer appointmentId = ServletSupport.parsePositiveInt(req.getParameter("appointment_id"));
        if (appointmentId == null) {
            ServletSupport.forwardError(req, res, 400, "VALIDATION_ERROR",
                    "Choose a valid appointment.", "/my-appointments", "My appointments");
            return;
        }
        ApiClient.Result result = api.put(ConfigLoader.get("APPOINTMENT_BASE_URL")
                + "/api/appointments/" + appointmentId + "/cancel", null);
        if (result.unavailable() || result.status() >= 400) {
            ServletSupport.forwardApiError(req, res, result, "/my-appointments", "My appointments");
            return;
        }
        res.sendRedirect(req.getContextPath() + "/my-appointments?cancelled=1");
    }

    private static int patientId(HttpServletRequest req) throws ServletException {
        Object id = req.getSession(false).getAttribute("patient_id");
        if (id instanceof Number) return ((Number) id).intValue();
        throw new ServletException("Authenticated patient session is missing");
    }

    private static String string(JsonObject object, String key) {
        return object.has(key) && !object.get(key).isJsonNull()
                ? object.get(key).getAsString() : "";
    }
}
