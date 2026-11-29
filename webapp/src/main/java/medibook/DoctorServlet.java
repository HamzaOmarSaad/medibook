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
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

@WebServlet({"/doctor", "/doctors"})
public class DoctorServlet extends HttpServlet {
    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse res)
            throws ServletException, IOException {
        String specialty = ServletSupport.trimToNull(req.getParameter("specialty"));
        String baseUrl = ConfigLoader.get("DOCTOR_BASE_URL") + "/api/doctors";

        String filteredUrl = specialty != null
                ? baseUrl + "?specialty=" + ServletSupport.urlEncode(specialty)
                : baseUrl;
        ApiClient.Result filteredResult = apiClient.get(filteredUrl);
        if (filteredResult.unavailable() || filteredResult.status() >= 400) {
            ServletSupport.forwardApiError(req, res, filteredResult, "/doctors", "Retry doctors");
            return;
        }

        List<ServletSupport.DoctorView> doctors = parseDoctorList(filteredResult.body());

        // Keep all specialty filter pills visible even when a single specialty is selected.
        Set<String> specialties = new LinkedHashSet<>();
        if (specialty != null) {
            ApiClient.Result allResult = apiClient.get(baseUrl);
            if (!allResult.unavailable() && allResult.status() == 200) {
                for (ServletSupport.DoctorView doc : parseDoctorList(allResult.body())) {
                    specialties.add(doc.getSpecialty());
                }
            }
        }
        for (ServletSupport.DoctorView doc : doctors) {
            specialties.add(doc.getSpecialty());
        }

        req.setAttribute("doctors", doctors);
        req.setAttribute("specialties", new ArrayList<>(specialties));
        req.setAttribute("selectedSpecialty", specialty != null ? specialty : "");
        req.setAttribute("doctorsLoaded", Boolean.TRUE);
        req.getRequestDispatcher("/index.jsp").forward(req, res);
    }

    private static List<ServletSupport.DoctorView> parseDoctorList(JsonElement body) {
        List<ServletSupport.DoctorView> doctors = new ArrayList<>();
        if (body != null && body.isJsonArray()) {
            JsonArray arr = body.getAsJsonArray();
            for (JsonElement elem : arr) {
                if (elem.isJsonObject()) {
                    doctors.add(ServletSupport.parseDoctor(elem.getAsJsonObject()));
                }
            }
        }
        return doctors;
    }
}
