package medibook;

import jakarta.servlet.Filter;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.ServletRequest;
import jakarta.servlet.ServletResponse;
import jakarta.servlet.annotation.WebFilter;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;

@WebFilter("/*")
public class SessionFilter implements Filter {
    @Override
    public void doFilter(ServletRequest request, ServletResponse response, FilterChain chain)
            throws IOException, ServletException {
        HttpServletRequest req = (HttpServletRequest) request;
        HttpServletResponse res = (HttpServletResponse) response;
        String path = req.getServletPath();

        boolean isPublicRoute = "/login".equals(path)
                || "/register".equals(path)
                || "/logout".equals(path)
                || "/login.jsp".equals(path)
                || "/register.jsp".equals(path)
                || "/error.jsp".equals(path)
                || "/doctor-dashboard".equals(path)
                || path.startsWith("/assets/");

        HttpSession session = req.getSession(false);
        boolean hasSession = session != null && session.getAttribute("patient_id") != null;

        if (isPublicRoute || hasSession) {
            chain.doFilter(request, response);
            return;
        }

        res.sendRedirect(req.getContextPath() + "/login.jsp");
    }
}
