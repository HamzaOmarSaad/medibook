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
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

@WebServlet("/doctor-dashboard")
public class DoctorDashboardServlet extends HttpServlet {
    private final ApiClient api = new ApiClient();

    public static final class VisitView {
        private final int appointmentId;
        private final String patientName, date, time, status, reason;
        VisitView(JsonObject row) {
            appointmentId = row.get("appointment_id").getAsInt();
            patientName = value(row, "patient_name");
            JsonObject slot = row.getAsJsonObject("slot");
            date = slot == null ? "Date unavailable" : value(slot, "slot_date");
            time = slot == null ? "Time unavailable" : value(slot, "start_time");
            status = value(row, "status");
            reason = row.has("reason") && !row.get("reason").isJsonNull()
                    ? row.get("reason").getAsString() : "No reason provided";
        }
        public int getAppointmentId() { return appointmentId; }
        public String getPatientName() { return patientName; }
        public String getDate() { return date; }
        public String getTime() { return time; }
        public String getStatus() { return status; }
        public String getReason() { return reason; }
    }

    @Override protected void doGet(HttpServletRequest req, HttpServletResponse res)
            throws ServletException, IOException {
        ApiClient.Result doctorResult = api.get(ConfigLoader.get("DOCTOR_BASE_URL") + "/api/doctors");
        if (doctorResult.unavailable() || doctorResult.status() >= 400) {
            ServletSupport.forwardApiError(req, res, doctorResult,
                    "/doctor-dashboard", "Retry dashboard");
            return;
        }
        if (doctorResult.body() == null || !doctorResult.body().isJsonArray()) {
            ServletSupport.forwardError(req, res, 502, "INVALID_RESPONSE",
                    "Doctor service returned an unexpected response.",
                    "/doctor-dashboard", "Retry dashboard");
            return;
        }
        List<ServletSupport.DoctorView> doctors = new ArrayList<>();
        for (JsonElement doctor : doctorResult.body().getAsJsonArray()) {
            if (doctor.isJsonObject()) {
                doctors.add(ServletSupport.parseDoctor(doctor.getAsJsonObject()));
            }
        }
        req.setAttribute("doctors", doctors);

        String doctorId = ServletSupport.trimToNull(req.getParameter("doctor_id"));
        if (doctorId == null && !doctors.isEmpty()) {
            doctorId = Integer.toString(doctors.get(0).getDoctorId());
        }
        Integer parsedDoctorId = ServletSupport.parsePositiveInt(doctorId);
        if (doctorId != null && parsedDoctorId == null) {
            ServletSupport.forwardError(req, res, 400, "VALIDATION_ERROR",
                    "Choose a valid doctor.", "/doctor-dashboard", "Try again");
            return;
        }
        if (parsedDoctorId != null && doctors.stream().noneMatch(d -> d.getDoctorId() == parsedDoctorId)) {
            ServletSupport.forwardError(req, res, 400, "VALIDATION_ERROR",
                    "Choose a doctor from the list.", "/doctor-dashboard", "Try again");
            return;
        }
        String visitDate = ServletSupport.trimToNull(req.getParameter("date"));
        if (visitDate != null) {
            try {
                if (!LocalDate.parse(visitDate).toString().equals(visitDate)) throw new IllegalArgumentException();
            }
            catch (RuntimeException e) {
                ServletSupport.forwardError(req, res, 400, "VALIDATION_ERROR",
                        "Date must use YYYY-MM-DD format.", "/doctor-dashboard", "Try again");
                return;
            }
        }

        if (parsedDoctorId == null) {
            req.setAttribute("visits", List.of());
            req.setAttribute("doctorId", "");
            req.setAttribute("selectedDoctorName", "");
            req.setAttribute("visitDate", visitDate == null ? "" : visitDate);
            req.getRequestDispatcher("/doctor.jsp").forward(req, res);
            return;
        }
        ServletSupport.DoctorView selectedDoctor = doctors.stream()
                .filter(doctor -> doctor.getDoctorId() == parsedDoctorId)
                .findFirst().orElseThrow();
        String appointmentUrl = ConfigLoader.get("APPOINTMENT_BASE_URL")
                + "/api/appointments?doctor_id=" + parsedDoctorId;
        if (visitDate != null) {
            appointmentUrl += "&date=" + ServletSupport.urlEncode(visitDate);
        }
        ApiClient.Result result = api.get(appointmentUrl);
        if (result.unavailable() || result.status() >= 400) {
            ServletSupport.forwardApiError(req, res, result,
                    dashboardPath(parsedDoctorId, visitDate), "Try again");
            return;
        }
        if (result.body() == null || !result.body().isJsonArray()) {
            ServletSupport.forwardError(req, res, 502, "INVALID_RESPONSE",
                    "Appointment service returned an unexpected response.", "/doctor-dashboard", "Try again");
            return;
        }
        JsonArray rows = result.body().getAsJsonArray();
        List<VisitView> visits = new ArrayList<>();
        for (JsonElement row : rows) if (row.isJsonObject()) visits.add(new VisitView(row.getAsJsonObject()));
        req.setAttribute("visits", visits);
        req.setAttribute("doctorId", parsedDoctorId);
        req.setAttribute("selectedDoctorName", selectedDoctor.getName());
        req.setAttribute("visitDate", visitDate == null ? "" : visitDate);
        req.getRequestDispatcher("/doctor.jsp").forward(req, res);
    }

    @Override protected void doPost(HttpServletRequest req, HttpServletResponse res)
            throws ServletException, IOException {
        Integer appointmentId = ServletSupport.parsePositiveInt(req.getParameter("appointment_id"));
        String doctorId = ServletSupport.trimToNull(req.getParameter("doctor_id"));
        String visitDate = ServletSupport.trimToNull(req.getParameter("date"));
        Integer parsedDoctorId = ServletSupport.parsePositiveInt(doctorId);
        if (appointmentId == null || parsedDoctorId == null) {
            ServletSupport.forwardError(req, res, 400, "VALIDATION_ERROR",
                    "Appointment and doctor are required.", "/doctor-dashboard", "Back to dashboard");
            return;
        }
        if (visitDate != null) {
            try {
                if (!LocalDate.parse(visitDate).toString().equals(visitDate)) throw new IllegalArgumentException();
            } catch (RuntimeException e) {
                ServletSupport.forwardError(req, res, 400, "VALIDATION_ERROR",
                        "Date must use YYYY-MM-DD format.", "/doctor-dashboard", "Back to dashboard");
                return;
            }
        }
        ApiClient.Result result = api.put(ConfigLoader.get("APPOINTMENT_BASE_URL")
                + "/api/appointments/" + appointmentId + "/complete", null);
        if (result.unavailable() || result.status() >= 400) {
            ServletSupport.forwardApiError(req, res, result,
                    dashboardPath(parsedDoctorId, visitDate), "Back to dashboard");
            return;
        }
        res.sendRedirect(req.getContextPath() + dashboardPath(parsedDoctorId, visitDate) + "&completed=1");
    }

    private static String dashboardPath(int doctorId, String visitDate) {
        String path = "/doctor-dashboard?doctor_id=" + doctorId;
        if (visitDate != null) path += "&date=" + ServletSupport.urlEncode(visitDate);
        return path;
    }

    private static String value(JsonObject object, String key) {
        return object.has(key) && !object.get(key).isJsonNull() ? object.get(key).getAsString() : "";
    }
}
