package medibook;

import com.google.gson.JsonNull;
import com.google.gson.JsonObject;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;

@WebServlet("/register")
public class RegisterServlet extends HttpServlet {
    private final ApiClient apiClient = new ApiClient();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse res)
            throws ServletException, IOException {
        req.getRequestDispatcher("/register.jsp").forward(req, res);
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse res)
            throws ServletException, IOException {
        req.setCharacterEncoding("UTF-8");

        String name = ServletSupport.trimToNull(req.getParameter("name"));
        String email = ServletSupport.trimToNull(req.getParameter("email"));
        String phone = ServletSupport.trimToNull(req.getParameter("phone"));
        String password = req.getParameter("password");
        String planCode = ServletSupport.trimToNull(req.getParameter("insurance_plan_code"));

        JsonObject payload = new JsonObject();
        payload.addProperty("name", name != null ? name : "");
        payload.addProperty("email", email != null ? email : "");
        payload.addProperty("phone", phone != null ? phone : "");
        payload.addProperty("password", password != null ? password : "");
        if (planCode != null) {
            payload.addProperty("insurance_plan_code", planCode);
        } else {
            payload.add("insurance_plan_code", JsonNull.INSTANCE);
        }

        String url = ConfigLoader.get("PATIENT_BASE_URL") + "/api/patients/register";
        ApiClient.Result result = apiClient.post(url, payload);

        if (result.unavailable() || result.status() >= 400) {
            ServletSupport.forwardApiError(req, res, result, "/register.jsp", "Back to registration");
            return;
        }

        res.sendRedirect(req.getContextPath() + "/login.jsp?registered=1");
    }
}
