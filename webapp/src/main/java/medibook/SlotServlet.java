package medibook;
import jakarta.servlet.annotation.WebServlet; import jakarta.servlet.http.*; import java.io.IOException;
@WebServlet("/slot")
public class SlotServlet extends HttpServlet { protected void doGet(HttpServletRequest req,HttpServletResponse res)throws IOException { res.sendError(501,"TODO"); } protected void doPost(HttpServletRequest req,HttpServletResponse res)throws IOException { res.sendError(501,"TODO"); } }
