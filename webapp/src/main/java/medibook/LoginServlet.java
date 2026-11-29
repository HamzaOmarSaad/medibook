package medibook;

import com.google.gson.JsonObject;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;

@WebServlet("/login")
public class LoginServlet extends HttpServlet {
    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse res)
            throws ServletException, IOException {
        req.getRequestDispatcher("/login.jsp").forward(req, res);
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse res)
            throws ServletException, IOException {
        req.setCharacterEncoding("UTF-8");

        String email = ServletSupport.trimToNull(req.getParameter("email"));
        String password = req.getParameter("password");

        JsonObject payload = new JsonObject();
        payload.addProperty("email", email != null ? email : "");
        payload.addProperty("password", password != null ? password : "");

        String url = ConfigLoader.get("PATIENT_BASE_URL") + "/api/patients/login";
        ApiClient.Result result = apiClient.post(url, payload);

        if (result.unavailable() || result.status() >= 400) {
            ServletSupport.forwardApiError(req, res, result, "/login.jsp", "Back to login");
            return;
        }

        if (result.body() == null || !result.body().isJsonObject()) {
            ServletSupport.forwardError(
                    req,
                    res,
                    502,
                    "INVALID_RESPONSE",
                    "Unexpected response from the patient service.",
                    "/login.jsp",
                    "Back to login"
            );
            return;
        }

        JsonObject user = result.body().getAsJsonObject();
        int patientId = user.get("patient_id").getAsInt();
        String patientName = user.has("name") && !user.get("name").isJsonNull()
                ? user.get("name").getAsString()
                : "Patient";

        HttpSession session = req.getSession(true);
        session.setAttribute("patient_id", patientId);
        session.setAttribute("patient_name", patientName);

        res.sendRedirect(req.getContextPath() + "/doctors");
    }
}
