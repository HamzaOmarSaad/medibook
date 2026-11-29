package medibook;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.Collections;
import java.util.List;
import java.util.Locale;

public final class ServletSupport {
    public static final String UNAVAILABLE_MESSAGE =
            "This service is temporarily unavailable, please try again";

    /**
     * Standard JavaBean view models with getXxx() getters for Jakarta EL 5.0 compatibility on Tomcat 10.x.
     */
    public static final class DoctorView {
        private final int doctorId;
        private final String name;
        private final String specialty;
        private final double consultationFee;
        private final String room;

        public DoctorView(int doctorId, String name, String specialty, double consultationFee, String room) {
            this.doctorId = doctorId;
            this.name = name;
            this.specialty = specialty;
            this.consultationFee = consultationFee;
            this.room = room;
        }

        public int getDoctorId() {
            return doctorId;
        }

        public String getName() {
            return name;
        }

        public String getSpecialty() {
            return specialty;
        }

        public double getConsultationFee() {
            return consultationFee;
        }

        public String getFormattedFee() {
            return formatMoney(consultationFee);
        }

        public String getRoom() {
            return room;
        }
    }

    public static final class SlotView {
        private final int slotId;
        private final int doctorId;
        private final String slotDate;
        private final String startTime;
        private final String status;

        public SlotView(int slotId, int doctorId, String slotDate, String startTime, String status) {
            this.slotId = slotId;
            this.doctorId = doctorId;
            this.slotDate = slotDate;
            this.startTime = startTime;
            this.status = status;
        }

        public int getSlotId() {
            return slotId;
        }

        public int getDoctorId() {
            return doctorId;
        }

        public String getSlotDate() {
            return slotDate;
        }

        public String getStartTime() {
            return startTime;
        }

        public String getStatus() {
            return status;
        }
    }

    public static final class DateSlotGroup {
        private final String date;
        private final List<SlotView> slots;

        public DateSlotGroup(String date, List<SlotView> slots) {
            this.date = date;
            this.slots = Collections.unmodifiableList(slots);
        }

        public String getDate() {
            return date;
        }

        public List<SlotView> getSlots() {
            return slots;
        }

        public int getSlotCount() {
            return slots.size();
        }
    }

    private ServletSupport() {}

    public static String trimToNull(String value) {
        if (value == null) {
            return null;
        }
        String trimmed = value.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }

    public static Integer parsePositiveInt(String raw) {
        String trimmed = trimToNull(raw);
        if (trimmed == null) {
            return null;
        }
        try {
            int parsed = Integer.parseInt(trimmed);
            return parsed > 0 ? parsed : null;
        } catch (NumberFormatException e) {
            return null;
        }
    }

    public static String urlEncode(String value) {
        return URLEncoder.encode(value, StandardCharsets.UTF_8);
    }

    public static String formatMoney(double amount) {
        return String.format(Locale.US, "%.2f EGP", amount);
    }

    public static void forwardApiError(
            HttpServletRequest req,
            HttpServletResponse res,
            ApiClient.Result result,
            String backPath,
            String backLabel
    ) throws ServletException, IOException {
        if (result.unavailable()) {
            forwardError(req, res, 503, "SERVICE_UNAVAILABLE", UNAVAILABLE_MESSAGE, backPath, backLabel);
            return;
        }

        String code = "SERVICE_ERROR";
        String message = "The service returned an error (HTTP " + result.status() + ").";
        if (result.body() != null && result.body().isJsonObject()) {
            JsonObject root = result.body().getAsJsonObject();
            JsonElement errorElem = root.get("error");
            if (errorElem != null && errorElem.isJsonObject()) {
                JsonObject errObj = errorElem.getAsJsonObject();
                if (errObj.has("code") && !errObj.get("code").isJsonNull()) {
                    code = errObj.get("code").getAsString();
                }
                if (errObj.has("message") && !errObj.get("message").isJsonNull()) {
                    message = errObj.get("message").getAsString();
                }
            }
        }
        forwardError(req, res, result.status(), code, message, backPath, backLabel);
    }

    public static void forwardError(
            HttpServletRequest req,
            HttpServletResponse res,
            int status,
            String code,
            String message,
            String backPath,
            String backLabel
    ) throws ServletException, IOException {
        res.setStatus(status);
        req.setAttribute("errorStatus", status);
        req.setAttribute("errorCode", code);
        req.setAttribute("errorMessage", message);
        req.setAttribute("errorBackPath", req.getContextPath() + backPath);
        req.setAttribute("errorBackLabel", backLabel);
        req.getRequestDispatcher("/error.jsp").forward(req, res);
    }

    public static DoctorView parseDoctor(JsonObject obj) {
        String room = obj.has("room") && !obj.get("room").isJsonNull()
                ? obj.get("room").getAsString()
                : "";
        return new DoctorView(
                obj.get("doctor_id").getAsInt(),
                obj.get("name").getAsString(),
                obj.get("specialty").getAsString(),
                obj.get("consultation_fee").getAsDouble(),
                room
        );
    }

    public static SlotView parseSlot(JsonObject obj) {
        return new SlotView(
                obj.get("slot_id").getAsInt(),
                obj.get("doctor_id").getAsInt(),
                obj.get("slot_date").getAsString(),
                obj.get("start_time").getAsString(),
                obj.get("status").getAsString()
        );
    }
}
