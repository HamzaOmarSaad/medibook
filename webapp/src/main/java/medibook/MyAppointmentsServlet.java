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
        private final String doctorName, date, time, status, reason;
        AppointmentView(JsonObject appointment, String doctorName, String date, String time) {
            this.appointmentId = appointment.get("appointment_id").getAsInt();
            this.doctorName = doctorName;
            this.date = date;
            this.time = time;
            this.status = appointment.get("status").getAsString();
            this.reason = appointment.has("reason") && !appointment.get("reason").isJsonNull()
                    ? appointment.get("reason").getAsString() : "No reason provided";
        }
        public int getAppointmentId() { return appointmentId; }
        public String getDoctorName() { return doctorName; }
        public String getDate() { return date; }
        public String getTime() { return time; }
        public String getStatus() { return status; }
        public String getReason() { return reason; }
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
            String doctorName = doctor.status() == 200 && doctor.body().isJsonObject()
                    ? doctor.body().getAsJsonObject().get("name").getAsString() : "Doctor #" + doctorId;
            String date = slot.status() == 200 && slot.body().isJsonObject()
                    ? slot.body().getAsJsonObject().get("slot_date").getAsString() : "Date unavailable";
            String time = slot.status() == 200 && slot.body().isJsonObject()
                    ? slot.body().getAsJsonObject().get("start_time").getAsString() : "Time unavailable";
            appointments.add(new AppointmentView(row, doctorName, date, time));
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
}
