package medibook;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@WebServlet({"/slot", "/slots"})
public class SlotServlet extends HttpServlet {
    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse res)
            throws ServletException, IOException {
        Integer doctorId = ServletSupport.parsePositiveInt(req.getParameter("doctor_id"));
        if (doctorId == null) {
            ServletSupport.forwardError(
                    req,
                    res,
                    400,
                    "VALIDATION_ERROR",
                    "Please choose a doctor to view available slots.",
                    "/doctors",
                    "Back to doctors"
            );
            return;
        }

        String selectedDate = ServletSupport.trimToNull(req.getParameter("date"));
        String baseUrl = ConfigLoader.get("DOCTOR_BASE_URL");

        ApiClient.Result doctorResult = apiClient.get(baseUrl + "/api/doctors/" + doctorId);
        if (doctorResult.unavailable() || doctorResult.status() >= 400) {
            ServletSupport.forwardApiError(req, res, doctorResult, "/doctors", "Back to doctors");
            return;
        }

        if (doctorResult.body() == null || !doctorResult.body().isJsonObject()) {
            ServletSupport.forwardError(
                    req,
                    res,
                    502,
                    "INVALID_RESPONSE",
                    "Unexpected response from the doctor service.",
                    "/doctors",
                    "Back to doctors"
            );
            return;
        }

        ServletSupport.DoctorView doctor = ServletSupport.parseDoctor(doctorResult.body().getAsJsonObject());

        String slotsUrl = baseUrl + "/api/doctors/" + doctorId + "/slots";
        if (selectedDate != null) {
            slotsUrl += "?date=" + ServletSupport.urlEncode(selectedDate);
        }

        ApiClient.Result slotsResult = apiClient.get(slotsUrl);
        if (slotsResult.unavailable() || slotsResult.status() >= 400) {
            ServletSupport.forwardApiError(
                    req,
                    res,
                    slotsResult,
                    "/slots?doctor_id=" + doctorId,
                    "Back to doctor slots"
            );
            return;
        }

        Map<String, List<ServletSupport.SlotView>> grouped = new LinkedHashMap<>();
        int totalSlots = 0;
        if (slotsResult.body() != null && slotsResult.body().isJsonArray()) {
            JsonArray arr = slotsResult.body().getAsJsonArray();
            for (JsonElement elem : arr) {
                if (!elem.isJsonObject()) {
                    continue;
                }
                ServletSupport.SlotView slot = ServletSupport.parseSlot(elem.getAsJsonObject());
                grouped.computeIfAbsent(slot.getSlotDate(), ignored -> new ArrayList<>()).add(slot);
                totalSlots++;
            }
        }

        List<ServletSupport.DateSlotGroup> dateGroups = new ArrayList<>(grouped.size());
        for (Map.Entry<String, List<ServletSupport.SlotView>> entry : grouped.entrySet()) {
            dateGroups.add(new ServletSupport.DateSlotGroup(entry.getKey(), entry.getValue()));
        }

        req.setAttribute("doctor", doctor);
        req.setAttribute("dateGroups", dateGroups);
        req.setAttribute("totalSlotCount", totalSlots);
        req.setAttribute("selectedDate", selectedDate != null ? selectedDate : "");
        req.getRequestDispatcher("/slots.jsp").forward(req, res);
    }
}
